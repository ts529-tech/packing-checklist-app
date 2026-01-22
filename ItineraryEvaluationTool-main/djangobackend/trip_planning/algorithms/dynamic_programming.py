"""
Dynamic programming algorithm for trip itinerary planning.

This module implements a resource-bounded DP approach that builds a time-expanded
DAG of feasible POI visits and uses dynamic programming to find optimal visit
sequences. The algorithm explicitly tracks resource consumption (travel + wait time),
category coverage, and visit history.

Key Features:
    - Time-expanded DAG construction with anchor visits
    - Resource-bounded DP with budget constraints
    - Category coverage optimization with weights
    - Pareto-pruning to control state space
    - Per-day planning with persistent trip state

Complexity: O(days × POIs × anchors × states) time
Guarantees: Near-optimal solutions within resource bounds
"""

# Standard library
from collections import defaultdict, namedtuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import DefaultDict, Dict, List, Optional, Set, Tuple

# Local modules
from ..constants import SCHEDULE_BUDGET
from ..entities import POI, User
from ..utils import (
    current_day_str,
    day_end_dt,
    day_start_dt,
    filter_by_experience_and_budget,
    fits_user_availability,
    fits_visit,
    get_time_adjusted_popularity,
    is_open,
    next_available_time,
    poi_categories,
    travel,
)

@dataclass
class DPParams:
    """
    Parameters controlling the behavior of the multi-anchor DP day planner.

    Objective for a chosen set of anchor visits within a day:
        J = w_pop * sum(popularity over chosen visits)
          + w_cov * coverage_bonus(newly covered categories, weighted by gamma)

    Resource budget (total elapsed time constraint):
        last_visit_end - day_start <= SCHEDULE_BUDGET[user.schedule]

    Notes:
        • bucket_minutes controls discretization for elapsed time tracking.
        • gamma provides per-category weights in the coverage bonus.
        • early_start_nudge is a tiny positive bias that prefers earlier schedules
          when objective ties occur (helps produce more natural day flows).
    """

    # Weight on POI popularity in the objective.
    w_pop: float = 1.0

    # Weight on category coverage bonus (reward for covering new categories).
    w_cov: float = 1.0

    # Discretization for elapsed time tracking, in minutes.
    bucket_minutes: int = 1

    # Per-category importance weights. Defaults to 1.0 if category not specified.
    gamma: Dict[str, float] = field(default_factory=lambda: defaultdict(lambda: 1.0))

    # API parity with Greedy; not used directly by the DP objective.
    count_trip: DefaultDict[str, int] = field(default_factory=lambda: defaultdict(int))

    # Small positive bias to break ties in favor of earlier starts.
    early_start_nudge: float = 1e-6


# A node is a (POI, start, end) “anchor visit” or a virtual endpoint.
VisitNode = namedtuple("VisitNode", ["poi", "start_dt", "end_dt", "pop", "cats"])


def build_feasible_graph_dp(
    pois: List["POI"],
    user: "User",
    day_index: int,
    T_zone: Dict[str, Dict[str, int]],
) -> Tuple[List[VisitNode], Dict[int, List[int]]]:
    """
    Build a directed acyclic graph (DAG) of feasible “anchor visits” for a day.

    On each POI, we place time-anchored candidate visits (anchors) at a fixed spacing
    within opening hours, then connect anchors that can be reached in time given travel.

    Nodes:
        • 0           — virtual start at day_start
        • 1..K        — POI anchors spaced by ANCHOR_STEP_MIN (within open hours)
        • last (K+1)  — virtual end at day_end

    Edges (i → j):
        • Allowed if you can arrive from node i to node j by j.start_dt.
        • Travel time is 0 if either endpoint is virtual.
        • We never connect two anchors of the same POI (single-visit semantics are
          ultimately enforced in the DP state).

    Args:
        pois: Candidate POIs for this day (already filtered upstream as needed).
        user: User preferences and trip configuration.
        day_index: Zero-based index of the day within the trip.
        T_zone: Zone-to-zone travel time matrix in minutes.

    Returns:
        nodes: List of VisitNode in topological (non-decreasing start time) order,
               including virtual start and end.
        graph: Adjacency list mapping node index → list of successor indices.
    """
    # Tunable: candidate anchor spacing per POI (minutes). 15–30 is a good range.
    ANCHOR_STEP_MIN = 15

    start_dt = day_start_dt(day_index)
    end_dt = day_end_dt(day_index)
    day_str = current_day_str(start_dt)
    step = timedelta(minutes=max(1, int(ANCHOR_STEP_MIN)))

    nodes: List[VisitNode] = []
    start_node = VisitNode(poi=None, start_dt=start_dt, end_dt=start_dt, pop=0.0, cats=[])
    nodes.append(start_node)

    # Create anchors across each POI's feasible window.
    for poi in pois:
        # Earliest feasible time from day start (respecting opening/holidays).
        vs0 = next_available_time(start_dt, poi, timedelta(0))

        open_dt = datetime.combine(start_dt.date(), poi.opening_time)
        close_dt = datetime.combine(start_dt.date(), poi.closing_time)
        latest_start = close_dt - poi.duration

        t_anchor = max(vs0, open_dt)
        while t_anchor <= latest_start:
            visit_end = t_anchor + poi.duration
            if (is_open(poi, t_anchor, day_str) and
                fits_visit(t_anchor, poi, end_dt) and
                fits_user_availability(t_anchor, visit_end, user.availability)):
                # Time-adjusted popularity based on visit start time
                time_adj_pop = get_time_adjusted_popularity(poi, t_anchor, floor=0.3)
                nodes.append(
                    VisitNode(
                        poi=poi,
                        start_dt=t_anchor,
                        end_dt=visit_end,
                        pop=time_adj_pop,
                        cats=poi_categories(poi),  # assumes canonical category strings
                    )
                )
            t_anchor += step

    end_node = VisitNode(poi=None, start_dt=end_dt, end_dt=end_dt, pop=0.0, cats=[])
    nodes.append(end_node)

    # Ensure topological order by start time (excluding virtual endpoints).
    middle = sorted(nodes[1:-1], key=lambda n: n.start_dt)
    nodes = [start_node] + middle + [end_node]

    N = len(nodes)
    graph: Dict[int, List[int]] = defaultdict(list)

    # Add edges where arrival is on or before the successor’s start.
    for i in range(N):
        for j in range(i + 1, N):
            a = nodes[i]
            b = nodes[j]

            # Avoid linking two anchors of the same POI (we’ll enforce single-visit in DP too).
            if (a.poi is not None) and (b.poi is not None) and (a.poi.id == b.poi.id):
                continue

            # Travel time (0 when either endpoint is virtual).
            tt = timedelta(0) if (a.poi is None) or (b.poi is None) else travel(a.poi, b.poi, T_zone)
            arrive = a.end_dt + tt

            if arrive <= b.start_dt:
                graph[i].append(j)

    return nodes, graph


def plan_day_dp(
    day_index: int,
    user: "User",
    candidates: List["POI"],
    T_zone: Dict[str, Dict[str, int]],
    params: DPParams,
) -> List[Tuple["POI", datetime, datetime]]:
    """
    Plan a single day using a resource-bounded DP over a DAG of anchor visits.

    State at node j:
        DP[j][(r, m, v)] = (objective_value, backpointer)

        r: int  — elapsed time from day start to end of this node (in minutes, bucketed)
        m: int  — 8-bit coverage mask over a fixed category universe
        v: int  — bitmask over POIs already visited (prevents re-visits at other anchors)

    Process:
        1) Build the feasible anchor graph for the day.
        2) Forward dynamic program in topological order, carrying (r, m, v) states.
        3) Enforce total elapsed time budget r ≤ B where B = SCHEDULE_BUDGET[user.schedule].
        4) Add popularity and newly-covered-category rewards to the objective.
        5) Apply light Pareto pruning at each node to keep frontiers compact.
        6) Backtrack from the best terminal state to recover the schedule.

    Args:
        day_index: Zero-based index for the day to plan.
        user: User preferences and trip configuration.
        candidates: List of candidate POIs for the day (unvisited so far).
        T_zone: Zone-to-zone travel time matrix in minutes.
        params: DPParams controlling objective weights and resource limits.

    Returns:
        A daily itinerary list of (POI, start_time, end_time) tuples.
        Returns [] if no feasible path makes it to the terminal node.
    """
    # Inlined category bitmask universe (assumes canonical strings).
    EXPERIENCE_UNIVERSE = (
        "Attraction", "Culture", "History", "Museum",
        "Landmark", "Modern", "Park", "Beach"
    )
    CAT_TO_BIT = {c: i for i, c in enumerate(EXPERIENCE_UNIVERSE)}

    def cat_mask(cats: List[str]) -> int:
        """Convert canonical category names to an 8-bit mask."""
        m = 0
        for c in (cats or []):
            i = CAT_TO_BIT.get(c)
            if i is not None:
                m |= (1 << i)
        return m

    def minutes_td(td: timedelta) -> int:
        """Convert timedelta to whole minutes (non-negative)."""
        return max(0, int(td.total_seconds() // 60))

    def sum_new_cov(mask_j: int, mask_prev: int, gamma: Dict[str, float]) -> float:
        """Weighted bonus for categories newly covered by node j."""
        new_bits = mask_j & (~mask_prev)
        if new_bits == 0:
            return 0.0
        s = 0.0
        for c, bit in CAT_TO_BIT.items():
            if new_bits & (1 << bit):
                s += float(gamma.get(c, 1.0))
        return s

    # 1) Build the anchor graph.
    nodes, graph = build_feasible_graph_dp(candidates, user, day_index, T_zone)

    start_dt = nodes[0].start_dt
    end_dt = nodes[-1].end_dt
    day_minutes = minutes_td(end_dt - start_dt)

    # Total elapsed time budget from SCHEDULE_BUDGET
    from ..constants import SCHEDULE_BUDGET
    B = max(0, int(SCHEDULE_BUDGET[user.schedule].total_seconds() // 60))

    def bucket(r: int) -> int:
        """Discretize elapsed time minutes to reduce state explosion."""
        b = max(1, int(params.bucket_minutes))
        return (r // b) * b

    # Build mapping: POI id → bit position for today’s visit mask.
    poi_ids_order: List[int] = []
    seen: Set[int] = set()
    for n in nodes:
        if n.poi is not None and n.poi.id not in seen:
            seen.add(n.poi.id)
            poi_ids_order.append(n.poi.id)
    poi_to_bit: Dict[int, int] = {pid: i for i, pid in enumerate(poi_ids_order)}

    # Precompute node → POI bit (or None for virtual nodes).
    node_poi_bit: List[Optional[int]] = [
        None if n.poi is None else poi_to_bit[n.poi.id] for n in nodes
    ]

    # DP frontiers per node: (r, m, v) -> (obj, prev_ptr)
    DP: List[Dict[Tuple[int, int, int], Tuple[float, Optional[Tuple[int, int, int, int]]]]] = [
        {} for _ in nodes
    ]
    start_idx = 0
    end_idx = len(nodes) - 1

    # Seed at virtual start (no resources used, no coverage, no visits).
    init_key = (0, 0, 0)
    DP[start_idx][init_key] = (0.0, None)

    # 2) Forward DP in topological order.
    for i in range(len(nodes)):
        if not DP[i]:
            continue
        a = nodes[i]

        for (r, m, v), (obj, prev) in list(DP[i].items()):
            for j in graph[i]:
                b = nodes[j]
                b_bit = node_poi_bit[j]

                # Skip if this POI was already taken earlier along the path.
                if b_bit is not None and (v & (1 << b_bit)):
                    continue

                # Compute travel (0 if either endpoint is virtual).
                tt = timedelta(0) if (a.poi is None) or (b.poi is None) else travel(a.poi, b.poi, T_zone)

                arrive = a.end_dt + tt
                vs = b.start_dt  # fixed anchor time

                # Compute total elapsed time at end of node b (from day start)
                # For virtual end node, use current elapsed time
                if b.poi is None:
                    r2 = r  # virtual end has no duration
                else:
                    r2 = minutes_td(b.end_dt - start_dt)

                # Check total elapsed time budget
                if r2 > B:
                    continue

                # Coverage + objective increment at node j.
                mask_b = cat_mask(b.cats)
                delta_cov = sum_new_cov(mask_b, m, params.gamma)
                m2 = m | mask_b

                obj2 = obj + (params.w_pop * b.pop) + (params.w_cov * delta_cov)

                # Slight tie-break preference for earlier starts.
                if params.early_start_nudge > 0 and b.poi is not None:
                    mins_from_start = minutes_td(b.start_dt - start_dt)
                    obj2 += params.early_start_nudge * (day_minutes - mins_from_start)

                # Update visit bitmask.
                v2 = v if b_bit is None else (v | (1 << b_bit))

                key = (bucket(r2), m2, v2)
                prev_ptr = (i, r, m, v)

                # Keep best objective for this condensed state.
                if (key not in DP[j]) or (obj2 > DP[j][key][0]):
                    DP[j][key] = (obj2, prev_ptr)

        # 5) Pareto prune at node i (group by (coverage_mask, visit_mask)).
        pruned: Dict[Tuple[int, int, int], Tuple[float, Optional[Tuple[int, int, int, int]]]] = {}
        groups: Dict[Tuple[int, int], List[Tuple[int, float, Optional[Tuple[int, int, int, int]]]]] = defaultdict(list)

        for (rkey, mkey, vkey), (oval, pptr) in DP[i].items():
            groups[(mkey, vkey)].append((rkey, oval, pptr))

        # Within each group, retain only non-dominated (r, obj) pairs (resource asc, obj desc).
        for (mkey, vkey), items in groups.items():
            items.sort(key=lambda x: (x[0], -x[1]))
            best_obj = -float("inf")
            for rkey, oval, pptr in items:
                if oval > best_obj:
                    best_obj = oval
                    pruned[(rkey, mkey, vkey)] = (oval, pptr)

        DP[i] = pruned

    # 6) Choose best terminal state and backtrack to recover schedule.
    if not DP[end_idx]:
        return []

    best_key, (best_obj, prev_ptr) = max(DP[end_idx].items(), key=lambda kv: kv[1][0])

    schedule: List[Tuple["POI", datetime, datetime]] = []
    cur_idx = end_idx
    cur_ptr = prev_ptr
    while cur_ptr is not None:
        i, r_prev, m_prev, v_prev = cur_ptr
        node = nodes[cur_idx]
        if node.poi is not None:
            schedule.append((node.poi, node.start_dt, node.end_dt))
        cur_idx = i
        _, cur_ptr = DP[cur_idx][(r_prev, m_prev, v_prev)]

    schedule.reverse()
    return schedule


def plan_trip_dynamic_programming(
    user: "User",
    pois: List["POI"],
    T_zone: Dict[str, Dict[str, int]],
    params: DPParams,
) -> Dict[int, List[Tuple["POI", datetime, datetime]]]:
    """
    Plan an entire multi-day trip using the multi-anchor DP day planner.

    For each day:
        1. Filter POIs to match the user's experience and budget preferences.
        2. Exclude POIs already scheduled on prior days (no repeats).
        3. Run the DP planner to get the daily schedule.
        4. Append to the trip plan and mark POIs used.

    Args:
        user: User preferences and trip configuration.
        pois: All available POIs for the trip.
        T_zone: Zone-to-zone travel time matrix in minutes.
        params: DPParams instance controlling objective and resource limits.

    Returns:
        Dictionary mapping day_number (1-based) → daily itinerary list of
        (POI, start_time, end_time) tuples.
    """
    candidate_pois = filter_by_experience_and_budget(pois, user)
    used_ids: Set[int] = set()
    plans: Dict[int, List[Tuple["POI", datetime, datetime]]] = {}

    for day in range(user.days):
        available = [p for p in candidate_pois if p.id not in used_ids]
        day_schedule = plan_day_dp(day, user, available, T_zone, params)
        plans[day + 1] = day_schedule
        for poi, _, _ in day_schedule:
            used_ids.add(poi.id)

    return plans

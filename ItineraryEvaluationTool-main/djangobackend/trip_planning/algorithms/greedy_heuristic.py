"""
Greedy heuristic algorithm for trip itinerary planning.

This module implements a fast, single-pass greedy algorithm that builds
itineraries by repeatedly selecting the highest-scoring feasible POI at each
step. The algorithm balances popularity, travel efficiency, urgency (time until
closing), and category diversity through a weighted composite scoring function.

Key Features:
    - Single-pass construction (no backtracking)
    - Greedy local optimization at each step
    - Multi-objective scoring (popularity, travel, wait, urgency, diversity)
    - Day-by-day planning with persistent trip-level state

Complexity: O(days × POIs²) time, O(POIs) space
Guarantees: Always produces a valid plan, fast execution
"""

# Standard library
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import DefaultDict, Dict, List, Optional, Set, Tuple

# Local modules
from ..constants import SCHEDULE_BUDGET
from ..entities import POI, User
from ..utils import (
    as_timedelta,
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
class GreedyParams:
    """
    Parameters controlling the behavior of the greedy day planner.

    Scoring formula for candidate visits:
        score = w_pop * popularity
              - w_travel * travel_minutes
              - w_wait * wait_minutes
              + w_urgency * urgency
              + w_div * diversity_bonus

    Attributes:
        w_pop: Weight on POI popularity in the composite score
        w_travel: Penalty weight for travel time (minutes) between POIs
        w_wait: Penalty weight for waiting time (minutes) before POI opens
        w_urgency: Positive weight for urgency (favoring POIs that close soon)
        w_div: Positive weight for diversity bonus (rewarding new categories)
        lambda_day: Mixing weight for diversity within the same day
        lambda_trip: Mixing weight for diversity across the whole trip
        eps_minutes: Small constant in urgency denominator to avoid division by zero
        gamma: Per-category importance weights (defaults to 1.0 if not specified)
        count_trip: Persistent count of category visits across the trip
    """
    w_pop: float = 1.0
    w_travel: float = 1.0
    w_wait: float = 1.0
    w_urgency: float = 0.8
    w_div: float = 0.4
    lambda_day: float = 0.6
    lambda_trip: float = 0.4
    eps_minutes: float = 5.0
    gamma: Dict[str, float] = field(default_factory=lambda: defaultdict(lambda: 1.0))
    count_trip: DefaultDict[str, int] = field(default_factory=lambda: defaultdict(int))


def plan_day_greedy(
    day_index: int,
    user: User,
    candidates: List[POI],
    T_zone: Dict[str, Dict[str, int]],
    params: GreedyParams,
) -> List[Tuple[POI, datetime, datetime]]:
    """
    Plan a single day of the trip using a greedy algorithm.

    On each iteration:
        1. Identify all feasible next POIs (respecting opening hours,
           travel constraints, daily time budget, and already-visited POIs)
        2. Score each feasible POI using the weighted formula in GreedyParams
        3. Choose the POI with the highest score and add it to the plan
        4. Advance time to the end of the chosen POI and repeat until the day ends

    Args:
        day_index: Zero-based day index (0 = first day, 1 = second day, etc.)
        user: User preferences and trip configuration
        candidates: List of candidate POIs for this day (already filtered)
        T_zone: Zone-to-zone travel time matrix in minutes
        params: GreedyParams instance controlling scoring and diversity

    Returns:
        List of (POI, start_time, end_time) tuples representing the daily itinerary
    """
    # Absolute start and end times for this day
    t = day_start_dt(day_index)
    day_end = day_end_dt(day_index)

    # Daily budget limit
    budget_td = as_timedelta(SCHEDULE_BUDGET[user.schedule])
    day_str = current_day_str(t)

    last_poi: Optional[POI] = None
    plan: List[Tuple[POI, datetime, datetime]] = []
    visited_ids: Set[str] = set()

    # Track category diversity within the day (resets each day)
    count_day: DefaultDict[str, int] = defaultdict(int)

    def minutes_td(td: timedelta) -> float:
        """Convert timedelta to minutes (non-negative)."""
        return max(0.0, td.total_seconds() / 60.0)

    # Main loop: build the day's itinerary incrementally
    while (t < day_end) and (len(visited_ids) < len(candidates)):
        feasible: List[Tuple[POI, timedelta, datetime, float]] = []

        for poi in candidates:
            if poi.id in visited_ids:
                continue

            tt = travel(last_poi, poi, T_zone)  # travel time

            # Earliest feasible start time after travel
            vs = next_available_time(t, poi, tt)

            # Enforce opening hours
            if not is_open(poi, vs, day_str):
                continue

            # Enforce day end and total elapsed time budget
            if not fits_visit(vs, poi, day_end):
                continue
            # Check total elapsed time: visit_end - day_start <= budget
            if (vs + poi.duration - day_start_dt(day_index)) > budget_td:
                continue

            # Check user availability
            if not fits_user_availability(vs, vs + poi.duration, user.availability):
                continue

            # Feature calculations for scoring
            travel_minutes = minutes_td(tt)
            wait_minutes = max(0.0, (vs - t).total_seconds() / 60.0 - travel_minutes)

            # Time until POI closes from visit start
            close_dt = datetime.combine(vs.date(), poi.closing_time)
            close_gap = max(0.0, (close_dt - vs).total_seconds() / 60.0)

            urgency = 1.0 / (params.eps_minutes + close_gap)

            # Diversity bonus from underrepresented categories
            div_day = 0.0
            div_trip = 0.0
            for c in poi_categories(poi):
                g = params.gamma[c] if c in params.gamma else 1.0
                div_day += g / (1.0 + count_day[c])
                div_trip += g / (1.0 + params.count_trip[c])
            div_bonus = params.lambda_day * div_day + params.lambda_trip * div_trip

            # Time-adjusted popularity (multiplicative approach)
            pop = get_time_adjusted_popularity(poi, vs, floor=0.3)

            # Composite score
            score = (
                params.w_pop * pop
                - params.w_travel * travel_minutes
                - params.w_wait * wait_minutes
                + params.w_urgency * urgency
                + params.w_div * div_bonus
            )

            feasible.append((poi, tt, vs, score))

        # End the day if no more feasible POIs remain
        if not feasible:
            break

        # Choose POI with highest score
        best_poi, best_tt, best_vs, _ = max(feasible, key=lambda x: x[3])

        # Record visit and update state
        ve = best_vs + best_poi.duration
        plan.append((best_poi, best_vs, ve))
        visited_ids.add(best_poi.id)

        # Update category counts for diversity tracking
        for c in poi_categories(best_poi):
            count_day[c] += 1
            params.count_trip[c] += 1

        # Advance time to after the visit
        t = ve
        last_poi = best_poi

    return plan


def plan_trip_greedy_heuristic(
    user: User,
    pois: List[POI],
    T_zone: Dict[str, Dict[str, int]],
    params: GreedyParams,
) -> Dict[int, List[Tuple[POI, datetime, datetime]]]:
    """
    Plan an entire multi-day trip using the greedy day planner.

    For each day:
        1. Filter POIs to match the user's experience and budget preferences
        2. Pass remaining unvisited POIs to the greedy day planner
        3. Append the resulting daily itinerary to the trip plan

    Args:
        user: User preferences and trip configuration
        pois: All available POIs for the trip
        T_zone: Zone-to-zone travel time matrix in minutes
        params: GreedyParams instance controlling scoring and diversity

    Returns:
        Dictionary mapping day_number (1-based) → daily itinerary list of
        (POI, start_time, end_time) tuples
    """
    candidate_pois = filter_by_experience_and_budget(pois, user)
    used_ids: Set[str] = set()
    plans: Dict[int, List[Tuple[POI, datetime, datetime]]] = {}

    # Reset trip-level category counts at trip start
    params.count_trip = defaultdict(int)

    for day in range(user.days):
        remaining = [p for p in candidate_pois if p.id not in used_ids]
        day_plan = plan_day_greedy(day, user, remaining, T_zone, params)
        plans[day + 1] = day_plan
        used_ids.update(p.id for (p, _, _) in day_plan)

    return plans

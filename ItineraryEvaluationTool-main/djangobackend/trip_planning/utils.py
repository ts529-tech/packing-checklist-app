"""
Utility functions for trip itinerary planning.

This module provides shared helper functions used across all planning algorithms:
- POI filtering based on user preferences
- Time and date manipulation
- Feasibility checks (opening hours, schedule constraints)
- Travel time calculations

Global State:
    BASE_DAY: Module-level datetime representing the trip start date.
              Must be set before calling day_start_dt() or day_end_dt().
              Typically set by user_generator.py or simulation_framework.py.
"""

from datetime import datetime, time, timedelta
from typing import Dict, List, Optional, Tuple

from .constants import DAY_END, DAY_START
from .entities import POI, User

# Global trip anchor date (must be set before planning)
# This is set externally by calling code (e.g., user_generator.py)
BASE_DAY: datetime = datetime(2025, 1, 1)  # Default placeholder


def filter_by_experience_and_budget(pois: List[POI], user: User) -> List[POI]:
    """
    Filter POIs matching user's experience preferences and budget constraints.

    Budget filtering logic:
    - If user budget is "$", only "$" POIs qualify
    - If user budget is "$$", "$" and "$$" POIs qualify
    - If user budget is "$$$", "$", "$$", and "$$$" POIs qualify

    Args:
        pois: List of candidate POIs
        user: User profile with experience and budget preferences

    Returns:
        Filtered list of POIs that match user's experiences AND budget
    """
    # Map budget levels to numeric values for comparison
    budget_levels = {"$": 1, "$$": 2, "$$$": 3}
    user_budget_level = budget_levels.get(user.budget, 3)  # Default to highest if invalid

    return [
        poi for poi in pois
        if (poi.categories & user.experiences)  # At least one category matches
        and budget_levels.get(poi.cost_category, 3) <= user_budget_level  # POI cost <= user budget
    ]


def fits_user_availability(
    visit_start: datetime,
    visit_end: datetime,
    availability: List[Tuple[time, time]]
) -> bool:
    """
    Check if a visit fits entirely within one of the user's availability windows.

    A visit is valid only if it starts and ends within a single availability window.
    This does NOT allow waiting for the next availability window.

    Example:
        availability = [(time(9,0), time(12,0)), (time(14,0), time(20,0))]

        Visit 10:00-11:00 → True (fits in window 1)
        Visit 11:00-12:30 → False (extends past window 1 end)
        Visit 13:00-15:00 → False (starts before window 2, crosses boundary)
        Visit 15:00-16:00 → True (fits in window 2)

    Args:
        visit_start: Visit start datetime
        visit_end: Visit end datetime
        availability: List of (start_time, end_time) tuples for available windows

    Returns:
        True if visit fits entirely within one availability window, False otherwise

    Note:
        If availability is empty, returns False (user never available).
        Visit times are compared as time objects (hours/minutes only).
    """
    if not availability:
        return False

    visit_start_time = visit_start.time()
    visit_end_time = visit_end.time()

    for (window_start, window_end) in availability:
        # Check if visit fits entirely within this window
        if visit_start_time >= window_start and visit_end_time <= window_end:
            return True

    return False


def day_start_dt(day_idx: int) -> datetime:
    """
    Convert day index to absolute datetime for day start.

    Args:
        day_idx: Zero-based day index (0 = first day, 1 = second day, etc.)

    Returns:
        Absolute datetime combining BASE_DAY + day_idx with DAY_START time

    Note:
        Requires BASE_DAY to be set before calling.
    """
    d = BASE_DAY + timedelta(days=day_idx)
    return datetime.combine(d.date(), DAY_START.time())


def day_end_dt(day_idx: int) -> datetime:
    """
    Convert day index to absolute datetime for day end.

    Args:
        day_idx: Zero-based day index (0 = first day, 1 = second day, etc.)

    Returns:
        Absolute datetime combining BASE_DAY + day_idx with DAY_END time

    Note:
        Requires BASE_DAY to be set before calling.
    """
    d = BASE_DAY + timedelta(days=day_idx)
    return datetime.combine(d.date(), DAY_END.time())


def current_day_str(dt: datetime) -> str:
    """
    Format datetime as YYYY-MM-DD string for holiday checks.

    Args:
        dt: Datetime to format

    Returns:
        Date string in YYYY-MM-DD format
    """
    return dt.strftime("%Y-%m-%d")


def is_open(poi: POI, visit_start: datetime, day_str: str) -> bool:
    """
    Check if POI is open at the proposed visit time.

    Validates that:
    1. POI is not closed for holiday on this day
    2. Visit starts at or after opening time
    3. Visit ends at or before closing time

    Args:
        poi: Point of interest to check
        visit_start: Proposed visit start time
        day_str: Date string (YYYY-MM-DD) for holiday lookup

    Returns:
        True if POI is open and visit fits within operating hours
    """
    if day_str in poi.holidays:
        return False

    start_t = visit_start.time()
    end_t = (visit_start + poi.duration).time()

    return (start_t >= poi.opening_time) and (end_t <= poi.closing_time)


def travel(
    last: Optional[POI],
    current: Optional[POI],
    T_zone: Dict[str, Dict[str, int]]
) -> timedelta:
    """
    Calculate travel time between two POIs using zone-based matrix.

    Args:
        last: Previous POI (or None if starting day)
        current: Next POI (or None if ending day)
        T_zone: Zone-to-zone travel time matrix (minutes)

    Returns:
        Travel time as timedelta, or zero if either POI is None
    """
    if last is None or current is None:
        return timedelta(minutes=0)

    return timedelta(minutes=T_zone[last.zone][current.zone])


def next_available_time(
    current_time: datetime,
    poi: POI,
    travel_time: timedelta
) -> datetime:
    """
    Calculate earliest feasible start time at a POI.

    Accounts for travel time and waiting for POI to open if needed.

    Args:
        current_time: Current time cursor
        poi: Target POI to visit
        travel_time: Time required to travel to POI

    Returns:
        Earliest time visit can start (after travel + possible wait for opening)
    """
    arrive = current_time + travel_time

    # Create opening datetime on same date as arrival
    open_dt = arrive.replace(
        hour=poi.opening_time.hour,
        minute=poi.opening_time.minute,
        second=0,
        microsecond=0
    )

    # Wait for opening if we arrive early
    return max(arrive, open_dt)


def fits_visit(visit_start: datetime, poi: POI, day_end: datetime) -> bool:
    """
    Check if a visit can be completed before day ends.

    Args:
        visit_start: Proposed visit start time
        poi: POI to visit
        day_end: End of day time limit

    Returns:
        True if visit ends before or at day_end
    """
    return (visit_start + poi.duration) <= day_end


def time_to_minutes(dt: datetime) -> int:
    """
    Convert time-of-day to minutes since midnight.

    Args:
        dt: Datetime with time-of-day

    Returns:
        Minutes since midnight (0-1439)
    """
    return dt.hour * 60 + dt.minute


def datetime_to_day_minutes(dt: datetime, day_start: datetime) -> int:
    """
    Convert absolute datetime to offset minutes from day start.

    Args:
        dt: Absolute datetime
        day_start: Reference day start datetime

    Returns:
        Minutes elapsed since day_start
    """
    return int((dt - day_start).total_seconds() // 60)


def as_timedelta(x: timedelta | int) -> timedelta:
    """
    Normalize schedule budget to timedelta.

    Args:
        x: Either a timedelta or integer (interpreted as minutes)

    Returns:
        Normalized timedelta
    """
    if isinstance(x, timedelta):
        return x
    return timedelta(minutes=int(x))


def poi_categories(poi: POI) -> List[str]:
    """
    Extract category list from POI (handles both set and list formats).

    Args:
        poi: POI with categories attribute

    Returns:
        List of category strings
    """
    cats = poi.categories

    # Convert set/frozenset to list
    if isinstance(cats, (set, frozenset)):
        return list(cats)

    return list(cats) if cats else []


def get_hourly_suitability(poi: POI, visit_start: datetime) -> float:
    """
    Get hourly visit suitability for a POI at a specific time.

    The suitability score represents how worthwhile it is to visit the POI
    at that specific hour, accounting for factors like crowding, lighting,
    atmosphere, and time-specific features.

    Args:
        poi: Point of interest
        visit_start: Proposed visit start datetime

    Returns:
        Suitability score on 1.0-10.0 scale. Returns 5.5 (neutral) if no data available.

    Example:
        >>> poi = POI(..., hourly_visit_suitability={"09:00": 8.0, "17:00": 5.0})
        >>> morning = datetime(2025, 1, 1, 9, 0)
        >>> get_hourly_suitability(poi, morning)
        8.0
    """
    if not poi.hourly_visit_suitability:
        return 5.5  # Neutral default (mid-range of 1-10 scale)

    # Format hour as "HH:00" string
    hour_key = f"{visit_start.hour:02d}:00"
    return poi.hourly_visit_suitability.get(hour_key, 5.5)


def get_time_adjusted_popularity(
    poi: POI,
    visit_start: datetime,
    floor: float = 0.3
) -> float:
    """
    Calculate time-adjusted popularity using multiplicative approach.

    This applies hourly suitability as a multiplier to the base popularity,
    with a safety floor to prevent extreme value degradation.

    Multiplier formula:
        multiplier = floor + (1 - floor) × (suitability / 10.0)

    With default floor=0.3:
        - suitability=1.0 (worst)  → multiplier=0.30 (gets 30% of base popularity)
        - suitability=5.5 (neutral) → multiplier=0.685 (gets 68.5% of base popularity)
        - suitability=10.0 (best)  → multiplier=1.0 (gets 100% of base popularity)

    Args:
        poi: Point of interest
        visit_start: Proposed visit start datetime
        floor: Minimum multiplier (0.0-1.0). Default 0.3 means worst time retains 30% of value.

    Returns:
        Time-adjusted popularity score

    Example:
        >>> poi = POI(popularity=4.5, hourly_visit_suitability={"09:00": 9.0, "16:00": 3.0})
        >>> morning = datetime(2025, 1, 1, 9, 0)
        >>> afternoon = datetime(2025, 1, 1, 16, 0)
        >>> get_time_adjusted_popularity(poi, morning)
        4.365  # 4.5 × (0.3 + 0.7 × 0.9)
        >>> get_time_adjusted_popularity(poi, afternoon)
        2.295  # 4.5 × (0.3 + 0.7 × 0.3)
    """
    suitability = get_hourly_suitability(poi, visit_start)

    # Compute multiplier with safety floor
    # multiplier ranges from floor (at suit=0) to 1.0 (at suit=10)
    multiplier = floor + (1.0 - floor) * (suitability / 10.0)

    return poi.popularity * multiplier


def get_average_suitability(poi: POI, hour_start: int = 9, hour_end: int = 20) -> float:
    """
    Calculate average hourly suitability for a POI across typical visit hours.

    Useful for algorithms that need a single representative suitability value
    (e.g., CP-SAT simplified approach, heuristic estimates).

    Args:
        poi: Point of interest
        hour_start: Start of typical visit window (hour 0-23)
        hour_end: End of typical visit window (hour 0-23)

    Returns:
        Average suitability across the hour range, or 5.5 if no data.

    Example:
        >>> poi = POI(..., hourly_visit_suitability={"09:00": 8, "10:00": 9, "11:00": 9})
        >>> get_average_suitability(poi, 9, 11)
        8.67
    """
    if not poi.hourly_visit_suitability:
        return 5.5

    hour_keys = [f"{h:02d}:00" for h in range(hour_start, hour_end + 1)]
    suitabilities = [
        poi.hourly_visit_suitability.get(hk, 5.5)
        for hk in hour_keys
    ]

    return sum(suitabilities) / len(suitabilities) if suitabilities else 5.5

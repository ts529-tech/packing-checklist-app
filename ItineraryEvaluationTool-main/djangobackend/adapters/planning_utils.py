from typing import Iterable, Set, Any
from datetime import datetime, timedelta, time


def normalize_experiences(xs: Iterable) -> Set[str]:
    return {str(getattr(x, "value", x)).strip().lower() for x in (xs or [])}


def normalize_transportations(xs: Iterable) -> Set[str]:
    return {str(getattr(x, "value", x)).strip().lower() for x in (xs or [])}


def intersects(a: Iterable[str], b: Iterable[str]) -> bool:
    """
    Check if two sets of categories/experiences have any overlap.
    Uses case-insensitive matching.
    """
    try:
        set_a = {str(x).strip().lower() for x in a if x}
        set_b = {str(x).strip().lower() for x in b if x}
        return bool(set_a & set_b)
    except (TypeError, AttributeError):
        aa = [str(x) for x in a if x]
        bb = [str(x) for x in b if x]
        set_a = {x.strip().lower() for x in aa}
        set_b = {x.strip().lower() for x in bb}
        return bool(set_a & set_b)


def get_categories(poi: Any) -> Set[str]:
    cats = getattr(poi, "categories", None) or getattr(poi, "category", None)
    if not cats:
        return set()
    if isinstance(cats, (set, frozenset, list, tuple)):
        return {str(c).strip().lower() for c in cats if c}
    if isinstance(cats, str):
        return {cats.strip().lower()}
    return {str(cats).strip().lower()}


def get_transportations(poi: Any) -> Set[str]:
    trans = getattr(poi, "transportations", None) or getattr(
        poi, "transportationOptions", None
    )
    if not trans:
        return set()
    if isinstance(trans, (set, frozenset, list, tuple)):
        return {str(t).strip().lower() for t in trans if t}
    if isinstance(trans, str):
        return {trans.strip().lower()}
    return {str(trans).strip().lower()}


def duration_td(poi: Any) -> timedelta:
    dur = getattr(poi, "duration", None)
    if isinstance(dur, timedelta):
        return dur
    dur_min = getattr(poi, "duration_min", None)
    if isinstance(dur_min, (int, float)):
        return timedelta(minutes=int(dur_min))
    return timedelta(minutes=60)


def next_available_time(
    current_time: datetime, poi: Any, travel_time: timedelta
) -> datetime:
    arrive = current_time + travel_time
    ot = getattr(poi, "opening_time", None)
    if isinstance(ot, time):
        open_dt = arrive.replace(
            hour=ot.hour, minute=ot.minute, second=0, microsecond=0
        )
        return max(arrive, open_dt)
    return arrive


def is_open_in_window(poi: Any, visit_start: datetime) -> bool:
    ot = getattr(poi, "opening_time", None)
    ct = getattr(poi, "closing_time", None)
    if not isinstance(ot, time) or not isinstance(ct, time):
        return True
    from datetime import (
        timedelta as _td,
    )  # local import to avoid top-level dependency here

    end_t = (
        visit_start
        + (
            getattr(poi, "duration", None)
            if isinstance(getattr(poi, "duration", None), _td)
            else duration_td(poi)
        )
    ).time()
    start_t = visit_start.time()
    return (start_t >= ot) and (end_t <= ct)


def get_hourly_suitability(poi: Any, visit_start: datetime) -> float:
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
    hourly_visit_suitability = getattr(poi, "hourly_visit_suitability", None)
    if not hourly_visit_suitability:
        return 5.5  # Neutral default (mid-range of 1-10 scale)

    # Format hour as "HH:00" string
    hour_key = f"{visit_start.hour:02d}:00"
    return hourly_visit_suitability.get(hour_key, 5.5)


def get_time_adjusted_popularity(
    poi: Any,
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
    popularity = getattr(poi, "popularity", 0.0)

    # Compute multiplier with safety floor
    # multiplier ranges from floor (at suit=0) to 1.0 (at suit=10)
    multiplier = floor + (1.0 - floor) * (suitability / 10.0)

    return popularity * multiplier


def get_average_suitability(poi: Any, hour_start: int = 9, hour_end: int = 20) -> float:
    """
    Calculate average hourly suitability for a POI across typical visit hours.

    Args:
        poi: Point of interest
        hour_start: Start hour (inclusive, 0-23). Default 9 (9am).
        hour_end: End hour (inclusive, 0-23). Default 20 (8pm).

    Returns:
        Average suitability score across the time range, or 5.5 if no data available.

    Example:
        >>> poi = POI(hourly_visit_suitability={"09:00": 8.0, "10:00": 9.0, "11:00": 10.0})
        >>> get_average_suitability(poi, hour_start=9, hour_end=11)
        9.0
    """
    hourly_visit_suitability = getattr(poi, "hourly_visit_suitability", None)
    if not hourly_visit_suitability:
        return 5.5

    scores = []
    for h in range(hour_start, hour_end + 1):
        hour_key = f"{h:02d}:00"
        if hour_key in hourly_visit_suitability:
            scores.append(hourly_visit_suitability[hour_key])

    if not scores:
        return 5.5

    return sum(scores) / len(scores)

"""
Adapter layer for trip planning algorithms.

This module bridges the gap between:
- Django-based POI/API models
- Trip planning algorithm dataclass-based models

It handles:
1. Data model conversions (POI, User)
2. Algorithm invocation
3. Result conversion back to Django serializable format
"""

from collections import defaultdict
from dataclasses import field
from datetime import datetime, time, timedelta
from typing import Dict, List, Optional, Set, Tuple

# Import from local trip_planning module
from ..trip_planning.entities import POI as TP_POI, User as TP_User
from ..trip_planning.algorithms.greedy_heuristic import plan_trip_greedy_heuristic, GreedyParams
from ..trip_planning.algorithms.dynamic_programming import plan_trip_dynamic_programming, DPParams
from ..trip_planning.constants import SCHEDULE_BUDGET as TP_SCHEDULE_BUDGET
from ..trip_planning import utils as tp_utils  # For setting BASE_DAY

# Import from Django models
from ..dao.poi import POI as DC_POI
from ..entities.input_entities import (
    Experience,
    TravelSchedule,
    Itinerary,
    ItineraryPlace,
    PlanningAlgo,
)


def convert_poi_to_trip_planning(dc_poi: DC_POI) -> TP_POI:
    """
    Convert Django POI to TripPlanningAlgorithms POI.

    Key differences:
    - zone: int → str
    - duration_min: int → timedelta
    - categories: list/set → Set[str]

    Args:
        dc_poi: Django POI object

    Returns:
        TripPlanningAlgorithms POI dataclass
    """
    # Convert zone from int to string
    zone_str = str(dc_poi.zone)

    # Convert duration from minutes (int) to timedelta
    duration_td = timedelta(minutes=dc_poi.duration_min)

    # Ensure categories is a Set[str] (lowercase for TripPlanning compatibility)
    categories = {cat.lower() for cat in dc_poi.categories} if dc_poi.categories else set()

    # Get optional fields with defaults
    lat = dc_poi.lat if dc_poi.lat is not None else 0.0
    lon = dc_poi.lon if dc_poi.lon is not None else 0.0
    cost_category = dc_poi.cost_category if dc_poi.cost_category else "$$"

    # Holidays - convert to Set[str] in YYYY-MM-DD format
    holidays = set()  # Django POI model doesn't track holidays currently

    # Hourly visit suitability
    hourly_suitability = dict(dc_poi.hourly_visit_suitability) if dc_poi.hourly_visit_suitability else {}

    return TP_POI(
        id=dc_poi.id,
        name=dc_poi.name,
        zone=zone_str,
        categories=categories,
        opening_time=dc_poi.opening_time,
        closing_time=dc_poi.closing_time,
        duration=duration_td,
        popularity=dc_poi.popularity,
        cost_category=cost_category,
        holidays=holidays,
        lat=lat,
        lon=lon,
        hourly_visit_suitability=hourly_suitability,
    )


def convert_to_user(
    days: int,
    experiences: List[Experience],
    schedule: TravelSchedule,
    destination_id: str,
    budget: str = "$$",
    availability: Optional[List[Tuple[time, time]]] = None,
) -> TP_User:
    """
    Convert API request parameters to TripPlanningAlgorithms User object.

    Args:
        days: Number of trip days
        experiences: List of Experience enums
        schedule: TravelSchedule enum
        destination_id: Destination identifier
        budget: Budget level ("$", "$$", "$$$")
        availability: Optional time windows per day

    Returns:
        TripPlanningAlgorithms User dataclass
    """
    # Convert experiences to Set[str]
    experience_set = {exp.value.lower() for exp in experiences}

    # Convert schedule to string
    schedule_str = schedule.value.capitalize()  # "BALANCED" → "Balanced"

    # Extract city name from destination_id
    # "Los_Angeles|California|United_States" → "Los Angeles"
    city_name = destination_id.split("|")[0].replace("_", " ")

    # Default availability: 9am-8pm
    if availability is None:
        availability = [(time(9, 0), time(20, 0))]

    return TP_User(
        destination_city=city_name,
        days=days,
        experiences=experience_set,
        budget=budget,
        schedule=schedule_str,
        availability=availability,
        food={},  # No meal planning for now
    )


def convert_zone_matrix(dc_zone_matrix: Dict[int, Dict[int, int]]) -> Dict[str, Dict[str, int]]:
    """
    Convert Django's integer zone matrix to TripPlanning's string zone matrix.

    Args:
        dc_zone_matrix: Zone matrix with int keys (e.g., T_zone[1][2] = 15)

    Returns:
        Zone matrix with str keys (e.g., T_zone["1"]["2"] = 15)
    """
    str_matrix: Dict[str, Dict[str, int]] = {}

    for from_zone, destinations in dc_zone_matrix.items():
        from_str = str(from_zone)
        str_matrix[from_str] = {}
        for to_zone, minutes in destinations.items():
            to_str = str(to_zone)
            str_matrix[from_str][to_str] = minutes

    return str_matrix


def convert_result_to_itinerary(
    day_plans: Dict[int, List[Tuple[TP_POI, datetime, datetime]]],
    algorithm_name: PlanningAlgo,
    algorithm_version: str,
) -> Itinerary:
    """
    Convert TripPlanningAlgorithms result to Django Itinerary.

    Args:
        day_plans: Dict mapping day_number (1-based) to list of (POI, start, end) tuples
        algorithm_name: Algorithm enum
        algorithm_version: Version string

    Returns:
        Itinerary object with all days' places combined in chronological order
    """
    all_places: List[ItineraryPlace] = []

    # Get BASE_DAY from TripPlanning utils for reference
    from datetime import timezone

    # Process days in order
    for day_num in sorted(day_plans.keys()):
        day_plan = day_plans[day_num]

        for tp_poi, start_dt, end_dt in day_plan:
            # Convert POI categories back to set
            categories = set(tp_poi.categories)

            # TIMEZONE FIX: TripPlanning returns naive datetimes that represent
            # Los Angeles local time (PST/PDT = UTC-8/-7)
            # Server may be running in UTC, so we need to explicitly convert

            # Since the trip is in Los Angeles, treat datetimes as America/Los_Angeles
            from datetime import timezone, timedelta as td

            # Los Angeles is UTC-8 (PST) or UTC-7 (PDT)
            # In January (winter), it's PST = UTC-8
            la_offset = td(hours=-8)
            la_tz = timezone(la_offset)

            # Make the naive datetime timezone-aware in LA timezone
            start_dt_aware = start_dt.replace(tzinfo=la_tz)
            end_dt_aware = end_dt.replace(tzinfo=la_tz)

            # Now convert to UTC timestamp
            from_ts = int(start_dt_aware.timestamp())
            to_ts = int(end_dt_aware.timestamp())

            place = ItineraryPlace(
                place_id=tp_poi.id,
                place_name=tp_poi.name,
                from_timestamp_sec=from_ts,
                to_timestamp_sec=to_ts,
                place_category=categories,
            )
            all_places.append(place)

    return Itinerary(
        places=all_places,
        planning_algo=algorithm_name,
        algo_version=algorithm_version,
    )


def plan_multiday_trip_greedy(
    days: int,
    pois: List[DC_POI],
    destination_id: str,
    experiences: List[Experience],
    schedule: TravelSchedule,
    T_zone: Dict[int, Dict[int, int]],
    budget: str = "$$",
    availability: Optional[List[Tuple[time, time]]] = None,
    start_datetime: Optional[datetime] = None,
) -> Itinerary:
    """
    Plan a multi-day trip using the TripPlanningAlgorithms greedy algorithm.

    This is the main adapter function that:
    1. Converts Django models to TripPlanning models
    2. Invokes the TripPlanning greedy algorithm
    3. Converts results back to Django Itinerary

    Args:
        days: Number of trip days
        pois: List of Django POI objects
        destination_id: Destination identifier
        experiences: User's desired experiences
        schedule: Schedule intensity
        T_zone: Travel time matrix (int zones)
        budget: Budget level ("$", "$$", or "$$$")
        availability: Optional time windows per day

    Returns:
        Itinerary object containing all planned visits
    """
    # Set BASE_DAY in TripPlanningAlgorithms using user's start datetime or fallback
    if start_datetime:
        tp_utils.BASE_DAY = start_datetime
    else:
        # Fallback to hardcoded date for backward compatibility
        from ..views.single_algo_view import TRIP_START_DATE
        tp_utils.BASE_DAY = TRIP_START_DATE

    # Convert POIs
    tp_pois = [convert_poi_to_trip_planning(poi) for poi in pois]

    # Convert User
    user = convert_to_user(days, experiences, schedule, destination_id, budget=budget, availability=availability)

    # Convert zone matrix
    tp_zone_matrix = convert_zone_matrix(T_zone)

    # Create algorithm parameters
    params = GreedyParams()

    # Run the TripPlanning algorithm
    day_plans = plan_trip_greedy_heuristic(user, tp_pois, tp_zone_matrix, params)

    # Convert result back
    itinerary = convert_result_to_itinerary(
        day_plans,
        PlanningAlgo.ALGO_GREEDY,
        "0.5-multiday-adapted"
    )

    return itinerary


def plan_multiday_trip_dp(
    days: int,
    pois: List[DC_POI],
    destination_id: str,
    experiences: List[Experience],
    schedule: TravelSchedule,
    T_zone: Dict[int, Dict[int, int]],
    budget: str = "$$",
    availability: Optional[List[Tuple[time, time]]] = None,
    start_datetime: Optional[datetime] = None,
) -> Itinerary:
    """
    Plan a multi-day trip using the TripPlanningAlgorithms DP algorithm.

    Args:
        days: Number of trip days
        pois: List of Django POI objects
        destination_id: Destination identifier
        experiences: User's desired experiences
        schedule: Schedule intensity
        T_zone: Travel time matrix (int zones)
        budget: Budget level ("$", "$$", or "$$$")
        availability: Optional time windows per day

    Returns:
        Itinerary object containing all planned visits
    """
    # Set BASE_DAY in TripPlanningAlgorithms using user's start datetime or fallback
    if start_datetime:
        tp_utils.BASE_DAY = start_datetime
    else:
        # Fallback to hardcoded date for backward compatibility
        from ..views.single_algo_view import TRIP_START_DATE
        tp_utils.BASE_DAY = TRIP_START_DATE

    # Convert POIs
    tp_pois = [convert_poi_to_trip_planning(poi) for poi in pois]

    # Convert User
    user = convert_to_user(days, experiences, schedule, destination_id, budget=budget, availability=availability)

    # Convert zone matrix
    tp_zone_matrix = convert_zone_matrix(T_zone)

    # Create algorithm parameters
    params = DPParams()

    # Run the TripPlanning algorithm
    day_plans = plan_trip_dynamic_programming(user, tp_pois, tp_zone_matrix, params)

    # Convert result back
    itinerary = convert_result_to_itinerary(
        day_plans,
        PlanningAlgo.ALGO_DP,
        "0.3-multiday-adapted"
    )

    return itinerary

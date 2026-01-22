from __future__ import annotations

from typing import Dict, List, Any
import json
import os
from datetime import time

from .city_id_converter import get_ids_from_city_names, get_city_name_from_id
from .poi import POI
from ..settings import is_production


def get_pois_file_content() -> str:
    if is_production():
        from .gcs_client import get_pois_file
        return get_pois_file()
    else:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_file_path = os.path.join(current_dir, "sample_poi_data.json")
        with open(json_file_path, "r", encoding="utf-8") as f:
            return f.read()


def _parse_hhmm_to_time(v: Any) -> time | None:
    if isinstance(v, time):
        return v
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        try:
            hh, mm = s.split(":")
            return time(int(hh), int(mm))
        except Exception:
            return None
    return None


def _as_list(x: Any) -> List[Any]:
    if x is None:
        return []
    if isinstance(x, list):
        return x
    if isinstance(x, (tuple, set, frozenset)):
        return list(x)
    if isinstance(x, str):
        s = x.strip()
        if not s:
            return []
        if "|" in s:
            return [t.strip() for t in s.split("|") if t.strip()]
        if "," in s:
            return [t.strip() for t in s.split(",") if t.strip()]
        return [s]
    return [x]


def _build_poi_from_json(p: Dict[str, Any]) -> POI:
    poi_id = str(p.get("id", ""))
    name = str(p.get("name", ""))

    try:
        zone_val = int(p.get("zone", 0))
    except (ValueError, TypeError):
        zone_val = 0

    popularity = float(p.get("popularity", 0.0))
    categories = _as_list(p.get("category"))  # JSON uses "category": [...]
    transportations = _as_list(p.get("transportationOptions"))
    holidays = _as_list(p.get("yearlyHolidays"))

    opening_time_val = _parse_hhmm_to_time(p.get("openingTime")) or time(9, 0)
    closing_time_val = _parse_hhmm_to_time(p.get("closingTime")) or time(18, 0)

    try:
        duration_min = int(p.get("duration", 60))
    except (ValueError, TypeError):
        duration_min = 60

    # New fields: latitude, longitude, cost_category, hourly_visit_suitability
    lat = None
    lon = None
    if "latitude" in p:
        try:
            lat = float(p["latitude"])
        except (ValueError, TypeError):
            lat = None
    if "longitude" in p:
        try:
            lon = float(p["longitude"])
        except (ValueError, TypeError):
            lon = None

    cost_category = p.get("costCategory", None)
    hourly_visit_suitability = p.get("hourlyVisitSuitability", None)
    if hourly_visit_suitability is not None and isinstance(hourly_visit_suitability, dict):
        # Ensure all values are floats
        hourly_visit_suitability = {k: float(v) for k, v in hourly_visit_suitability.items()}

    return POI(
        poi_id,
        name,
        zone_val,
        popularity,
        categories,
        transportations,
        holidays,
        opening_time_val,
        closing_time_val,
        duration_min,
        lat=lat,
        lon=lon,
        cost_category=cost_category,
        hourly_visit_suitability=hourly_visit_suitability,
    )


def get_all_pois_by_destination() -> Dict[str, List[POI]]:
    all_pois: Dict[str, List[POI]] = {}
    for city_id in ALL_CITY_IDS:
        city_name = get_city_name_from_id(
            city_id
        )  # e.g., "Aarhus, Central Denmark, Denmark"
        json_pois = WHOLE_DB.get(city_name, [])
        poi_objects = [_build_poi_from_json(p) for p in json_pois]
        all_pois[city_id] = poi_objects
    return all_pois


def get_all_pois() -> Dict[str, POI]:
    all_pois: Dict[str, POI] = {}
    for city in ALL_CITY_IDS:
        for poi_obj in ALL_POIS_BY_DESTINATION[city]:
            all_pois[poi_obj.id] = poi_obj
    return all_pois


print("### Loading POIs from sample_poi_data.json ###")
WHOLE_DB: Dict[str, List[Dict[str, Any]]] = json.loads(get_pois_file_content())
ALL_CITY_IDS: List[str] = get_ids_from_city_names(list(WHOLE_DB.keys()))
ALL_POIS_BY_DESTINATION: Dict[str, List[POI]] = get_all_pois_by_destination()
ALL_POIS: Dict[str, POI] = get_all_pois()
print("Loading POIs done")

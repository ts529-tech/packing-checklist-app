"""
Core data models for trip itinerary planning.

This module defines the fundamental entities used throughout the trip planning
algorithms: Points of Interest (POIs) and User preferences.
"""

from dataclasses import dataclass, field
from datetime import time, timedelta
from typing import Dict, List, Set, Tuple


@dataclass
class POI:
    """
    Point of Interest (POI) representing a visitable location.

    A POI encapsulates all information needed to schedule a visit: location,
    timing constraints (opening hours, duration), popularity, cost category,
    and categorization.

    Attributes:
        id: Unique identifier for the POI
        name: Human-readable name
        zone: Geographic zone identifier (for travel time calculations)
        categories: Set of category tags (e.g., "Museum", "Park", "Landmark")
        opening_time: Daily opening time
        closing_time: Daily closing time
        duration: Typical visit duration
        popularity: Popularity score (higher is better, typically 0-5)
        cost_category: Cost level ("$", "$$", or "$$$")
        holidays: Set of dates when POI is closed (YYYY-MM-DD strings)
        lat: Latitude coordinate
        lon: Longitude coordinate
        hourly_visit_suitability: Time-dependent quality scores (1-10 scale)
                                   mapping "HH:00" -> suitability value
    """
    id: str
    name: str
    zone: str
    categories: Set[str]
    opening_time: time
    closing_time: time
    duration: timedelta
    popularity: float
    cost_category: str
    holidays: Set[str]
    lat: float
    lon: float
    hourly_visit_suitability: Dict[str, float] = field(default_factory=dict)


@dataclass
class User:
    """
    User profile encoding trip preferences and constraints.

    Represents a traveler's requirements for trip planning, including destination,
    duration, experience preferences, budget constraints, schedule intensity,
    availability windows, and meal preferences.

    Attributes:
        destination_city: Target destination city name
        days: Number of days for the trip
        experiences: Set of desired experience categories
        budget: Budget level ("$", "$$", or "$$$") - filters POIs at or below this level
        schedule: Schedule intensity ("Relaxed", "Balanced", or "Packed")
        availability: List of time windows when user is available each day.
                     Each window is (start_time, end_time).
                     Default: [(time(9,0), time(20,0))] - available all day.
                     Example: [(time(9,0), time(12,0)), (time(14,0), time(20,0))]
                     means available 9am-12pm and 2pm-8pm (lunch break).
        food: Meal preferences mapping meal names to boolean inclusion
    """
    destination_city: str
    days: int
    experiences: Set[str]
    budget: str
    schedule: str
    availability: List[Tuple[time, time]] = field(default_factory=lambda: [(time(9, 0), time(20, 0))])
    food: Dict[str, bool] = field(default_factory=dict)

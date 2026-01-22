"""
Global constants for trip itinerary planning.

This module defines shared constants used across all algorithms:
- Schedule budgets for different travel intensities
- Daily time windows for visiting POIs
- Inter-zone travel time matrix
"""

from datetime import datetime, timedelta
from typing import Dict

# Schedule budgets: maximum total day length (sightseeing + travel + wait) per day
# This represents the elapsed time from day start to the end of the last visit
SCHEDULE_BUDGET: Dict[str, timedelta] = {
    "Relaxed": timedelta(hours=5),   # 5-hour day (finish by 14:00)
    "Balanced": timedelta(hours=7),  # 7-hour day (finish by 16:00)
    "Packed": timedelta(hours=9),    # 9-hour day (finish by 18:00)
}

# Default daily time window for POI visits
DAY_START = datetime.strptime("09:00", "%H:%M")  # Start time for each day
DAY_END = datetime.strptime("20:00", "%H:%M")    # End time for each day

# Inter-zone travel time matrix (minutes between geographic zones)
# Supports both string zones (A-E) and integer zones (1-10)
# For Los Angeles: zones 1, 3, 4, 5 represent different areas of the city
T_zone: Dict = {
    # String zones (legacy support)
    "A": {"A": 10, "B": 20, "C": 25, "D": 30, "E": 35},
    "B": {"A": 20, "B": 10, "C": 15, "D": 25, "E": 30},
    "C": {"A": 25, "B": 15, "C": 10, "D": 20, "E": 25},
    "D": {"A": 30, "B": 25, "C": 20, "D": 10, "E": 15},
    "E": {"A": 35, "B": 30, "C": 25, "D": 15, "E": 10},

    # Integer zones (for Los Angeles and other cities)
    # Travel times based on zone proximity (closer zones = less travel time)
    1: {1: 10, 2: 15, 3: 20, 4: 25, 5: 30, 6: 35, 7: 40, 8: 45, 9: 50, 10: 55},
    2: {1: 15, 2: 10, 3: 15, 4: 20, 5: 25, 6: 30, 7: 35, 8: 40, 9: 45, 10: 50},
    3: {1: 20, 2: 15, 3: 10, 4: 15, 5: 20, 6: 25, 7: 30, 8: 35, 9: 40, 10: 45},
    4: {1: 25, 2: 20, 3: 15, 4: 10, 5: 15, 6: 20, 7: 25, 8: 30, 9: 35, 10: 40},
    5: {1: 30, 2: 25, 3: 20, 4: 15, 5: 10, 6: 15, 7: 20, 8: 25, 9: 30, 10: 35},
    6: {1: 35, 2: 30, 3: 25, 4: 20, 5: 15, 6: 10, 7: 15, 8: 20, 9: 25, 10: 30},
    7: {1: 40, 2: 35, 3: 30, 4: 25, 5: 20, 6: 15, 7: 10, 8: 15, 9: 20, 10: 25},
    8: {1: 45, 2: 40, 3: 35, 4: 30, 5: 25, 6: 20, 7: 15, 8: 10, 9: 15, 10: 20},
    9: {1: 50, 2: 45, 3: 40, 4: 35, 5: 30, 6: 25, 7: 20, 8: 15, 9: 10, 10: 15},
    10: {1: 55, 2: 50, 3: 45, 4: 40, 5: 35, 6: 30, 7: 25, 8: 20, 9: 15, 10: 10},
}

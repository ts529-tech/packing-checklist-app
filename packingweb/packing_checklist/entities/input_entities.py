from enum import Enum
from typing import List, Optional, Set
from dataclasses import dataclass
from uuid import uuid4
import json


class TravelType(Enum):
    DOMESTIC = "Domestic"
    INTERNATIONAL = "International"


class Purpose(Enum):
    LEISURE_TRIP = "Leisure Trip"
    BUSINESS_TRIP = "Business Trip"
    FAMILY_VISIT = "Family Visit"
    ADVENTURE_TRIP = "Adventure Trip"


class LuggageType(Enum):
    PERSONAL = "Personal Item"
    CARRY_ON = "Carry-On" 
    CHECKED = "Checked Baggage"


class Activity(Enum):
    HIKING = "Hiking"
    CAMPING = "Camping"
    SNOW_SPORTS = "Snow Sports"
    WATER_SPORTS = "Water Sports"
    BUSINESS_EVENTS = "Business Events"
    FITNESS_ACTIVITIES = "Fitness Activities"
    PHOTOGRAPHY = "Photography"
    WEDDINGS_CEREMONIES = "Weddings or Ceremonies"
    WILDLIFE_NATURE = "Wildlife & Nature"


class SpecialNeed(Enum):
    MEDICAL_NEEDS = "Medical Needs"
    ACCESSIBILITY_NEEDS = "Accessibility Needs"
    PREGNANCY_NEEDS = "Pregnancy Needs"
    WITH_INFANT = "With Infant"
    WITH_CHILD = "With Child"
    WITH_PET = "With Pet"
    ATHLETE_EQUIPMENT = "Athlete Equipment"
    SERVICE_ANIMAL = "Service Animal"
    SENIOR_TRAVELER = "Senior Traveler"


class Accommodation(Enum):
    HOTEL_RESORT = "Hotel or Resort"
    SHORT_TERM_RENTAL = "Short-Term Rental"
    FAMILY_FRIENDS = "With Family or Friends"


@dataclass
class TravelRequest:
    """Travel request matching PackingChecklistAI Context requirements"""
    travel_type: TravelType
    destination: str
    duration_days: int
    purpose: Purpose
    luggage_type: LuggageType
    activities: Set[Activity]
    temperature_f: Optional[float] = None
    special_needs: str = "None"
    max_weight_kg: Optional[float] = None
    user_id: Optional[str] = None
    
    def __dict__(self):
        return {
            'travel_type': self.travel_type.value,
            'destination': self.destination,
            'duration_days': self.duration_days,
            'purpose': self.purpose.value,
            'luggage_type': self.luggage_type.value,
            'activities': [activity.value for activity in self.activities],
            'temperature_f': self.temperature_f,
            'special_needs': self.special_needs,
            'max_weight_kg': self.max_weight_kg,
            'user_id': self.user_id
        }
    
    def __str__(self):
        return json.dumps(self.__dict__(), indent=4)
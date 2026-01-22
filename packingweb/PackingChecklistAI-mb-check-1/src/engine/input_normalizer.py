"""
Input Normalization Layer

Transforms user-friendly input schema to internal representations
for rule evaluation. Handles multi-select special needs and activity
category expansion.
"""

from typing import Dict, Any, List, Set, Optional, Tuple
from core.data_model import Fact


class InputNormalizer:
    """Normalizes user input to internal schema"""

    # Mapping tables for user-friendly values to internal values
    PURPOSE_MAPPING = {
        "Leisure Trip": "Leisure",
        "Business Trip": "Business",
        "Family Visit": "Family",
        "Adventure Trip": "Leisure",
    }

    LUGGAGE_MAPPING = {
        "Personal Item": "Personal",
        "Carry-On": "Carry-on",
        "Checked Baggage": "Checked",
    }

    SPECIAL_NEEDS_MAPPING = {
        "Medical Needs": "Medical",
        "Accessibility Needs": "Mobility",
        "Pregnancy Needs": "Pregnant",
        "With Infant": "Infant",
        "With Child": "Children",
        "With Pet": "Pet",
        "Athlete Equipment": "Athletic",
        "Service Animal": "ServiceAnimal",
        "Senior Citizen": "Elderly",
    }

    # Priority for selecting primary special need (lower number = higher priority)
    SPECIAL_NEEDS_PRIORITY = {
        "Medical Needs": 1,
        "Pregnancy Needs": 2,
        "With Infant": 3,
        "Service Animal": 4,
        "Accessibility Needs": 5,
        "Senior Citizen": 6,
        "With Child": 7,
        "With Pet": 8,
        "Athlete Equipment": 9,
    }

    # Activity category expansion to specific activities
    ACTIVITY_EXPANSION = {
        "Hiking": ["hiking", "trekking"],
        "Camping": ["camping"],
        "Snow Sports": ["skiing", "snowboarding"],
        "Water Sports": ["swimming", "snorkeling", "diving", "kayaking", "surfing"],
        "Business Events": ["meetings", "conference", "business"],
        "Fitness Activities": ["gym", "fitness", "running", "yoga"],
        "Photography": ["photography"],
        "Weddings or Ceremonies": ["wedding", "gala"],
        "Wildlife & Nature": ["safari", "wildlife", "birdwatching"],
    }

    def normalize(self, user_input: Dict[str, Any]) -> Tuple[Dict[str, Any], Set[Fact]]:
        """
        Normalize user input to internal schema.

        Args:
            user_input: User-friendly input with new field names

        Returns:
            Tuple of (normalized_context, initial_facts)
        """
        normalized = {}
        initial_facts = set()

        # 1. Direct pass-through fields
        normalized["destination"] = user_input.get("destination")
        normalized["duration_days"] = user_input.get("duration_days")

        # 2. NEW FIELDS (store for enrichment)
        normalized["origin"] = user_input.get("origin")
        normalized["travel_date"] = user_input.get("travel_date")
        normalized["gender"] = user_input.get("gender")
        normalized["age"] = user_input.get("age")
        normalized["accommodation"] = user_input.get("accommodation")

        # 3. PURPOSE normalization
        user_purpose = user_input.get("purpose", "Leisure Trip")
        normalized["purpose"] = self.PURPOSE_MAPPING.get(user_purpose, "Leisure")

        # 4. LUGGAGE normalization
        user_luggage = user_input.get("luggage", "Carry-On")
        normalized["luggage"] = self.LUGGAGE_MAPPING.get(user_luggage, "Carry-on")

        # 5. SPECIAL NEEDS multi-select handling
        user_special_needs = user_input.get("special_needs", [])
        if not isinstance(user_special_needs, list):
            user_special_needs = [user_special_needs] if user_special_needs else []

        # Normalize special needs
        internal_special_needs = [
            self.SPECIAL_NEEDS_MAPPING.get(sn, sn)
            for sn in user_special_needs
        ]

        # Select primary special need (highest priority)
        if internal_special_needs:
            primary = min(
                user_special_needs,
                key=lambda x: self.SPECIAL_NEEDS_PRIORITY.get(x, 99)
            )
            normalized["specialNeeds"] = self.SPECIAL_NEEDS_MAPPING.get(primary, "None")
        else:
            normalized["specialNeeds"] = "None"

        # Store all special needs
        normalized["all_special_needs"] = internal_special_needs

        # Emit facts for each special need
        for sn in internal_special_needs:
            initial_facts.add(Fact(pred="has_special_need", args=(sn,)))

        # 6. ACTIVITIES multi-select expansion
        user_activities = user_input.get("activities", [])
        if not isinstance(user_activities, list):
            user_activities = [user_activities] if user_activities else []

        # Expand activity categories
        expanded_activities = []
        for activity_cat in user_activities:
            specific = self.ACTIVITY_EXPANSION.get(activity_cat, [activity_cat.lower()])
            expanded_activities.extend(specific)

        normalized["activities"] = list(set(expanded_activities))  # Deduplicate

        return normalized, initial_facts

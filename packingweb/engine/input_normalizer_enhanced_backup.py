"""
Input normalization layer for enhanced user experience.

Handles mapping of user-friendly inputs to internal representations and 
supports multi-select special needs with intelligent expansion.
"""

from typing import Dict, Any, List, Set, Tuple
from dataclasses import dataclass
from core.data_model import Fact, F


@dataclass
class InputNormalizer:
    """
    Normalizes user-friendly inputs into standardized internal format.
    
    Features:
    - Maps display names to internal values
    - Expands activity categories automatically
    - Handles multi-select special needs with priority system
    - Generates normalization facts for inference engine
    """
    
    # Map user-friendly purpose names to internal values
    PURPOSE_MAPPING = {
        "Leisure Trip": "Leisure",
        "Business Trip": "Business", 
        "Family Visit": "Family",
        "Adventure Trip": "Leisure",
        "Romantic Getaway": "Leisure",
        "Educational Trip": "Education",
        "Medical Trip": "Medical",
        "Religious Pilgrimage": "Religious"
    }
    
    # Map user-friendly luggage names to internal values  
    LUGGAGE_MAPPING = {
        "Personal Item Only": "Personal",
        "Carry-On Bag": "Carry-on",
        "Checked Luggage": "Checked",
        "Multiple Bags": "Checked"
    }
    
    # Special needs with priority (lower number = higher priority)
    SPECIAL_NEEDS_PRIORITY = {
        "Medical Needs": 1,
        "Pregnancy Needs": 2,
        "With Infant": 3,
        "Elderly Traveler": 4,
        "Disability Needs": 5,
        "Pet Travel": 6,
        "Dietary Restrictions": 7,
        "First Time International": 8,
        "Budget Travel": 9,
        "None": 99
    }
    
    # Activity category expansion
    ACTIVITY_EXPANSION = {
        "Water Sports": ["swimming", "snorkeling", "diving", "kayaking", "surfing"],
        "Winter Sports": ["skiing", "snowboarding", "ice_skating", "snowshoeing"],
        "Adventure Sports": ["hiking", "climbing", "rappelling", "zip_lining"],
        "City Tourism": ["museums", "restaurants", "shopping", "walking_tours"],
        "Beach Activities": ["beach", "swimming", "sunbathing", "beach_volleyball"],
        "Cultural Activities": ["museums", "galleries", "theaters", "concerts"],
        "Outdoor Activities": ["hiking", "camping", "wildlife_viewing", "photography"],
        "Business Activities": ["meetings", "conferences", "networking", "presentations"],
        "Family Activities": ["theme_parks", "family_dining", "kid_activities"],
        "Nightlife": ["bars", "clubs", "live_music", "nighttime_tours"]
    }
    
    def normalize(self, raw_context: Dict[str, Any]) -> Tuple[Dict[str, Any], Set[Fact]]:
        """
        Normalize user input and generate facts for inference engine.
        
        Args:
            raw_context: User-provided context dictionary
            
        Returns:
            Tuple of (normalized_context, normalization_facts)
        """
        context = dict(raw_context)  # Copy to avoid modifying original
        facts = set()
        
        # Normalize purpose
        if "purpose" in context:
            original_purpose = context["purpose"]
            context["purpose"] = self.PURPOSE_MAPPING.get(original_purpose, original_purpose)
            
            if original_purpose in self.PURPOSE_MAPPING:
                facts.add(F("user_purpose_display", original_purpose))
        
        # Normalize luggage  
        if "luggage" in context:
            original_luggage = context["luggage"]
            context["luggage"] = self.LUGGAGE_MAPPING.get(original_luggage, original_luggage)
            
            if original_luggage in self.LUGGAGE_MAPPING:
                facts.add(F("user_luggage_display", original_luggage))
        
        # Handle multi-select special needs
        if "all_special_needs" in context and context["all_special_needs"]:
            # Sort by priority and take highest priority need
            needs = context["all_special_needs"]
            if isinstance(needs, str):
                needs = [needs]  # Convert single value to list
                
            sorted_needs = sorted(
                needs, 
                key=lambda x: self.SPECIAL_NEEDS_PRIORITY.get(x, 50)
            )
            
            # Set primary special need (highest priority)
            context["specialNeeds"] = sorted_needs[0] if sorted_needs else "None"
            
            # Generate facts for all selected special needs
            for need in needs:
                if need != "None":
                    facts.add(F("has_special_need", need))
                    
            facts.add(F("special_needs_count", len([n for n in needs if n != "None"])))
        
        # Expand activities
        if "activities" in context:
            activities = context["activities"]
            if isinstance(activities, str):
                activities = [activities]
                
            expanded_activities = []
            
            for activity in activities:
                if activity in self.ACTIVITY_EXPANSION:
                    # Add expanded activities
                    expanded_activities.extend(self.ACTIVITY_EXPANSION[activity])
                    facts.add(F("activity_category_selected", activity))
                else:
                    # Keep original activity
                    expanded_activities.append(activity)
            
            # Remove duplicates while preserving order
            context["activities"] = list(dict.fromkeys(expanded_activities))
            facts.add(F("total_activity_count", len(context["activities"])))
        
        # Generate demographics facts
        if "gender" in context and context["gender"]:
            facts.add(F("traveler_gender", context["gender"]))
            
        if "age" in context and context["age"]:
            age = context["age"]
            facts.add(F("traveler_age", age))
            
            # Age categories for rule targeting
            if age < 18:
                facts.add(F("age_category", "minor"))
            elif age < 25:
                facts.add(F("age_category", "young_adult"))
            elif age < 65:
                facts.add(F("age_category", "adult"))
            else:
                facts.add(F("age_category", "senior"))
        
        # Enhanced location context
        if "origin" in context and context["origin"]:
            facts.add(F("origin_location", context["origin"]))
            
        if "destination" in context and context["destination"]:
            facts.add(F("destination_location", context["destination"]))
        
        # Travel date context
        if "travel_date" in context and context["travel_date"]:
            facts.add(F("travel_date_provided", True))
            facts.add(F("travel_date", context["travel_date"]))
            
            # Extract month for seasonal rules
            try:
                from datetime import datetime
                date = datetime.fromisoformat(context["travel_date"])
                facts.add(F("travel_month", date.month))
                facts.add(F("travel_year", date.year))
            except (ValueError, TypeError):
                pass
        
        # Accommodation type
        if "accommodation" in context and context["accommodation"]:
            facts.add(F("accommodation_type", context["accommodation"]))
            
            # Accommodation categories for rules
            hotel_types = ["Hotel", "Resort", "Luxury Hotel"]
            budget_types = ["Hostel", "Budget Hotel", "Guesthouse"]
            alternative_types = ["Airbnb", "Vacation Rental", "Camping"]
            
            accommodation = context["accommodation"]
            if accommodation in hotel_types:
                facts.add(F("accommodation_category", "hotel"))
            elif accommodation in budget_types:
                facts.add(F("accommodation_category", "budget"))
            elif accommodation in alternative_types:
                facts.add(F("accommodation_category", "alternative"))
        
        # Duration-based facts
        if "duration_days" in context and context["duration_days"]:
            duration = context["duration_days"]
            facts.add(F("trip_duration_days", duration))
            
            # Duration categories
            if duration == 1:
                facts.add(F("duration_category", "day_trip"))
            elif duration <= 3:
                facts.add(F("duration_category", "short_trip"))
            elif duration <= 7:
                facts.add(F("duration_category", "week_long"))
            elif duration <= 14:
                facts.add(F("duration_category", "extended"))
            else:
                facts.add(F("duration_category", "long_term"))
        
        return context, facts
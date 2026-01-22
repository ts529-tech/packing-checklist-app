"""
Context enrichment layer.

Expands minimal user input into rich feature vectors for rule evaluation.
"""

from typing import Dict, Any, Optional
import json
from pathlib import Path


class ContextEnricher:
    """Enriches travel context with derived features and external data"""

    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize enricher with optional external data sources.

        Args:
            data_dir: Path to data directory. If None, uses default location.
        """
        # Load luggage specifications
        self.luggage_specs = {
            "Personal": {"max_weight_kg": 5, "max_volume_liters": 20, "tsa_restricted": True},
            "Carry-on": {"max_weight_kg": 10, "max_volume_liters": 40, "tsa_restricted": True},
            "Checked": {"max_weight_kg": 23, "max_volume_liters": 80, "tsa_restricted": False},
        }

        # Load destination data
        if data_dir is None:
            # Default: assume we're in src/engine/ and data is at ../../data/
            data_dir = Path(__file__).parent.parent.parent / 'data'
        else:
            data_dir = Path(data_dir)

        destinations_file = data_dir / 'contexts' / 'destinations.json'
        self.destination_data = {}

        if destinations_file.exists():
            try:
                with open(destinations_file, 'r') as f:
                    data = json.load(f)
                    self.destination_data = data.get('destinations', {})
            except Exception as e:
                print(f"Warning: Could not load destinations.json: {e}")
                self.destination_data = {}

    def enrich(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich context with derived features.

        Args:
            context: Minimal user input

        Returns:
            Enriched context dictionary
        """
        enriched = dict(context)

        # Temperature categorization
        if "temperature_f" in context and context["temperature_f"] is not None:
            enriched["temp_category"] = self._categorize_temperature(context["temperature_f"])

        # Duration categorization
        if "duration_days" in context and context["duration_days"] is not None:
            enriched["duration_category"] = self._categorize_duration(context["duration_days"])

        # Activity analysis
        if "activities" in context:
            activities = set(context.get("activities", []))
            enriched["outdoor_intensive"] = self._is_outdoor_intensive(activities)
            enriched["formal_events"] = self._has_formal_events(activities, context.get("purpose"))

        # Luggage capacity
        if "luggage" in context:
            luggage_type = context["luggage"]
            if luggage_type in self.luggage_specs:
                specs = self.luggage_specs[luggage_type]
                enriched["max_weight_kg"] = specs["max_weight_kg"]
                enriched["max_volume_liters"] = specs["max_volume_liters"]
                enriched["tsa_restricted"] = specs["tsa_restricted"]

        # Destination enrichment (placeholder - would use real API/DB)
        if "destination" in context:
            dest_info = self._get_destination_info(context["destination"])
            enriched.update(dest_info)

        # Weather condition string
        if "precip_prob" in context and context["precip_prob"] is not None:
            enriched["weather_condition"] = self._infer_weather_condition(
                context.get("temperature_f"),
                context["precip_prob"]
            )

        # Outdoor ratio (what fraction of activities are outdoor)
        if "activities" in context:
            enriched["outdoor_ratio"] = self._calculate_outdoor_ratio(context["activities"])

        return enriched

    def _categorize_temperature(self, temp_f: float) -> str:
        """Categorize temperature into bins"""
        if temp_f < 32:
            return "freezing"
        elif temp_f < 50:
            return "cold"
        elif temp_f < 70:
            return "mild"
        elif temp_f < 85:
            return "warm"
        else:
            return "hot"

    def _categorize_duration(self, days: int) -> str:
        """Categorize trip duration"""
        if days <= 1:
            return "overnight"
        elif days <= 3:
            return "weekend"
        elif days <= 7:
            return "week"
        else:
            return "long"

    def _is_outdoor_intensive(self, activities: set) -> bool:
        """Check if activities are outdoor-intensive"""
        outdoor_activities = {
            "hiking", "camping", "skiing", "surfing", "beach",
            "sightseeing", "photography", "safari", "kayaking"
        }
        return bool(activities & outdoor_activities)

    def _has_formal_events(self, activities: set, purpose: Optional[str] = None) -> bool:
        """Check if trip includes formal events"""
        formal_activities = {"business", "wedding", "conference", "gala"}
        formal_purposes = {"Business", "Work", "Conference"}

        return bool(activities & formal_activities) or (purpose in formal_purposes)

    def _get_destination_info(self, destination: str) -> Dict[str, Any]:
        """
        Get destination metadata from loaded destinations.json.

        Returns enriched data including:
        - Country code
        - Voltage/plug type
        - Tap water safety
        - Visa requirements
        - Language
        - Currency
        - Climate zone
        - Typical weather patterns
        """
        # Try exact match first
        if destination in self.destination_data:
            dest_data = self.destination_data[destination]
            return {
                "country": dest_data.get("country", destination),
                "country_code": dest_data.get("country_code"),
                "voltage": dest_data.get("voltage"),
                "plug_types": dest_data.get("plug_types"),
                "tap_water_safe": dest_data.get("tap_water_safe"),
                "visa_required_us": dest_data.get("visa_required_us"),
                "primary_language": dest_data.get("primary_language"),
                "currency": dest_data.get("currency"),
                "climate_zone": dest_data.get("climate_zone"),
                "special_considerations": dest_data.get("special_considerations", [])
            }

        # Fallback: return minimal info
        return {
            "country": destination,
            "voltage": None,
            "tap_water_safe": None,
            "visa_required_us": None
        }

    def _infer_weather_condition(self, temp_f: Optional[float], precip_prob: float) -> str:
        """Infer weather condition from temperature and precipitation"""
        if precip_prob >= 0.6:
            if temp_f is not None and temp_f < 32:
                return "snow"
            else:
                return "rain"
        elif precip_prob >= 0.3:
            return "showers"
        else:
            return "clear"

    def _calculate_outdoor_ratio(self, activities: list) -> float:
        """Calculate what fraction of activities are outdoor"""
        if not activities:
            return 0.0

        outdoor_activities = {
            "hiking", "camping", "skiing", "surfing", "beach",
            "sightseeing", "photography", "safari", "kayaking",
            "cycling", "running"
        }

        outdoor_count = sum(1 for a in activities if a.lower() in outdoor_activities)
        return outdoor_count / len(activities)

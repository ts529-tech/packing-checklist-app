from rest_framework import serializers

from ..entities.input_entities import (
    PlanningAlgo,
    Experience,
    TravelSchedule,
    Budget,
)
from ..utils.enum_utils import get_enum_value_pairs


class TimeWindowSerializer(serializers.Serializer):
    """Serializer for a single availability time window"""
    start = serializers.TimeField(help_text="Start time (HH:MM)")
    end = serializers.TimeField(help_text="End time (HH:MM)")


class SingleAlgoSerializer(serializers.Serializer):
    days = serializers.IntegerField(
        min_value=1,
        max_value=7,
        help_text="Number of trip days (1-7)"
    )
    destination_id = serializers.CharField(help_text="Destination place ID")
    experiences = serializers.MultipleChoiceField(
        choices=get_enum_value_pairs(Experience), help_text="List of experiences to use"
    )
    schedule = serializers.ChoiceField(
        choices=get_enum_value_pairs(TravelSchedule), help_text="Travel schedule to use"
    )
    budget = serializers.ChoiceField(
        choices=get_enum_value_pairs(Budget),
        help_text="Budget level ($, $$, $$$)",
        default="BUDGET_MID"
    )
    availability = serializers.ListField(
        child=TimeWindowSerializer(),
        required=False,
        allow_empty=False,
        help_text="List of time windows when user is available. Example: [{'start': '09:00', 'end': '12:00'}, {'start': '14:00', 'end': '20:00'}]. Default: 9am-8pm all day."
    )
    algorithm = serializers.ChoiceField(
        choices=get_enum_value_pairs(PlanningAlgo), help_text="The algorithm to run"
    )

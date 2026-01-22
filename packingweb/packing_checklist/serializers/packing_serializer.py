from rest_framework import serializers
from typing import Set

from ..entities.input_entities import (
    TravelType,
    Purpose,
    LuggageType,
    Activity,
    Accommodation,
    TravelRequest
)


def get_enum_value_pairs(enum_class):
    """Helper function to get enum choices for serializer"""
    return [(e.value, e.value) for e in enum_class]


class PackingInputSerializer(serializers.Serializer):
    """Serializer for packing checklist generation request"""
    
    # New fields for the compact form
    source = serializers.CharField(
        max_length=100,
        required=False,
        help_text="Source city/country (optional - for determining travel type)"
    )
    travel_type = serializers.ChoiceField(
        choices=get_enum_value_pairs(TravelType),
        help_text="Type of travel (Domestic or International) - auto-calculated from source/destination"
    )
    destination = serializers.CharField(
        max_length=100,
        help_text="Destination city/country"
    )
    duration_days = serializers.IntegerField(
        min_value=1,
        max_value=365,
        help_text="Trip duration in days (auto-calculated from dates)"
    )
    purpose = serializers.ChoiceField(
        choices=get_enum_value_pairs(Purpose),
        help_text="Purpose of travel (Leisure, Business, Family)"
    )
    luggage_types = serializers.MultipleChoiceField(
        choices=get_enum_value_pairs(LuggageType),
        help_text="Luggage types (Personal Item, Carry-On, Checked Baggage)"
    )
    activities = serializers.MultipleChoiceField(
        choices=get_enum_value_pairs(Activity),
        help_text="Activities planned during the trip"
    )
    temperature_f = serializers.FloatField(
        required=False,
        allow_null=True,
        min_value=-50,
        max_value=150,
        help_text="Expected temperature in Fahrenheit"
    )
    special_needs = serializers.CharField(
        max_length=200,
        default="None",
        required=False,
        help_text="Special needs (Medical, Children, etc.)"
    )
    accommodation = serializers.ChoiceField(
        choices=[('', 'Select accommodation')] + get_enum_value_pairs(Accommodation),
        required=False,
        allow_blank=True,
        help_text="Accommodation type (Hotel/Resort, Short-term Rental, Family/Friends)"
    )
    gender = serializers.CharField(
        max_length=50,
        required=False,
        allow_blank=True,
        help_text="Gender for personalized recommendations"
    )
    age = serializers.IntegerField(
        min_value=1,
        max_value=120,
        required=False,
        allow_null=True,
        help_text="Age for age-appropriate recommendations"
    )
    user_id = serializers.CharField(
        max_length=50,
        required=False,
        allow_null=True,
        help_text="User identifier for tracking"
    )
    
    def to_travel_request(self) -> TravelRequest:
        """Convert validated data to TravelRequest object with enhanced field support"""
        validated_data = self.validated_data
        
        # Convert activity strings to Activity enums
        activities = {Activity(activity) for activity in validated_data['activities']}
        
        # Convert multiple luggage types to primary luggage type
        # Priority: Checked Baggage > Carry-On > Personal Item
        luggage_types = validated_data['luggage_types']
        if "Checked Baggage" in luggage_types:
            primary_luggage = LuggageType.CHECKED
        elif "Carry-On" in luggage_types:
            primary_luggage = LuggageType.CARRY_ON
        else:
            primary_luggage = LuggageType.PERSONAL
        
        # Create TravelRequest with primary fields
        travel_request = TravelRequest(
            travel_type=TravelType(validated_data['travel_type']),
            destination=validated_data['destination'],
            duration_days=validated_data['duration_days'],
            purpose=Purpose(validated_data['purpose']),
            luggage_type=primary_luggage,
            activities=activities,
            temperature_f=validated_data.get('temperature_f'),
            special_needs=validated_data.get('special_needs', 'None'),
            max_weight_kg=None,  # Removed max weight capacity
            user_id=validated_data.get('user_id')
        )
        
        # Add new fields as custom attributes for adapter access
        travel_request._accommodation_data = validated_data.get('accommodation', '')
        travel_request._gender_data = validated_data.get('gender', '')
        travel_request._age_data = validated_data.get('age')
        travel_request._special_needs_data = validated_data.get('special_needs', 'None')
        travel_request._source_data = validated_data.get('source', '')
        
        return travel_request


class PackingRatingSerializer(serializers.Serializer):
    """Serializer for user rating of generated checklist"""
    
    checklist_id = serializers.CharField(
        max_length=100,
        help_text="ID of the checklist being rated"
    )
    overall_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="Overall rating of the checklist (1-10)"
    )
    completeness_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="How complete was the checklist? (1-10)"
    )
    relevance_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="How relevant were the suggestions? (1-10)"
    )
    practicality_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="How practical were the suggestions? (1-10)"
    )
    user_comments = serializers.CharField(
        max_length=1000,
        required=False,
        allow_blank=True,
        help_text="Additional feedback comments"
    )
    items_added_count = serializers.IntegerField(
        min_value=0,
        default=0,
        help_text="Number of items user added"
    )
    items_removed_count = serializers.IntegerField(
        min_value=0,
        default=0,
        help_text="Number of items user removed"
    )
    items_modified_count = serializers.IntegerField(
        min_value=0,
        default=0,
        help_text="Number of items user modified"
    )
    user_id = serializers.CharField(
        max_length=50,
        required=False,
        allow_null=True,
        help_text="User identifier"
    )


class ChecklistEditSerializer(serializers.Serializer):
    """Serializer for editing checklist items"""
    
    action = serializers.ChoiceField(
        choices=[
            ('add_item', 'Add Item'),
            ('remove_item', 'Remove Item'),
            ('adjust_quantity', 'Adjust Quantity'),
            ('toggle_packed', 'Toggle Packed Status'),
            ('add_notes', 'Add Notes')
        ],
        help_text="Action to perform on the checklist"
    )
    item_id = serializers.CharField(
        max_length=100,
        required=False,
        help_text="ID of item to modify (for remove/adjust/toggle actions)"
    )
    item_name = serializers.CharField(
        max_length=200,
        required=False,
        help_text="Name of new item (for add action)"
    )
    category = serializers.CharField(
        max_length=10,
        required=False,
        help_text="Category of new item (for add action)"
    )
    quantity = serializers.IntegerField(
        min_value=1,
        max_value=99,
        required=False,
        help_text="New quantity (for add/adjust actions)"
    )
    notes = serializers.CharField(
        max_length=500,
        required=False,
        allow_blank=True,
        help_text="Notes for the item"
    )
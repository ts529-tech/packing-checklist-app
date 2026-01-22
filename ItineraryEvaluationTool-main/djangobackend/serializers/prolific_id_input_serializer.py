from rest_framework import serializers


class ProlificIdInputSerializer(serializers.Serializer):
    prolific_id = serializers.CharField(
        max_length=100,
        min_length=1,
        help_text="Your Prolific ID",
        error_messages={
            "blank": "Prolific ID cannot be blank.",
            "required": "Prolific ID is required.",
            "max_length": "Prolific ID cannot exceed 100 characters.",
            "min_length": "Prolific ID must be at least 1 character long.",
        },
    )

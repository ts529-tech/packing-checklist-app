from .single_algo_serializer import SingleAlgoSerializer
from rest_framework import serializers


class SingleAlgoRatingSerializer(SingleAlgoSerializer):
    user_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="Rate how much you like the itinerary on a scale of 1-10 (1=Hate it, 10=The best)",
    )

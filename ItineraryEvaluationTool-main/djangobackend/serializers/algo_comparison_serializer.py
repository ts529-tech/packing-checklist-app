from .single_algo_serializer import SingleAlgoSerializer
from rest_framework import serializers


class AlgoComparisonSerializer(SingleAlgoSerializer):
    greedy_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="Rate the GREEDY algorithm itinerary on a scale of 1-10 (1=Hate it, 10=The best)",
    )
    dp_rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        help_text="Rate the DP algorithm itinerary on a scale of 1-10 (1=Hate it, 10=The best)",
    )
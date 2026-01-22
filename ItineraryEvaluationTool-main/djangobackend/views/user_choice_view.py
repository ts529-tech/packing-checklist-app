from django.shortcuts import render
from django.views.generic import View
from django.http import HttpResponseRedirect
from datetime import datetime
from urllib.parse import urlencode

from ..serializers.single_algo_serializer import SingleAlgoSerializer
from ..utils.random_input_generator import random_input_args
from ..dao.poi_loader import ALL_CITY_IDS
from ..entities.input_entities import AllInputArgs


class UserChoiceInputView(View):
    def get(self, request):
        # Generate random input arguments
        random_args: AllInputArgs = random_input_args()

        # Convert Unix timestamps to datetime objects
        start_datetime = datetime.fromtimestamp(random_args.start_timestamp_sec)
        end_datetime = datetime.fromtimestamp(random_args.end_timestamp_sec)

        # Format availability windows for display if present
        default_availability = []
        if random_args.availability:
            default_availability = [
                {"start": start.strftime("%H:%M"), "end": end.strftime("%H:%M")}
                for start, end in random_args.availability
            ]

        context = {
            "default_start_timestamp": start_datetime,
            "default_end_timestamp": end_datetime,
            "default_destination_id": random_args.destination_id,
            "default_experiences": [exp.value for exp in random_args.experiences],
            "default_schedule": random_args.schedule.value,
            "default_algorithm": random_args.algorithm.value,
            "default_budget": random_args.budget.value,
            "default_availability": default_availability,
            "all_cities": ALL_CITY_IDS,
        }
        return render(request, "user_choice_input.html", context)

    def post(self, request):
        # Basic validation
        experiences = request.POST.getlist("experiences")
        destination_id = request.POST.get("destination_id")

        if not experiences or not destination_id:
            return render(
                request,
                "user_choice_input.html",
                {
                    "errors": {"validation": "Please select at least one experience and a destination."},
                    "form_data": request.POST,
                    "all_cities": ALL_CITY_IDS,
                },
            )

        # Check rating mode to determine which view to redirect to
        rating_mode = request.POST.get("rating_mode", "single")
        
        # Build URL parameters for the appropriate rating view
        params = urlencode(request.POST, doseq=True)
        
        if rating_mode == "comparison":
            return HttpResponseRedirect(f"/algo_comparison/?{params}")
        else:
            return HttpResponseRedirect(f"/single_algo_rating/?{params}")

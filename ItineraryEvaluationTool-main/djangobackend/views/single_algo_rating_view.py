from django.shortcuts import redirect, render
from django.views.generic import View
from django.utils import timezone
from datetime import datetime, timedelta
import json
from ..serializers.single_algo_serializer import SingleAlgoSerializer
from ..entities.input_entities import Itinerary, PlanningAlgo
from ..serializers.single_algo_rating_serializer import SingleAlgoRatingSerializer
from ..utils.enum_utils import get_enums_from_str_list
from ..entities.input_entities import Experience, TravelSchedule, Budget
from ..dao.bigquery_client import insert_itinerary_rating, get_num_of_itinerary_rating
from ..settings.app_config import TOTAL_NUM_OF_ITINERARIES_FOR_USER
from ..adapters.trip_planning_adapter import (
    plan_multiday_trip_greedy,
    plan_multiday_trip_dp,
)
from ..dao.poi_loader import ALL_POIS_BY_DESTINATION
from ..trip_planning.constants import T_zone


class SingleAlgoRatingView(View):
    def get(self, request):
        user_choice_data = request.GET

        if not user_choice_data:
            # If no user choice data, redirect back to user choice form
            return redirect("user_choice")

        # Convert timestamps to datetime objects for display
        start_datetime = datetime.fromisoformat(user_choice_data["start_timestamp"])
        end_datetime = datetime.fromisoformat(user_choice_data["end_timestamp"])

        # Handle multiple values for experiences
        experiences = user_choice_data.getlist("experiences")

        # Convert datetime objects to epoch seconds (integers)
        # TODO: Consider timezone conversion
        start_timestamp_sec = int(start_datetime.timestamp())
        end_timestamp_sec = int(end_datetime.timestamp())

        # Convert string lists to enum objects
        experiences_enums = get_enums_from_str_list(experiences, Experience)

        # Convert schedule string to enum
        schedule_enum = TravelSchedule(user_choice_data["schedule"])

        # Convert budget string to enum (with default)
        budget_enum = Budget(user_choice_data.get("budget", "BUDGET_MID"))

        # Parse availability windows (optional)
        availability = None
        availability_list = user_choice_data.getlist("availability")
        if availability_list:
            from datetime import time as dt_time
            availability = []
            # Parse "HH:MM-HH:MM" format or separate start/end fields
            for window in availability_list:
                if "-" in window:
                    # Format: "09:00-12:00"
                    start_str, end_str = window.split("-")
                    start_time = dt_time.fromisoformat(start_str.strip())
                    end_time = dt_time.fromisoformat(end_str.strip())
                    availability.append((start_time, end_time))
            if not availability:
                availability = None

        # Calculate number of days from timestamps
        time_diff = end_datetime - start_datetime
        days = max(1, int(time_diff.total_seconds() / (24 * 3600)))

        # Get POIs for destination
        destination_id = user_choice_data["destination_id"]
        all_pois = ALL_POIS_BY_DESTINATION.get(destination_id, [])

        # Use TripPlanningAlgorithms adapter based on algorithm selection
        algorithm_name = user_choice_data["algorithm"]

        if not all_pois:
            # No POIs available
            itinerary_obj = Itinerary(
                places=[],
                planning_algo=PlanningAlgo(algorithm_name),
                algo_version="0.5-adapted",
            )
        elif algorithm_name == "GREEDY":
            itinerary_obj = plan_multiday_trip_greedy(
                days=days,
                pois=all_pois,
                destination_id=destination_id,
                experiences=experiences_enums,
                schedule=schedule_enum,
                T_zone=T_zone,
                budget=budget_enum.value,
                availability=availability,
                start_datetime=start_datetime,
            )
        elif algorithm_name == "DP":
            itinerary_obj = plan_multiday_trip_dp(
                days=days,
                pois=all_pois,
                destination_id=destination_id,
                experiences=experiences_enums,
                schedule=schedule_enum,
                T_zone=T_zone,
                budget=budget_enum.value,
                availability=availability,
                start_datetime=start_datetime,
            )
        else:
            # Unknown algorithm
            itinerary_obj = Itinerary(
                places=[],
                planning_algo=PlanningAlgo(algorithm_name),
                algo_version="0.5-adapted",
            )

        # Format itinerary data for display
        itinerary_data = itinerary_obj.__dict__()
        for place in itinerary_data["places"]:
            # Convert epoch seconds to readable datetime strings
            from_dt = datetime.fromtimestamp(place["from_timestamp_sec"])
            to_dt = datetime.fromtimestamp(place["to_timestamp_sec"])
            place["from_formatted"] = from_dt.strftime("%b %d, %Y at %I:%M %p")
            place["to_formatted"] = to_dt.strftime("%b %d, %Y at %I:%M %p")

        # TODO: Save the itinerary to the database

        # Format availability for display
        availability_display = []
        if availability:
            availability_display = [
                f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}"
                for start, end in availability
            ]

        context = {
            "start_timestamp": start_datetime,
            "end_timestamp": end_datetime,
            "destination_id": user_choice_data["destination_id"],
            "experiences": experiences,
            "schedule": user_choice_data["schedule"],
            "algorithm": user_choice_data["algorithm"],
            "budget": user_choice_data.get("budget", "BUDGET_MID"),
            "availability": availability_display,
            "itinerary": itinerary_data,
            "itinerary_id": itinerary_obj.itinerary_id,
            "itinerary_json": itinerary_obj.__str__(),
            "days": days,  # Add days for form validation
        }

        return render(request, "single_algo_rating.html", context)

    def post(self, request):
        # Convert availability format from "HH:MM-HH:MM" to [{"start": "HH:MM", "end": "HH:MM"}]
        post_data = request.POST.copy()
        availability_list = post_data.getlist("availability")
        if availability_list:
            converted_availability = []
            for window in availability_list:
                if window and "-" in window:
                    start_str, end_str = window.split("-")
                    converted_availability.append({
                        "start": start_str.strip(),
                        "end": end_str.strip()
                    })
            if converted_availability:
                post_data.setlist("availability", converted_availability)
            else:
                post_data.pop("availability", None)
        
        serializer = SingleAlgoRatingSerializer(data=post_data)
        print(f"SingleAlgoRatingView POST data: {dict(post_data)}")
        print(f"Serializer is_valid: {serializer.is_valid()}")
        if not serializer.is_valid():
            print(f"Serializer errors: {serializer.errors}")
        if serializer.is_valid():
            prolific_id = request.POST.get("prolific_id")

            start_timestamp_str = request.POST.get("start_timestamp")
            end_timestamp_str = request.POST.get("end_timestamp")

            if start_timestamp_str and end_timestamp_str:
                try:
                    # Convert timestamps to datetime objects for display (same as get method)
                    start_datetime = datetime.fromisoformat(start_timestamp_str)
                    end_datetime = datetime.fromisoformat(end_timestamp_str)

                    # Convert datetime objects to epoch seconds (integers) - same as get method
                    start_timestamp_sec = int(start_datetime.timestamp())
                    end_timestamp_sec = int(end_datetime.timestamp())

                except ValueError as e:
                    print(f"Error converting timestamps: {e}")

            destination_id = request.POST.get("destination_id")
            budget = request.POST.get("budget", "BUDGET_MID")
            schedule = request.POST.get("schedule")
            algorithm = request.POST.get("algorithm")
            itinerary_json = request.POST.get("itinerary_json")
            user_rating = float(request.POST.get("user_rating"))

            # Handle multiple values for experiences
            experiences = request.POST.getlist("experiences")

            # Handle availability windows
            availability = request.POST.getlist("availability")

            user_choice_data = {
                "start_timestamp": start_timestamp_sec,
                "end_timestamp": end_timestamp_sec,
                "destination_id": destination_id,
                "experiences": experiences,
                "schedule": schedule,
                "algorithm": algorithm,
                "budget": budget,
            }

            if availability:
                user_choice_data["availability"] = availability

            print(f"Attempting BigQuery insertion with prolific_id={prolific_id}, algo={algorithm}, rating={user_rating}")
            try:
                insert_itinerary_rating(
                    user_prolific_id=prolific_id,
                    algo_name=algorithm,
                    itinerary_json=itinerary_json,
                    user_rating=user_rating,
                    user_choice_json=json.dumps(user_choice_data),
                )
                print("BigQuery insertion successful")
            except Exception as e:
                print(f"BigQuery insertion failed: {e}")
            num_of_ratings: int = get_num_of_itinerary_rating(
                user_prolific_id=prolific_id
            )
            if num_of_ratings >= TOTAL_NUM_OF_ITINERARIES_FOR_USER:
                return redirect("exit_code")

            return redirect("user_choice")
        print(f"ERROR: SingleAlgoRatingView Serializer errors: {serializer.errors}")
        return render(request, "single_algo_rating.html", {"serializer": serializer})

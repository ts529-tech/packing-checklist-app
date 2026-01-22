from django.shortcuts import redirect, render
from django.views.generic import View
from django.utils import timezone
from datetime import datetime, timedelta
import json
from ..serializers.algo_comparison_serializer import AlgoComparisonSerializer
from ..entities.input_entities import Itinerary, PlanningAlgo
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


class AlgoComparisonView(View):
    def get(self, request):
        user_choice_data = request.GET

        if not user_choice_data:
            # If no user choice data, redirect back to user choice form
            return redirect("user_choice")

        # Convert timestamps to datetime objects for display
        # Handle both start_date/end_date and start_timestamp/end_timestamp parameters
        start_timestamp_str = user_choice_data.get("start_timestamp")
        end_timestamp_str = user_choice_data.get("end_timestamp")
        start_date_str = user_choice_data.get("start_date")
        end_date_str = user_choice_data.get("end_date")
        
        if start_timestamp_str and end_timestamp_str:
            # Use timestamp format if available
            start_datetime = datetime.fromisoformat(start_timestamp_str)
            end_datetime = datetime.fromisoformat(end_timestamp_str)
        elif start_date_str and end_date_str:
            # Use date format and convert to datetime (assuming start of day for start, end of day for end)
            from datetime import time as dt_time
            start_datetime = datetime.combine(datetime.fromisoformat(start_date_str).date(), dt_time(9, 0))  # 9 AM start
            end_datetime = datetime.combine(datetime.fromisoformat(end_date_str).date(), dt_time(18, 0))  # 6 PM end
        else:
            # No valid timestamp data found
            return redirect("user_choice")

        # Handle multiple values for experiences
        experiences = user_choice_data.getlist("experiences")

        # Convert datetime objects to epoch seconds (integers)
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
            # Parse "HH:MM-HH:MM" format
            for window in availability_list:
                if "-" in window:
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

        # Generate itineraries for both algorithms
        greedy_itinerary = None
        dp_itinerary = None

        if not all_pois:
            # No POIs available
            greedy_itinerary = Itinerary(
                places=[],
                planning_algo=PlanningAlgo.ALGO_GREEDY,
                algo_version="0.5-adapted",
            )
            dp_itinerary = Itinerary(
                places=[],
                planning_algo=PlanningAlgo.ALGO_DP,
                algo_version="0.5-adapted",
            )
        else:
            greedy_itinerary = plan_multiday_trip_greedy(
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
            dp_itinerary = plan_multiday_trip_dp(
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

        # Format itinerary data for display
        def format_itinerary_data(itinerary_obj):
            itinerary_data = itinerary_obj.__dict__()
            for place in itinerary_data["places"]:
                # Convert epoch seconds to readable datetime strings
                from_dt = datetime.fromtimestamp(place["from_timestamp_sec"])
                to_dt = datetime.fromtimestamp(place["to_timestamp_sec"])
                place["from_formatted"] = from_dt.strftime("%b %d, %Y at %I:%M %p")
                place["to_formatted"] = to_dt.strftime("%b %d, %Y at %I:%M %p")
            return itinerary_data

        greedy_data = format_itinerary_data(greedy_itinerary)
        dp_data = format_itinerary_data(dp_itinerary)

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
            "budget": user_choice_data.get("budget", "BUDGET_MID"),
            "availability": availability_display,
            "greedy_itinerary": greedy_data,
            "dp_itinerary": dp_data,
            "greedy_itinerary_id": greedy_itinerary.itinerary_id,
            "dp_itinerary_id": dp_itinerary.itinerary_id,
            "greedy_itinerary_json": greedy_itinerary.__str__(),
            "dp_itinerary_json": dp_itinerary.__str__(),
            "days": days,
        }

        return render(request, "algo_comparison.html", context)

    def post(self, request):
        print(f"AlgoComparisonView POST called with data: {dict(request.POST)}")
        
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
        
        serializer = AlgoComparisonSerializer(data=post_data)
        print(f"Serializer is_valid: {serializer.is_valid()}")
        if not serializer.is_valid():
            print(f"Serializer errors: {serializer.errors}")
        if serializer.is_valid():
            prolific_id = request.POST.get("prolific_id")

            # Handle both start_date/end_date and start_timestamp/end_timestamp parameters
            start_timestamp_str = request.POST.get("start_timestamp")
            end_timestamp_str = request.POST.get("end_timestamp")
            start_date_str = request.POST.get("start_date")
            end_date_str = request.POST.get("end_date")

            # Initialize timestamp variables with default values
            start_timestamp_sec = None
            end_timestamp_sec = None

            if start_timestamp_str and end_timestamp_str:
                try:
                    start_datetime = datetime.fromisoformat(start_timestamp_str)
                    end_datetime = datetime.fromisoformat(end_timestamp_str)
                    start_timestamp_sec = int(start_datetime.timestamp())
                    end_timestamp_sec = int(end_datetime.timestamp())
                except ValueError as e:
                    print(f"Error converting timestamps: {e}")
                    # Keep default None values if conversion fails
            elif start_date_str and end_date_str:
                try:
                    from datetime import time as dt_time
                    start_datetime = datetime.combine(datetime.fromisoformat(start_date_str).date(), dt_time(9, 0))  # 9 AM start
                    end_datetime = datetime.combine(datetime.fromisoformat(end_date_str).date(), dt_time(18, 0))  # 6 PM end
                    start_timestamp_sec = int(start_datetime.timestamp())
                    end_timestamp_sec = int(end_datetime.timestamp())
                except ValueError as e:
                    print(f"Error converting dates: {e}")
                    # Keep default None values if conversion fails

            destination_id = request.POST.get("destination_id")
            budget = request.POST.get("budget", "BUDGET_MID")
            schedule = request.POST.get("schedule")
            
            greedy_itinerary_json = request.POST.get("greedy_itinerary_json")
            dp_itinerary_json = request.POST.get("dp_itinerary_json")
            
            greedy_rating = float(request.POST.get("greedy_rating"))
            dp_rating = float(request.POST.get("dp_rating"))

            # Handle multiple values for experiences
            experiences = request.POST.getlist("experiences")

            # Handle availability windows
            availability = request.POST.getlist("availability")

            user_choice_data = {
                "destination_id": destination_id,
                "experiences": experiences,
                "schedule": schedule,
                "budget": budget,
            }

            # Only add timestamps if they were successfully converted
            if start_timestamp_sec is not None and end_timestamp_sec is not None:
                user_choice_data["start_timestamp"] = start_timestamp_sec
                user_choice_data["end_timestamp"] = end_timestamp_sec

            if availability:
                user_choice_data["availability"] = availability

            # Insert ratings for both algorithms
            print(f"Attempting BigQuery insertion for GREEDY with prolific_id={prolific_id}, rating={greedy_rating}")
            try:
                insert_itinerary_rating(
                    user_prolific_id=prolific_id,
                    algo_name="GREEDY",
                    itinerary_json=greedy_itinerary_json,
                    user_rating=greedy_rating,
                    user_choice_json=json.dumps(user_choice_data),
                )
                print("GREEDY BigQuery insertion successful")
            except Exception as e:
                print(f"GREEDY BigQuery insertion failed: {e}")
            
            print(f"Attempting BigQuery insertion for DP with prolific_id={prolific_id}, rating={dp_rating}")
            try:
                insert_itinerary_rating(
                    user_prolific_id=prolific_id,
                    algo_name="DP",
                    itinerary_json=dp_itinerary_json,
                    user_rating=dp_rating,
                    user_choice_json=json.dumps(user_choice_data),
                )
                print("DP BigQuery insertion successful")
            except Exception as e:
                print(f"DP BigQuery insertion failed: {e}")

            num_of_ratings: int = get_num_of_itinerary_rating(
                user_prolific_id=prolific_id
            )
            if num_of_ratings >= TOTAL_NUM_OF_ITINERARIES_FOR_USER:
                return redirect("exit_code")

            return redirect("user_choice")
        
        print(f"ERROR: AlgoComparisonView Serializer errors: {serializer.errors}")
        return render(request, "algo_comparison.html", {"serializer": serializer})
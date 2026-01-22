from datetime import datetime, time
from typing import List, Dict

from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from ..entities.input_entities import (
    PlanningAlgo,
    Experience,
    TravelSchedule,
    Itinerary,
    Itineraries,
    Budget,
)
from ..adapters.trip_planning_adapter import (
    plan_multiday_trip_greedy,
    plan_multiday_trip_dp,
)
from ..serializers.all_algo_serializer import AllAlgoSerializer
from ..utils.enum_utils import get_enums_from_str_list

# Fixed start date for all trips
TRIP_START_DATE = datetime(2025, 1, 15, 9, 0)  # January 15, 2025 at 9:00 AM


class AllAlgoView(GenericAPIView):
    serializer_class = AllAlgoSerializer

    def get(self, request):
        return Response(
            {
                "message": "Select algorithms and = parameters and POST to execute",
                "form": "Use the form below to submit data",
            }
        )

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        print("=" * 80)
        print("API REQUEST DEBUG")
        print("=" * 80)
        print(f"Request data: {request.data}")
        print()
        if serializer.is_valid():
            planning_algorithms: List[PlanningAlgo] = get_enums_from_str_list(
                serializer.data["algorithms"], PlanningAlgo
            )

            # Get number of days from request
            days = serializer.data["days"]

            # Use fixed start date and calculate end based on days
            start_dt = TRIP_START_DATE

            # Calculate end time based on schedule
            from ..trip_planning.constants import SCHEDULE_BUDGET
            schedule_type = TravelSchedule(serializer.data["schedule"])
            schedule_name = schedule_type.value if hasattr(schedule_type, 'value') else str(schedule_type)

            # Map schedule to budget
            schedule_map = {
                "relaxed": "Relaxed",
                "balanced": "Balanced",
                "packed": "Packed"
            }
            budget_key = schedule_map.get(schedule_name.lower(), "Balanced")
            budget_td = SCHEDULE_BUDGET[budget_key]

            # End time = max 8pm
            end_dt = start_dt.replace(hour=20, minute=0)

            start_timestamp_sec = int(start_dt.timestamp())
            end_timestamp_sec = int(end_dt.timestamp())

            destination_id: str = serializer.data["destination_id"]

            # Debug: Show what destination_id we're looking for
            from ..dao.poi_loader import ALL_POIS_BY_DESTINATION
            print(f"Looking for destination_id: '{destination_id}'")
            print(f"Available destination_ids: {list(ALL_POIS_BY_DESTINATION.keys())}")
            if destination_id in ALL_POIS_BY_DESTINATION:
                print(f"✓ Found {len(ALL_POIS_BY_DESTINATION[destination_id])} POIs")
            else:
                print(f"✗ Destination ID not found!")
            print()

            experiences: List[Experience] = get_enums_from_str_list(
                serializer.data["experiences"], Experience
            )
            schedule: TravelSchedule = TravelSchedule(serializer.data["schedule"])
            budget: Budget = Budget(serializer.data.get("budget", "BUDGET_MID"))

            # Parse availability windows (optional)
            availability = None
            if "availability" in serializer.validated_data and serializer.validated_data["availability"]:
                availability = [
                    (window["start"], window["end"])
                    for window in serializer.validated_data["availability"]
                ]

            # Use TripPlanningAlgorithms adapter for all trips
            print(f"Using TripPlanningAlgorithms adapter for {days} day(s) with {len(planning_algorithms)} algorithms")
            from ..dao.poi_loader import ALL_POIS_BY_DESTINATION
            from ..trip_planning.constants import T_zone

            all_pois = ALL_POIS_BY_DESTINATION.get(destination_id, [])
            note = f'Trip planning with {days} day(s)' if days > 1 else 'Single-day trip planning'

            results: List[Itinerary] = []
            for planning_algo in planning_algorithms:
                if not all_pois:
                    # No POIs - return empty itinerary
                    result = Itinerary(
                        places=[],
                        planning_algo=planning_algo,
                        algo_version="0.5-adapted",
                    )
                elif planning_algo == PlanningAlgo.ALGO_GREEDY:
                    result = plan_multiday_trip_greedy(
                        days=days,
                        pois=all_pois,
                        destination_id=destination_id,
                        experiences=experiences,
                        schedule=schedule,
                        T_zone=T_zone,
                        budget=budget.value,
                        availability=availability,
                    )
                elif planning_algo == PlanningAlgo.ALGO_DP:
                    result = plan_multiday_trip_dp(
                        days=days,
                        pois=all_pois,
                        destination_id=destination_id,
                        experiences=experiences,
                        schedule=schedule,
                        T_zone=T_zone,
                        budget=budget.value,
                        availability=availability,
                    )
                else:
                    # DUMMY or unsupported algorithms
                    result = Itinerary(
                        places=[],
                        planning_algo=planning_algo,
                        algo_version="0.5-adapted",
                    )

                results.append(result)

            itineraries: Itineraries = Itineraries(results)

            # Add trip metadata to response
            response_data = itineraries.__dict__()
            response_data['trip_start_date'] = start_dt.isoformat()
            response_data['days_requested'] = days
            response_data['note'] = note

            return Response(data=response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=400)

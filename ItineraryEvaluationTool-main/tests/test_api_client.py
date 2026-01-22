#!/usr/bin/env python3
"""
Simple API client to test multi-day trip planning
"""

import requests
import json
from datetime import datetime

def test_trip_planning(days=2, algorithm="GREEDY", schedule="BALANCED", experiences=None):
    """
    Test the trip planning API

    Args:
        days: Number of days (1-7)
        algorithm: "GREEDY", "DP", or "DUMMY"
        schedule: "RELAXED", "BALANCED", or "PACKED"
        experiences: List of experience types
    """
    if experiences is None:
        experiences = ["CULTURE", "MUSEUM", "LANDMARK"]

    url = "http://0.0.0.0:8080/single_algo/"

    payload = {
        "days": days,
        "destination_id": "Los_Angeles|California|United_States",
        "experiences": experiences,
        "transportations": ["CAR"],
        "schedule": schedule,
        "algorithm": algorithm,
        "budget": "$$",
        "include_meal": False
    }

    print("=" * 80)
    print(f"Testing {days}-Day Trip with {algorithm} Algorithm ({schedule} schedule)")
    print("=" * 80)
    print()
    print("Request:")
    print(json.dumps(payload, indent=2))
    print()

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()

        data = response.json()

        print("Response:")
        print("-" * 80)
        print(f"Itinerary ID: {data.get('itinerary_id')}")
        print(f"Algorithm: {data.get('planning_algo')} (v{data.get('algo_version')})")
        print(f"Total Places: {len(data.get('places', []))}")
        print(f"Trip Start: {data.get('trip_start_date')}")
        print(f"Days Requested: {data.get('days_requested')}")
        print(f"Note: {data.get('note')}")
        print()

        places = data.get('places', [])

        if places:
            print("Itinerary Details:")
            print("-" * 80)

            current_day = None
            day_num = 0

            for i, place in enumerate(places, 1):
                start_ts = place['from_timestamp_sec']
                end_ts = place['to_timestamp_sec']

                start_dt = datetime.fromtimestamp(start_ts)
                end_dt = datetime.fromtimestamp(end_ts)
                duration = (end_dt - start_dt).total_seconds() / 60

                # Detect day changes
                if current_day is None or start_dt.date() != current_day:
                    current_day = start_dt.date()
                    day_num += 1
                    print()
                    print(f"Day {day_num} - {current_day.strftime('%A, %B %d, %Y')}")
                    print("=" * 80)

                print(f"  {i}. {place['place_name']}")
                print(f"     Time: {start_dt.strftime('%H:%M')} - {end_dt.strftime('%H:%M')} ({duration:.0f} min)")
                print(f"     Categories: {', '.join(place['place_category'])}")
                print()

            print()
            print(f"Summary: {len(places)} places across {day_num} day(s)")

        else:
            print("⚠ No places in itinerary")
            print("This might indicate:")
            print("  - POI filtering is too strict")
            print("  - No POIs match the selected experiences")
            print("  - Time constraints are too tight")

        print()

        # Save full response
        filename = f"trip_{days}days_{algorithm.lower()}_{schedule.lower()}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Full response saved to: {filename}")

        return data

    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        return None


if __name__ == "__main__":
    import sys

    # Parse command line arguments
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    algorithm = sys.argv[2] if len(sys.argv) > 2 else "GREEDY"
    schedule = sys.argv[3] if len(sys.argv) > 3 else "BALANCED"

    # Run test
    test_trip_planning(days=days, algorithm=algorithm, schedule=schedule)

    print()
    print("=" * 80)
    print("Usage: python3 test_api_client.py [days] [algorithm] [schedule]")
    print("  days: 1-7 (default: 2)")
    print("  algorithm: GREEDY, DP, DUMMY (default: GREEDY)")
    print("  schedule: RELAXED, BALANCED, PACKED (default: BALANCED)")
    print()
    print("Examples:")
    print("  python3 test_api_client.py 3 GREEDY PACKED")
    print("  python3 test_api_client.py 1 DP RELAXED")
    print("=" * 80)

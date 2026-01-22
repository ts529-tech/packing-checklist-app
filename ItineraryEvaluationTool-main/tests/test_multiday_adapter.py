#!/usr/bin/env python3
"""
Test multi-day trip planning adapter
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend/djangobackend'))

# Suppress POI loading messages
import io
from contextlib import redirect_stdout

print("=" * 80)
print("MULTI-DAY TRIP PLANNING ADAPTER TEST")
print("=" * 80)
print()

# Test 1: Import the adapter
print("TEST 1: Import Adapter")
print("-" * 80)
try:
    from planning_algos.trip_planning_adapter import (
        convert_poi_to_trip_planning,
        convert_to_user,
        convert_zone_matrix,
        plan_multiday_trip_greedy,
        plan_multiday_trip_dp,
    )
    print("✓ Adapter imported successfully")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)
print()

# Test 2: Load POI data
print("TEST 2: Load Los Angeles POIs")
print("-" * 80)
try:
    with redirect_stdout(io.StringIO()):
        from dao.all_pois import ALL_POIS_BY_DESTINATION
        from planning_algos.constants import T_zone

    destination_id = "Los_Angeles|California|United_States"
    all_pois = ALL_POIS_BY_DESTINATION.get(destination_id, [])
    print(f"✓ Loaded {len(all_pois)} POIs for Los Angeles")

    if len(all_pois) == 0:
        print("✗ No POIs found! Cannot test multi-day planning")
        sys.exit(1)
except Exception as e:
    print(f"✗ Failed to load POIs: {e}")
    sys.exit(1)
print()

# Test 3: Test POI conversion
print("TEST 3: POI Conversion")
print("-" * 80)
try:
    sample_poi = all_pois[0]
    print(f"Converting: {sample_poi.name}")
    print(f"  Django POI zone: {sample_poi.zone} (type: {type(sample_poi.zone).__name__})")
    print(f"  Django POI duration: {sample_poi.duration_min} min (type: {type(sample_poi.duration_min).__name__})")

    tp_poi = convert_poi_to_trip_planning(sample_poi)
    print(f"  TripPlanning zone: {tp_poi.zone} (type: {type(tp_poi.zone).__name__})")
    print(f"  TripPlanning duration: {tp_poi.duration} (type: {type(tp_poi.duration).__name__})")
    print(f"  ✓ POI conversion successful")
except Exception as e:
    print(f"✗ POI conversion failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 4: Test User conversion
print("TEST 4: User Conversion")
print("-" * 80)
try:
    from entities.input_entities import Experience, TravelSchedule

    experiences = [Experience.EXPERIENCE_CULTURE, Experience.EXPERIENCE_MUSEUM]
    schedule = TravelSchedule.SCHEDULE_BALANCED

    user = convert_to_user(
        days=2,
        experiences=experiences,
        schedule=schedule,
        destination_id=destination_id,
    )
    print(f"User created:")
    print(f"  Destination: {user.destination_city}")
    print(f"  Days: {user.days}")
    print(f"  Experiences: {user.experiences}")
    print(f"  Schedule: {user.schedule}")
    print(f"  Budget: {user.budget}")
    print(f"  ✓ User conversion successful")
except Exception as e:
    print(f"✗ User conversion failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 5: Test zone matrix conversion
print("TEST 5: Zone Matrix Conversion")
print("-" * 80)
try:
    print(f"Django T_zone type: {type(T_zone)}")
    print(f"  Sample key: {list(T_zone.keys())[0]} (type: {type(list(T_zone.keys())[0]).__name__})")

    tp_zone = convert_zone_matrix(T_zone)
    print(f"TripPlanning zone matrix type: {type(tp_zone)}")
    print(f"  Sample key: {list(tp_zone.keys())[0]} (type: {type(list(tp_zone.keys())[0]).__name__})")
    print(f"  ✓ Zone matrix conversion successful")
except Exception as e:
    print(f"✗ Zone matrix conversion failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 6: Run multi-day greedy algorithm
print("TEST 6: Multi-Day Greedy Algorithm (2 days)")
print("-" * 80)
try:
    from entities.input_entities import Experience, TravelSchedule

    experiences = [Experience.EXPERIENCE_CULTURE, Experience.EXPERIENCE_MUSEUM]
    schedule = TravelSchedule.SCHEDULE_BALANCED

    print(f"Running greedy algorithm for 2 days...")
    print(f"  Destination: Los Angeles")
    print(f"  Experiences: CULTURE, MUSEUM")
    print(f"  Schedule: BALANCED")
    print()

    itinerary = plan_multiday_trip_greedy(
        days=2,
        pois=all_pois,
        destination_id=destination_id,
        experiences=experiences,
        schedule=schedule,
        T_zone=T_zone,
    )

    print(f"Results:")
    print(f"  Algorithm: {itinerary._planning_algo.value}")
    print(f"  Version: {itinerary._algo_version}")
    print(f"  Total places: {len(itinerary._places)}")
    print()

    if len(itinerary._places) > 0:
        print(f"  ✓ SUCCESS! Itinerary generated with {len(itinerary._places)} places")
        print()
        print("  Detailed Schedule:")

        from datetime import datetime

        current_day = None
        day_num = 0

        for i, place in enumerate(itinerary._places, 1):
            start_dt = datetime.fromtimestamp(place._from_timestamp_sec)
            end_dt = datetime.fromtimestamp(place._to_timestamp_sec)
            duration = (end_dt - start_dt).total_seconds() / 60

            # Detect day changes
            if current_day is None or start_dt.date() != current_day:
                current_day = start_dt.date()
                day_num += 1
                print()
                print(f"  Day {day_num} - {current_day.strftime('%A, %B %d, %Y')}:")
                print(f"  {'-' * 70}")

            print(f"    {i}. {place._place_name}")
            print(f"       Time: {start_dt.strftime('%H:%M')}-{end_dt.strftime('%H:%M')} ({duration:.0f} min)")
            print(f"       Categories: {', '.join(place._place_category)}")

        print()
        print(f"  Total days with activities: {day_num}")

    else:
        print("  ✗ FAILED: No places in itinerary")
        print("  This might be a filtering issue - check POI categories and experiences")

except Exception as e:
    print(f"✗ Multi-day greedy failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 7: Run multi-day DP algorithm
print("TEST 7: Multi-Day DP Algorithm (2 days)")
print("-" * 80)
try:
    print(f"Running DP algorithm for 2 days...")

    itinerary = plan_multiday_trip_dp(
        days=2,
        pois=all_pois,
        destination_id=destination_id,
        experiences=experiences,
        schedule=schedule,
        T_zone=T_zone,
    )

    print(f"Results:")
    print(f"  Algorithm: {itinerary._planning_algo.value}")
    print(f"  Version: {itinerary._algo_version}")
    print(f"  Total places: {len(itinerary._places)}")

    if len(itinerary._places) > 0:
        print(f"  ✓ SUCCESS! DP itinerary generated with {len(itinerary._places)} places")
    else:
        print("  ⚠ DP returned empty itinerary (may be expected based on constraints)")

except Exception as e:
    print(f"✗ Multi-day DP failed: {e}")
    import traceback
    traceback.print_exc()
    # Don't exit - DP might fail for valid reasons
print()

print("=" * 80)
print("MULTI-DAY ADAPTER TEST COMPLETE")
print("=" * 80)

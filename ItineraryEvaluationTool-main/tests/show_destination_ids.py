#!/usr/bin/env python3
"""
Show the correct destination_id to use in API requests
"""

import json

print("=" * 80)
print("DESTINATION ID REFERENCE")
print("=" * 80)
print()

# Read the JSON file
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, '..', 'djangobackend', 'dao', 'sample_poi_data.json')
with open(json_path, 'r') as f:
    data = json.load(f)

print("Available destinations:")
print("-" * 80)

for city_name in data.keys():
    poi_count = len(data[city_name])

    # Apply the conversion logic from dao_utils.py
    # Step 1: Replace ", " with "|"
    # Step 2: Replace " " with "_"
    destination_id = city_name.replace(", ", "|").replace(" ", "_")

    print(f"City: {city_name}")
    print(f"  destination_id: \"{destination_id}\"")
    print(f"  POI count: {poi_count}")
    print()

print("=" * 80)
print("USE THIS IN YOUR API REQUEST")
print("=" * 80)
print()
print('For Los Angeles, use:')
print('  "destination_id": "Los_Angeles|California|United_States"')
print()

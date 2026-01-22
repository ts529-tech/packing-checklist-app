#!/usr/bin/env python3
"""
Test that categories are now consistent (no transformation needed)
"""

import json
import sys
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(script_dir, '..', 'djangobackend'))

from entities.input_entities import Experience

print("=" * 80)
print("CONSISTENCY TEST - Categories Match Exactly")
print("=" * 80)
print()

# Get categories from POI data
json_path = os.path.join(script_dir, '..', 'djangobackend', 'dao', 'sample_poi_data.json')
with open(json_path, 'r') as f:
    data = json.load(f)

cities = list(data.keys())
print(f"Cities in database: {len(cities)}")
for city in cities:
    print(f"  - {city}")
print()

la_pois = data['Los Angeles, California, United States']
poi_categories = set()
for poi in la_pois:
    cats = poi.get('category', [])
    if isinstance(cats, list):
        poi_categories.update(cats)

print(f"Categories in POI data ({len(poi_categories)}):")
for cat in sorted(poi_categories):
    print(f"  - {cat}")
print()

# Get Experience enum values
experience_values = {e.value for e in Experience}
print(f"Experience enum values ({len(experience_values)}):")
for exp in sorted(experience_values):
    print(f"  - {exp}")
print()

# Check consistency
print("Consistency Check:")
print("-" * 80)

# Normalize for comparison (case-insensitive)
poi_cats_lower = {c.lower() for c in poi_categories}
exp_vals_lower = {e.lower() for e in experience_values}

# Check if they match
if poi_cats_lower == exp_vals_lower:
    print("✓ PERFECT MATCH: Categories and Experiences are identical!")
else:
    missing_in_exp = poi_cats_lower - exp_vals_lower
    extra_in_exp = exp_vals_lower - poi_cats_lower

    if missing_in_exp:
        print(f"✗ Categories in POI data but NOT in Experience enum:")
        for cat in sorted(missing_in_exp):
            print(f"    - {cat}")

    if extra_in_exp:
        print(f"✗ Experience enum values NOT in POI data:")
        for exp in sorted(extra_in_exp):
            print(f"    - {exp}")

    if not missing_in_exp and not extra_in_exp:
        print("✓ All categories match (case-insensitive)")

print()

# Test matching
print("Matching Test:")
print("-" * 80)
from planning_algos.planning_utils import intersects

# Test 1: Culture matches CULTURE
poi_cats = ["Culture", "Landmark"]
user_exps = ["culture", "museum"]  # normalized from enum
result = intersects(poi_cats, user_exps)
print(f"Test 1: POI ['Culture', 'Landmark'] vs User ['culture', 'museum']")
print(f"  Result: {result} (expected True)")
print(f"  {'✓ PASS' if result else '✗ FAIL'}")
print()

# Test 2: Museum matches MUSEUM
poi_cats = ["Museum", "History"]
user_exps = ["museum"]
result = intersects(poi_cats, user_exps)
print(f"Test 2: POI ['Museum', 'History'] vs User ['museum']")
print(f"  Result: {result} (expected True)")
print(f"  {'✓ PASS' if result else '✗ FAIL'}")
print()

print("=" * 80)
print("TEST COMPLETE")
print("=" * 80)

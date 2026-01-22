#!/usr/bin/env python3
"""
Test that category matching now works with aliases
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend/djangobackend'))

from planning_algos.planning_utils import intersects

print("Testing category aliasing fix...")
print()

# Test case 1: "culture" should match "cultural"
poi_cats = ["culture", "landmark"]
user_exps = ["cultural", "museum"]
result = intersects(poi_cats, user_exps)
print(f"Test 1: POI ['culture', 'landmark'] vs User ['cultural', 'museum']")
print(f"  Expected: True (culture = cultural)")
print(f"  Result: {result}")
print(f"  {'✓ PASS' if result else '✗ FAIL'}")
print()

# Test case 2: "museum" should match "museum"
poi_cats = ["museum", "history"]
user_exps = ["museum", "cultural"]
result = intersects(poi_cats, user_exps)
print(f"Test 2: POI ['museum', 'history'] vs User ['museum', 'cultural']")
print(f"  Expected: True (museum = museum)")
print(f"  Result: {result}")
print(f"  {'✓ PASS' if result else '✗ FAIL'}")
print()

# Test case 3: No overlap
poi_cats = ["park", "beach"]
user_exps = ["museum", "cultural"]
result = intersects(poi_cats, user_exps)
print(f"Test 3: POI ['park', 'beach'] vs User ['museum', 'cultural']")
print(f"  Expected: False (no overlap)")
print(f"  Result: {result}")
print(f"  {'✓ PASS' if not result else '✗ FAIL'}")
print()

# Test case 4: Case insensitive
poi_cats = ["Museum", "Culture"]
user_exps = ["CULTURAL", "HISTORY"]
result = intersects(poi_cats, user_exps)
print(f"Test 4: POI ['Museum', 'Culture'] vs User ['CULTURAL', 'HISTORY']")
print(f"  Expected: True (case insensitive)")
print(f"  Result: {result}")
print(f"  {'✓ PASS' if result else '✗ FAIL'}")
print()

print("All tests completed!")

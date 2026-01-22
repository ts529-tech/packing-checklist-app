#!/usr/bin/env python3

import os
import sys
import django

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

from packing_checklist.adapters.packing_adapter import normalize_destination, get_destination_mapping

def test_destination_mapping():
    print("Testing destination mapping...")
    
    # Test direct city lookup
    test_cases = [
        "Paris",      # Should work directly
        "France",     # Should map to a French city
        "Tokyo",      # Should work directly 
        "Japan",      # Should map to a Japanese city
        "NonExistent" # Should return as-is
    ]
    
    destinations, country_to_city = get_destination_mapping()
    print(f"Loaded {len(destinations)} destinations")
    print(f"Country mappings: {len(country_to_city)}")
    print(f"Sample countries: {list(country_to_city.keys())[:10]}")
    
    for test_dest in test_cases:
        normalized = normalize_destination(test_dest)
        print(f"'{test_dest}' -> '{normalized}'")

if __name__ == "__main__":
    test_destination_mapping()
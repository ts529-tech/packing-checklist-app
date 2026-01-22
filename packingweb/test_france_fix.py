#!/usr/bin/env python3

import os
import sys
import django

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

from packing_checklist.entities.input_entities import TravelRequest, TravelType, Purpose, LuggageType
from packing_checklist.adapters.packing_adapter import generate_packing_checklist

def test_france_passport_fix():
    """Test that 'France' destination now properly triggers passport requirements"""
    
    print("=== Testing France destination with passport fix ===")
    
    # Test case: NY -> France (should trigger international/passport)
    france_request = TravelRequest(
        travel_type=TravelType.INTERNATIONAL,
        destination="France",  # Using country name instead of city
        purpose=Purpose.LEISURE_TRIP,
        luggage_type=LuggageType.CARRY_ON,
        duration_days=5,
        activities=[],
        special_needs=None,
        temperature_f=None,
        max_weight_kg=7
    )
    
    # Set additional attributes expected by adapter
    france_request._source_data = "New York"
    france_request._gender_data = "Male" 
    france_request._age_data = 35
    france_request._accommodation_data = "Hotel or Resort"
    france_request._all_special_needs_data = []
    
    try:
        checklist = generate_packing_checklist(france_request)
        
        print(f"Generated {len(checklist.items)} items")
        
        # Check for passport
        passport_items = [item for item in checklist.items if "passport" in item.name.lower() or item.item_id == "DOC-PASSPORT"]
        print(f"Passport items found: {len(passport_items)}")
        
        if passport_items:
            for item in passport_items:
                print(f"✓ Found: {item.name} (criticality: {item.criticality})")
        else:
            print("✗ No passport items found")
            
        # Check derived properties for travel type detection
        derived = checklist.context_summary
        print(f"Travel type detection working: {derived}")
        
        # Show some key items for verification
        mandatory_items = [item for item in checklist.items if item.criticality == "mandatory"]
        print(f"\nMandatory items ({len(mandatory_items)}):")
        for item in mandatory_items[:10]:  # First 10
            print(f"  {item.name} (qty: {item.quantity})")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_france_passport_fix()
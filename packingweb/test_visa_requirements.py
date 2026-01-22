#!/usr/bin/env python3

import os
import sys
import django

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

from packing_checklist.entities.input_entities import TravelRequest, TravelType, Purpose, LuggageType
from packing_checklist.adapters.packing_adapter import generate_packing_checklist

def test_visa_requirements():
    """Test visa document appearance for international destinations"""
    
    print("=== Testing Visa Document Requirements ===")
    
    # Test destinations that might require visas for US citizens
    test_destinations = [
        ("China", "International destination that typically requires visa"),
        ("Russia", "International destination that typically requires visa"),
        ("India", "International destination that typically requires visa"),
        ("France", "International destination that typically doesn't require visa for US tourists"),
        ("Tokyo", "International destination - Japan")
    ]
    
    for destination, description in test_destinations:
        print(f"\n--- Testing {destination} ({description}) ---")
        
        request = TravelRequest(
            travel_type=TravelType.INTERNATIONAL,
            destination=destination,
            purpose=Purpose.LEISURE_TRIP,
            luggage_type=LuggageType.CARRY_ON,
            duration_days=7,
            activities=[],
            special_needs=None,
            temperature_f=None,
            max_weight_kg=7
        )
        
        # Set additional attributes
        request._source_data = "New York"
        request._gender_data = "Male" 
        request._age_data = 35
        request._accommodation_data = "Hotel or Resort"
        request._all_special_needs_data = []
        
        try:
            checklist = generate_packing_checklist(request)
            
            # Look for document items
            passport_items = [item for item in checklist.items if "passport" in item.name.lower() or item.item_id == "DOC-PASSPORT"]
            visa_items = [item for item in checklist.items if "visa" in item.name.lower() or item.item_id == "DOC-VISA"]
            
            print(f"  Items generated: {len(checklist.items)}")
            print(f"  Passport items: {len(passport_items)}")
            if passport_items:
                for item in passport_items:
                    print(f"    ✓ {item.name} (criticality: {item.criticality})")
            
            print(f"  Visa items: {len(visa_items)}")
            if visa_items:
                for item in visa_items:
                    print(f"    ✓ {item.name} (criticality: {item.criticality})")
            else:
                print(f"    ✗ No visa items found")
            
            # Check if docs_ready status mentions visa
            derived = checklist.context_summary
            docs_missing = derived.get('docs_missing', [])
            if 'DOC-VISA' in docs_missing:
                print(f"    ⚠ Visa marked as missing in docs_missing")
            
        except Exception as e:
            print(f"  Error: {e}")

def test_catalog_for_visa():
    """Check if visa document exists in catalog"""
    from core.catalog import load_catalog
    from pathlib import Path
    
    project_root = Path(__file__).parent
    catalog_path = project_root / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    print(f"\n=== Checking Catalog for Visa Document ===")
    print(f"Total items in catalog: {len(catalog.items)}")
    
    visa_items = {k: v for k, v in catalog.items.items() if "visa" in v.name.lower() or "visa" in k.lower()}
    print(f"Visa-related items found: {len(visa_items)}")
    
    for item_id, item in visa_items.items():
        print(f"  {item_id}: {item.name} (category: {item.category_id})")

if __name__ == "__main__":
    test_catalog_for_visa()
    test_visa_requirements()
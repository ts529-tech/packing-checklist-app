#!/usr/bin/env python3

import os
import sys
import django

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

from packing_checklist.entities.input_entities import TravelRequest, TravelType, Purpose, LuggageType, Activity
from packing_checklist.adapters.packing_adapter import generate_packing_checklist

def test_focused_issues():
    """Focused testing to identify key issues with activities, special needs, and quantities"""
    
    print("=" * 80)
    print("FOCUSED ISSUE TESTING")
    print("=" * 80)
    
    issues_found = []
    
    # Helper function
    def create_request(**kwargs):
        defaults = {
            'travel_type': TravelType.INTERNATIONAL,
            'destination': 'Paris',
            'purpose': Purpose.LEISURE_TRIP,
            'luggage_type': LuggageType.CARRY_ON,
            'duration_days': 5,
            'activities': [],
            'special_needs': None,
            'temperature_f': None,
            'max_weight_kg': 7
        }
        defaults.update(kwargs)
        
        request = TravelRequest(**defaults)
        request._source_data = "New York"
        request._gender_data = "Male"
        request._age_data = 35
        request._accommodation_data = "Hotel or Resort"
        request._all_special_needs_data = kwargs.get('all_special_needs', [])
        return request
    
    # 1. TEST QUANTITY CALCULATIONS
    print(f"\n1. TESTING QUANTITY CALCULATIONS")
    print("-" * 50)
    
    duration_tests = [1, 3, 7, 14]
    for duration in duration_tests:
        print(f"\nTesting {duration} day trip:")
        try:
            request = create_request(duration_days=duration)
            checklist = generate_packing_checklist(request)
            
            # Check underwear quantities
            underwear_items = [item for item in checklist.items if 'underwear' in item.name.lower()]
            socks_items = [item for item in checklist.items if 'socks' in item.name.lower()]
            
            for item in underwear_items:
                expected_qty = duration + 1
                print(f"  Underwear: {item.name} - Qty: {item.quantity} (expected: {expected_qty})")
                if item.quantity != expected_qty:
                    issues_found.append(f"❌ {duration}-day trip: Underwear qty {item.quantity} ≠ {expected_qty}")
            
            for item in socks_items:
                expected_qty = duration + 1
                print(f"  Socks: {item.name} - Qty: {item.quantity} (expected: {expected_qty})")
                if item.quantity != expected_qty:
                    issues_found.append(f"❌ {duration}-day trip: Socks qty {item.quantity} ≠ {expected_qty}")
                    
            if not underwear_items:
                issues_found.append(f"❌ {duration}-day trip: No underwear items found")
            if not socks_items:
                issues_found.append(f"❌ {duration}-day trip: No socks items found")
                
        except Exception as e:
            issues_found.append(f"❌ {duration}-day trip: Error - {str(e)}")
    
    # 2. TEST ACTIVITY ITEMS
    print(f"\n2. TESTING ACTIVITY ITEMS")
    print("-" * 50)
    
    activity_tests = [
        (Activity.HIKING, ['hiking', 'boots', 'backpack', 'trail']),
        (Activity.WATER_SPORTS, ['swimsuit', 'swim', 'goggles', 'towel', 'sunscreen']),
        (Activity.BUSINESS_EVENTS, ['suit', 'tie', 'dress', 'business', 'formal']),
        (Activity.PHOTOGRAPHY, ['camera', 'lens', 'tripod', 'memory', 'battery']),
        (Activity.SNOW_SPORTS, ['ski', 'snow', 'winter', 'gloves', 'goggles'])
    ]
    
    for activity, keywords in activity_tests:
        print(f"\nTesting activity: {activity.value}")
        try:
            request = create_request(activities=[activity])
            checklist = generate_packing_checklist(request)
            
            activity_items = [item for item in checklist.items 
                            if any(keyword in item.name.lower() for keyword in keywords)]
            
            print(f"  Total items: {len(checklist.items)}")
            print(f"  Activity-specific items: {len(activity_items)}")
            
            if activity_items:
                for item in activity_items[:3]:  # Show first 3
                    print(f"    - {item.name}")
            
            if len(activity_items) == 0:
                issues_found.append(f"❌ {activity.value}: No activity-specific items found")
                
        except Exception as e:
            issues_found.append(f"❌ {activity.value}: Error - {str(e)}")
    
    # 3. TEST SPECIAL NEEDS
    print(f"\n3. TESTING SPECIAL NEEDS")
    print("-" * 50)
    
    special_needs_tests = [
        ("Medical Needs", ['medical', 'medication', 'prescription', 'pills']),
        ("With Child", ['diaper', 'baby', 'child', 'stroller', 'formula']),
        ("Senior Citizen", ['medical', 'medication', 'comfort'])
    ]
    
    for special_need, keywords in special_needs_tests:
        print(f"\nTesting special need: {special_need}")
        try:
            request = create_request(
                special_needs=special_need,
                all_special_needs=[special_need]
            )
            checklist = generate_packing_checklist(request)
            
            special_items = [item for item in checklist.items 
                           if any(keyword in item.name.lower() for keyword in keywords)]
            
            print(f"  Total items: {len(checklist.items)}")
            print(f"  Special need items: {len(special_items)}")
            
            if special_items:
                for item in special_items[:3]:  # Show first 3
                    print(f"    - {item.name}")
            
            if len(special_items) == 0:
                issues_found.append(f"❌ {special_need}: No special need items found")
                
        except Exception as e:
            issues_found.append(f"❌ {special_need}: Error - {str(e)}")
    
    # 4. TEST PURPOSE-SPECIFIC ITEMS
    print(f"\n4. TESTING PURPOSE-SPECIFIC ITEMS")
    print("-" * 50)
    
    purpose_tests = [
        (Purpose.BUSINESS_TRIP, ['suit', 'tie', 'dress', 'formal', 'business']),
        (Purpose.LEISURE_TRIP, ['casual', 'comfortable']),
        (Purpose.ADVENTURE_TRIP, ['outdoor', 'hiking', 'adventure'])
    ]
    
    for purpose, keywords in purpose_tests:
        print(f"\nTesting purpose: {purpose.value}")
        try:
            request = create_request(purpose=purpose)
            checklist = generate_packing_checklist(request)
            
            purpose_items = [item for item in checklist.items 
                           if any(keyword in item.name.lower() for keyword in keywords)]
            
            print(f"  Total items: {len(checklist.items)}")
            print(f"  Purpose-specific items: {len(purpose_items)}")
            
            if purpose_items:
                for item in purpose_items[:3]:  # Show first 3
                    print(f"    - {item.name}")
            
            # Only business trips should have business items
            if purpose == Purpose.BUSINESS_TRIP and len(purpose_items) == 0:
                issues_found.append(f"❌ {purpose.value}: No business items for business trip")
                
        except Exception as e:
            issues_found.append(f"❌ {purpose.value}: Error - {str(e)}")
    
    # 5. TEST LUGGAGE RESTRICTIONS
    print(f"\n5. TESTING LUGGAGE RESTRICTIONS")
    print("-" * 50)
    
    luggage_tests = [
        (LuggageType.PERSONAL, 20),  # Personal item should have fewer items
        (LuggageType.CARRY_ON, 50),  # Carry-on moderate
        (LuggageType.CHECKED, 100)   # Checked can have more
    ]
    
    for luggage_type, max_expected in luggage_tests:
        print(f"\nTesting luggage: {luggage_type.value}")
        try:
            request = create_request(luggage_type=luggage_type)
            checklist = generate_packing_checklist(request)
            
            print(f"  Total items: {len(checklist.items)}")
            print(f"  Expected max: ~{max_expected}")
            
            # Check TSA compliance for carry-on
            if luggage_type == LuggageType.CARRY_ON:
                liquids_compliant = checklist.context_summary.get('tsa_liquids_compliant', True)
                battery_compliant = checklist.context_summary.get('battery_compliant', True)
                print(f"  TSA liquids compliant: {liquids_compliant}")
                print(f"  Battery compliant: {battery_compliant}")
                
        except Exception as e:
            issues_found.append(f"❌ {luggage_type.value}: Error - {str(e)}")
    
    # SUMMARY
    print(f"\n{'='*80}")
    print("ISSUE SUMMARY")
    print(f"{'='*80}")
    
    if issues_found:
        print(f"\n❌ ISSUES FOUND ({len(issues_found)}):")
        for i, issue in enumerate(issues_found, 1):
            print(f"  {i:2d}. {issue}")
    else:
        print(f"\n✅ NO MAJOR ISSUES FOUND")
    
    # Additional checks - Missing tasks warnings
    print(f"\n📋 ADDITIONAL OBSERVATIONS:")
    print(f"  - Many task warnings appear (task not found in catalog)")
    print(f"  - This suggests task catalog integration issues")
    print(f"  - Rules are firing but referencing non-existent tasks")
    
    return issues_found

if __name__ == "__main__":
    test_focused_issues()
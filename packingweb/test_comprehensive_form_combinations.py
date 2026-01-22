#!/usr/bin/env python3

import os
import sys
import django

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

from packing_checklist.entities.input_entities import TravelRequest, TravelType, Purpose, LuggageType, Activity
from packing_checklist.adapters.packing_adapter import generate_packing_checklist

def create_test_request(name, **kwargs):
    """Create a test request with defaults and overrides"""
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
    
    # Override with provided kwargs
    defaults.update(kwargs)
    
    request = TravelRequest(**defaults)
    
    # Set additional attributes
    request._source_data = kwargs.get('origin', 'New York')
    request._gender_data = kwargs.get('gender', 'Male')
    request._age_data = kwargs.get('age', 35)
    request._accommodation_data = kwargs.get('accommodation', 'Hotel or Resort')
    request._all_special_needs_data = kwargs.get('all_special_needs', [])
    
    return request

def test_comprehensive_form_combinations():
    """Comprehensive testing of all form combinations to identify issues"""
    
    print("=" * 80)
    print("COMPREHENSIVE FORM COMBINATION TESTING")
    print("=" * 80)
    
    issues_found = []
    
    # Test categories
    test_categories = [
        "TRAVEL TYPE COMBINATIONS",
        "PURPOSE COMBINATIONS", 
        "LUGGAGE COMBINATIONS",
        "DURATION COMBINATIONS",
        "ACTIVITY COMBINATIONS",
        "SPECIAL NEEDS COMBINATIONS",
        "TEMPERATURE/WEATHER COMBINATIONS",
        "DESTINATION COMBINATIONS"
    ]
    
    # 1. TRAVEL TYPE COMBINATIONS
    print(f"\n{'='*60}")
    print("1. TRAVEL TYPE COMBINATIONS")
    print(f"{'='*60}")
    
    travel_type_tests = [
        ("International to Europe", {
            'travel_type': TravelType.INTERNATIONAL, 
            'destination': 'Paris',
            'origin': 'New York'
        }),
        ("International to Asia", {
            'travel_type': TravelType.INTERNATIONAL,
            'destination': 'Tokyo', 
            'origin': 'Los Angeles'
        }),
        ("Domestic US", {
            'travel_type': TravelType.DOMESTIC,
            'destination': 'Miami',
            'origin': 'New York'
        })
    ]
    
    for test_name, params in travel_type_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            passport_found = any("passport" in item.name.lower() for item in checklist.items)
            docs_ready = checklist.context_summary.get('docs_ready', False)
            
            print(f"  ✓ Items: {len(checklist.items)}")
            print(f"  ✓ Passport found: {passport_found}")
            print(f"  ✓ Docs ready: {docs_ready}")
            
            # Check for expected items based on travel type
            if params.get('travel_type') == TravelType.INTERNATIONAL:
                if not passport_found:
                    issues_found.append(f"❌ {test_name}: No passport for international travel")
            else:
                if passport_found:
                    issues_found.append(f"❌ {test_name}: Passport found for domestic travel")
                    
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 2. PURPOSE COMBINATIONS  
    print(f"\n{'='*60}")
    print("2. PURPOSE COMBINATIONS")
    print(f"{'='*60}")
    
    purpose_tests = [
        ("Business Trip", {'purpose': Purpose.BUSINESS_TRIP}),
        ("Leisure Trip", {'purpose': Purpose.LEISURE_TRIP}),
        ("Family Visit", {'purpose': Purpose.FAMILY_VISIT}),
        ("Adventure Trip", {'purpose': Purpose.ADVENTURE_TRIP})
    ]
    
    for test_name, params in purpose_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            business_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                             for keyword in ['suit', 'tie', 'dress', 'formal', 'business'])]
            
            print(f"  ✓ Items: {len(checklist.items)}")
            print(f"  ✓ Business items: {len(business_items)}")
            
            # Check business items for business trips
            if params.get('purpose') == Purpose.BUSINESS_TRIP:
                if len(business_items) == 0:
                    issues_found.append(f"❌ {test_name}: No business items for business trip")
                    
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 3. LUGGAGE COMBINATIONS
    print(f"\n{'='*60}")
    print("3. LUGGAGE COMBINATIONS") 
    print(f"{'='*60}")
    
    luggage_tests = [
        ("Personal Item", {'luggage_type': LuggageType.PERSONAL_ITEM}),
        ("Carry-On", {'luggage_type': LuggageType.CARRY_ON}),
        ("Checked Baggage", {'luggage_type': LuggageType.CHECKED_BAGGAGE})
    ]
    
    for test_name, params in luggage_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            tsa_restricted = checklist.context_summary.get('tsa_liquids_compliant', True)
            battery_compliant = checklist.context_summary.get('battery_compliant', True)
            
            print(f"  ✓ Items: {len(checklist.items)}")
            print(f"  ✓ TSA compliant: {tsa_restricted}")
            print(f"  ✓ Battery compliant: {battery_compliant}")
            
            # Check constraints based on luggage type
            if params.get('luggage_type') == LuggageType.PERSONAL_ITEM:
                if len(checklist.items) > 30:  # Arbitrary threshold
                    issues_found.append(f"⚠️ {test_name}: Too many items ({len(checklist.items)}) for personal item")
                    
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 4. DURATION COMBINATIONS
    print(f"\n{'='*60}")
    print("4. DURATION COMBINATIONS")
    print(f"{'='*60}")
    
    duration_tests = [
        ("1 Day Trip", {'duration_days': 1}),
        ("Weekend 3 Days", {'duration_days': 3}),
        ("Week Trip", {'duration_days': 7}),
        ("Long Trip", {'duration_days': 14})
    ]
    
    for test_name, params in duration_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            clothing_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                             for keyword in ['shirt', 'pants', 'underwear', 'socks'])]
            
            # Check quantity calculations
            underwear_items = [item for item in checklist.items if 'underwear' in item.name.lower()]
            socks_items = [item for item in checklist.items if 'socks' in item.name.lower()]
            
            print(f"  ✓ Items: {len(checklist.items)}")
            print(f"  ✓ Clothing items: {len(clothing_items)}")
            
            for item in underwear_items[:1]:  # Check first underwear item
                expected_qty = params['duration_days'] + 1
                print(f"  ✓ Underwear qty: {item.quantity} (expected: {expected_qty})")
                if item.quantity != expected_qty:
                    issues_found.append(f"❌ {test_name}: Underwear quantity {item.quantity} != {expected_qty}")
            
            for item in socks_items[:1]:  # Check first socks item  
                expected_qty = params['duration_days'] + 1
                print(f"  ✓ Socks qty: {item.quantity} (expected: {expected_qty})")
                if item.quantity != expected_qty:
                    issues_found.append(f"❌ {test_name}: Socks quantity {item.quantity} != {expected_qty}")
                    
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 5. ACTIVITY COMBINATIONS
    print(f"\n{'='*60}")
    print("5. ACTIVITY COMBINATIONS")
    print(f"{'='*60}")
    
    activity_tests = [
        ("Hiking", {'activities': [Activity.HIKING]}),
        ("Water Sports", {'activities': [Activity.WATER_SPORTS]}),
        ("Business Events", {'activities': [Activity.BUSINESS_EVENTS]}),
        ("Snow Sports", {'activities': [Activity.SNOW_SPORTS]}),
        ("Photography", {'activities': [Activity.PHOTOGRAPHY]}),
        ("Multiple Activities", {'activities': [Activity.HIKING, Activity.PHOTOGRAPHY, Activity.WATER_SPORTS]})
    ]
    
    for test_name, params in activity_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            activity_specific_items = []
            activities = params['activities']
            
            for activity in activities:
                if activity == Activity.HIKING:
                    activity_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                                     for keyword in ['hiking', 'boots', 'backpack', 'trail'])]
                elif activity == Activity.WATER_SPORTS:
                    activity_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                                     for keyword in ['swimsuit', 'goggles', 'towel', 'sunscreen'])]
                elif activity == Activity.BUSINESS_EVENTS:
                    activity_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                                     for keyword in ['suit', 'tie', 'dress', 'business', 'formal'])]
                elif activity == Activity.SNOW_SPORTS:
                    activity_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                                     for keyword in ['ski', 'snow', 'winter', 'gloves', 'goggles'])]
                elif activity == Activity.PHOTOGRAPHY:
                    activity_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                                     for keyword in ['camera', 'lens', 'tripod', 'memory', 'battery'])]
                else:
                    activity_items = []
                
                activity_specific_items.extend(activity_items)
                print(f"  ✓ {activity.value} items: {len(activity_items)}")
                
                if len(activity_items) == 0:
                    issues_found.append(f"❌ {test_name}: No items found for {activity.value}")
            
            print(f"  ✓ Total items: {len(checklist.items)}")
            print(f"  ✓ Activity-specific items: {len(set(activity_specific_items))}")
            
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 6. SPECIAL NEEDS COMBINATIONS
    print(f"\n{'='*60}")
    print("6. SPECIAL NEEDS COMBINATIONS")
    print(f"{'='*60}")
    
    special_needs_tests = [
        ("Medical Needs", {'special_needs': 'Medical Needs', 'all_special_needs': ['Medical Needs']}),
        ("With Child", {'special_needs': 'With Child', 'all_special_needs': ['With Child']}),
        ("Senior Citizen", {'special_needs': 'Senior Citizen', 'all_special_needs': ['Senior Citizen']}),
        ("Multiple Special Needs", {'special_needs': 'Medical Needs', 'all_special_needs': ['Medical Needs', 'Senior Citizen']})
    ]
    
    for test_name, params in special_needs_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            medical_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                           for keyword in ['medication', 'medical', 'prescription', 'pills'])]
            child_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                          for keyword in ['diaper', 'baby', 'child', 'stroller'])]
            
            print(f"  ✓ Total items: {len(checklist.items)}")
            print(f"  ✓ Medical items: {len(medical_items)}")
            print(f"  ✓ Child items: {len(child_items)}")
            
            special_needs = params.get('all_special_needs', [])
            if 'Medical Needs' in special_needs and len(medical_items) == 0:
                issues_found.append(f"❌ {test_name}: No medical items for Medical Needs")
            if 'With Child' in special_needs and len(child_items) == 0:
                issues_found.append(f"❌ {test_name}: No child items for With Child")
                
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # 7. WEATHER/TEMPERATURE COMBINATIONS
    print(f"\n{'='*60}")
    print("7. WEATHER/TEMPERATURE COMBINATIONS")
    print(f"{'='*60}")
    
    weather_tests = [
        ("Cold Weather", {'temperature_f': 30, 'destination': 'Oslo'}),
        ("Hot Weather", {'temperature_f': 90, 'destination': 'Bangkok'}),
        ("Mild Weather", {'temperature_f': 65, 'destination': 'Paris'})
    ]
    
    for test_name, params in weather_tests:
        print(f"\nTesting: {test_name}")
        try:
            request = create_test_request(test_name, **params)
            checklist = generate_packing_checklist(request)
            
            cold_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                         for keyword in ['jacket', 'sweater', 'coat', 'warm', 'winter'])]
            hot_items = [item for item in checklist.items if any(keyword in item.name.lower() 
                        for keyword in ['shorts', 'sunscreen', 'hat', 'light', 'summer'])]
            
            print(f"  ✓ Total items: {len(checklist.items)}")
            print(f"  ✓ Cold weather items: {len(cold_items)}")
            print(f"  ✓ Hot weather items: {len(hot_items)}")
            
            temp = params.get('temperature_f', 65)
            if temp <= 40 and len(cold_items) == 0:
                issues_found.append(f"❌ {test_name}: No cold weather items for {temp}°F")
            if temp >= 80 and len(hot_items) == 0:
                issues_found.append(f"❌ {test_name}: No hot weather items for {temp}°F")
                
        except Exception as e:
            issues_found.append(f"❌ {test_name}: Error - {str(e)}")
            print(f"  ❌ Error: {e}")
    
    # SUMMARY OF ISSUES
    print(f"\n{'='*80}")
    print("COMPREHENSIVE TEST RESULTS SUMMARY")
    print(f"{'='*80}")
    
    if issues_found:
        print(f"\n❌ ISSUES FOUND ({len(issues_found)}):")
        for i, issue in enumerate(issues_found, 1):
            print(f"  {i:2d}. {issue}")
    else:
        print(f"\n✅ NO ISSUES FOUND - All tests passed!")
    
    print(f"\nTotal tests completed: {len(travel_type_tests) + len(purpose_tests) + len(luggage_tests) + len(duration_tests) + len(activity_tests) + len(special_needs_tests) + len(weather_tests)}")
    print(f"Issues found: {len(issues_found)}")

if __name__ == "__main__":
    test_comprehensive_form_combinations()
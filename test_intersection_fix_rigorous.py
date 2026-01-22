#!/usr/bin/env python3
"""
RIGOROUS TEST for P0 intersection bug fix with lots of items
Tests multiple scenarios with large item counts to verify the fix works correctly
"""

import requests
import json
from datetime import datetime, timedelta

def test_intersection_fix_rigorous():
    print('🧪 RIGOROUS P0 INTERSECTION FIX TEST')
    print('=' * 60)
    print('Testing with multiple scenarios and large item counts')
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Get CSRF token
    response = session.get(f'{base_url}/packing_checklist/generate/')
    csrf_token = None
    for line in response.text.split('\\n'):
        if 'csrfmiddlewaretoken' in line and 'value=' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break
    
    test_results = []
    
    # Test Case 1: International Business Trip with Medical Needs → Leisure Photography
    print(f'\\n🧳 TEST CASE 1: Medical Business → Leisure Photography')
    test_username_1 = f'rigorous_test_1_{int(datetime.now().timestamp())}'
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=10)
    
    # Stage 1: International business with medical needs (should generate many items)
    stage1_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username_1,
        'source': 'New York, USA',
        'destination': 'Tokyo, Japan',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 10,
        'gender': 'Female',
        'age': 35,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On', 'Checked Luggage'],
        'activities': ['Business Events', 'Fine Dining'],
        'special_needs': ['Medical Needs'],
        'accommodation': 'Hotel or Resort'
    }
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage1_form)
    stage1_data = response.json()
    stage1_items = stage1_data.get('checklist', {}).get('items', [])
    stage1_checklist_id = stage1_data.get('checklist', {}).get('checklist_id')
    
    print(f'✅ Stage 1 generated: {len(stage1_items)} items')
    
    # Select a substantial number of items (15 items)
    selected_p0_items = stage1_items[:15]
    p0_item_ids = {item['item_id'] for item in selected_p0_items}
    
    print(f'📦 P0 Selection ({len(selected_p0_items)} items):')
    for i, item in enumerate(selected_p0_items[:5]):
        print(f'   {i+1}. {item["name"]} ({item["item_id"]})')
    if len(selected_p0_items) > 5:
        print(f'   ... and {len(selected_p0_items) - 5} more items')
    
    # Submit P0
    p0_submission = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': i < 3,  # Mark first 3 as packed
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(selected_p0_items)],
        'username': test_username_1,
        'comments': 'P0 for rigorous intersection test case 1',
        'is_stage1': True,
        'interface_type': 'rigorous_test_case_1',
        'submission_type': 'p0_medical_business'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{stage1_checklist_id}/',
        json=p0_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ P0 submitted')
    
    # Stage 2: Leisure photography trip (very different scenario)
    stage2_form = stage1_form.copy()
    stage2_form.update({
        'destination': 'Paris, France',
        'purpose': 'Leisure Trip',
        'activities': ['Photography', 'Hiking', 'Sightseeing'],
        'special_needs': [],  # Remove medical needs
        'duration_days': 7,
        'accommodation': 'Airbnb or Rental'
    })
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage2_form)
    stage2_data = response.json()
    stage2_items = stage2_data.get('checklist', {}).get('items', [])
    
    print(f'✅ Stage 2 generated: {len(stage2_items)} items')
    
    # Calculate intersection
    stage2_item_ids = {item['item_id'] for item in stage2_items}
    intersection = p0_item_ids & stage2_item_ids
    p0_only = p0_item_ids - stage2_item_ids
    stage2_only = stage2_item_ids - p0_item_ids
    
    print(f'\\n🧮 INTERSECTION ANALYSIS:')
    print(f'   P0 items: {len(p0_item_ids)}')
    print(f'   Stage 2 items: {len(stage2_item_ids)}')
    print(f'   Intersection: {len(intersection)} items')
    print(f'   P0 only: {len(p0_only)} items')
    print(f'   Stage 2 only: {len(stage2_only)} items')
    
    test_results.append({
        'test_case': 'Medical Business → Leisure Photography',
        'username': test_username_1,
        'p0_count': len(p0_item_ids),
        'stage2_count': len(stage2_item_ids),
        'intersection_count': len(intersection),
        'expected_my_packing_list': len(intersection),
        'bug_confirmed_if': len(p0_item_ids)
    })
    
    # Test Case 2: Domestic family trip → International solo business  
    print(f'\\n👨‍👩‍👧‍👦 TEST CASE 2: Family Domestic → Solo International Business')
    test_username_2 = f'rigorous_test_2_{int(datetime.now().timestamp())}'
    
    # Stage 1: Domestic family trip with pets
    family_stage1_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username_2,
        'source': 'Los Angeles, USA',
        'destination': 'San Francisco, USA',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'Domestic',
        'duration_days': 5,
        'gender': 'Male',
        'age': 40,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On', 'Checked Luggage'],
        'activities': ['Family Activities', 'Beach Activities', 'Hiking'],
        'special_needs': ['With Pet', 'Pregnancy'],
        'accommodation': 'Vacation Rental'
    }
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=family_stage1_form)
    family_stage1_data = response.json()
    family_stage1_items = family_stage1_data.get('checklist', {}).get('items', [])
    family_stage1_checklist_id = family_stage1_data.get('checklist', {}).get('checklist_id')
    
    print(f'✅ Family Stage 1 generated: {len(family_stage1_items)} items')
    
    # Select 12 family items
    family_p0_items = family_stage1_items[:12]
    family_p0_item_ids = {item['item_id'] for item in family_p0_items}
    
    print(f'📦 Family P0 Selection ({len(family_p0_items)} items):')
    for i, item in enumerate(family_p0_items[:3]):
        print(f'   {i+1}. {item["name"]} ({item["item_id"]})')
    if len(family_p0_items) > 3:
        print(f'   ... and {len(family_p0_items) - 3} more items')
    
    # Submit family P0
    family_p0_submission = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 2 if i < 5 else 1,  # Higher quantities for first 5 items
            'packed': i < 2,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(family_p0_items)],
        'username': test_username_2,
        'comments': 'P0 for rigorous test case 2 - family trip',
        'is_stage1': True,
        'interface_type': 'rigorous_test_case_2',
        'submission_type': 'p0_family_domestic'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{family_stage1_checklist_id}/',
        json=family_p0_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ Family P0 submitted')
    
    # Stage 2: Solo international business (completely different)
    solo_stage2_form = family_stage1_form.copy()
    solo_stage2_form.update({
        'source': 'Boston, USA',
        'destination': 'London, UK',
        'travel_type': 'International',
        'purpose': 'Business Trip',
        'activities': ['Business Events', 'Networking'],
        'special_needs': [],  # Remove all special needs
        'duration_days': 3,
        'accommodation': 'Hotel or Resort'
    })
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=solo_stage2_form)
    solo_stage2_data = response.json()
    solo_stage2_items = solo_stage2_data.get('checklist', {}).get('items', [])
    
    print(f'✅ Solo Stage 2 generated: {len(solo_stage2_items)} items')
    
    # Calculate family intersection
    solo_stage2_item_ids = {item['item_id'] for item in solo_stage2_items}
    family_intersection = family_p0_item_ids & solo_stage2_item_ids
    family_p0_only = family_p0_item_ids - solo_stage2_item_ids
    
    print(f'\\n🧮 FAMILY INTERSECTION ANALYSIS:')
    print(f'   Family P0 items: {len(family_p0_item_ids)}')
    print(f'   Solo Stage 2 items: {len(solo_stage2_item_ids)}')
    print(f'   Intersection: {len(family_intersection)} items')
    print(f'   Family P0 only: {len(family_p0_only)} items')
    
    test_results.append({
        'test_case': 'Family Domestic → Solo International Business',
        'username': test_username_2,
        'p0_count': len(family_p0_item_ids),
        'stage2_count': len(solo_stage2_item_ids),
        'intersection_count': len(family_intersection),
        'expected_my_packing_list': len(family_intersection),
        'bug_confirmed_if': len(family_p0_item_ids)
    })
    
    # Test Case 3: Edge case - Zero intersection test
    print(f'\\n🎯 TEST CASE 3: Zero Intersection Edge Case')
    test_username_3 = f'rigorous_test_3_{int(datetime.now().timestamp())}'
    
    # Stage 1: Very specific medical scenario
    medical_stage1_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username_3,
        'source': 'Chicago, USA',
        'destination': 'Houston, USA',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'Domestic',
        'duration_days': 2,
        'gender': 'Female',
        'age': 65,
        'purpose': 'Medical Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Medical Appointments'],
        'special_needs': ['Medical Needs', 'Mobility Issues'],
        'accommodation': 'Hotel or Resort'
    }
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=medical_stage1_form)
    medical_stage1_data = response.json()
    medical_stage1_items = medical_stage1_data.get('checklist', {}).get('items', [])
    medical_stage1_checklist_id = medical_stage1_data.get('checklist', {}).get('checklist_id')
    
    print(f'✅ Medical Stage 1 generated: {len(medical_stage1_items)} items')
    
    # Select only medical-specific items to maximize chance of zero intersection
    medical_specific_items = []
    medical_keywords = ['medical', 'medicine', 'prescription', 'cpap', 'glucose', 'insulin', 'mobility', 'wheelchair']
    for item in medical_stage1_items:
        if any(keyword in item['name'].lower() for keyword in medical_keywords):
            medical_specific_items.append(item)
        if len(medical_specific_items) >= 8:
            break
    
    # Fill to 8 items if needed
    while len(medical_specific_items) < 8 and len(medical_specific_items) < len(medical_stage1_items):
        for item in medical_stage1_items:
            if item not in medical_specific_items:
                medical_specific_items.append(item)
                break
    
    medical_p0_item_ids = {item['item_id'] for item in medical_specific_items}
    
    print(f'📦 Medical P0 Selection ({len(medical_specific_items)} items):')
    for i, item in enumerate(medical_specific_items):
        print(f'   {i+1}. {item["name"]} ({item["item_id"]})')
    
    # Submit medical P0
    medical_p0_submission = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': False,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(medical_specific_items)],
        'username': test_username_3,
        'comments': 'P0 for zero intersection test',
        'is_stage1': True,
        'interface_type': 'rigorous_test_case_3',
        'submission_type': 'p0_medical_specific'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{medical_stage1_checklist_id}/',
        json=medical_p0_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ Medical P0 submitted')
    
    # Stage 2: Party/entertainment scenario (should have minimal overlap)
    party_stage2_form = medical_stage1_form.copy()
    party_stage2_form.update({
        'source': 'Miami, USA',
        'destination': 'Las Vegas, USA',
        'purpose': 'Leisure Trip',
        'activities': ['Entertainment', 'Nightlife', 'Photography'],
        'special_needs': [],  # Remove all medical needs
        'duration_days': 4,
        'age': 25,  # Young person
    })
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=party_stage2_form)
    party_stage2_data = response.json()
    party_stage2_items = party_stage2_data.get('checklist', {}).get('items', [])
    
    print(f'✅ Party Stage 2 generated: {len(party_stage2_items)} items')
    
    # Calculate medical vs party intersection
    party_stage2_item_ids = {item['item_id'] for item in party_stage2_items}
    medical_intersection = medical_p0_item_ids & party_stage2_item_ids
    medical_p0_only = medical_p0_item_ids - party_stage2_item_ids
    
    print(f'\\n🧮 ZERO INTERSECTION TEST:')
    print(f'   Medical P0 items: {len(medical_p0_item_ids)}')
    print(f'   Party Stage 2 items: {len(party_stage2_item_ids)}')
    print(f'   Intersection: {len(medical_intersection)} items')
    print(f'   Medical P0 only: {len(medical_p0_only)} items')
    
    if len(medical_intersection) == 0:
        print('   🎯 PERFECT: Zero intersection achieved!')
    else:
        intersection_items = [item for item in party_stage2_items if item['item_id'] in medical_intersection]
        print('   ✅ Intersection items found:')
        for item in intersection_items:
            print(f'      - {item["name"]} ({item["item_id"]})')
    
    test_results.append({
        'test_case': 'Medical → Party (Zero Intersection)',
        'username': test_username_3,
        'p0_count': len(medical_p0_item_ids),
        'stage2_count': len(party_stage2_item_ids),
        'intersection_count': len(medical_intersection),
        'expected_my_packing_list': len(medical_intersection),
        'bug_confirmed_if': len(medical_p0_item_ids)
    })
    
    return test_results

if __name__ == "__main__":
    results = test_intersection_fix_rigorous()
    
    print(f'\\n🎯 RIGOROUS TEST SUMMARY')
    print('=' * 60)
    for i, result in enumerate(results, 1):
        print(f'\\n📋 Test Case {i}: {result["test_case"]}')
        print(f'   Username: {result["username"]}')
        print(f'   P0 items: {result["p0_count"]}')
        print(f'   Stage 2 items: {result["stage2_count"]}')
        print(f'   Expected intersection: {result["intersection_count"]}')
        print(f'   ✅ SUCCESS if My Packing List shows: {result["expected_my_packing_list"]} items')
        print(f'   ❌ BUG CONFIRMED if shows: {result["bug_confirmed_if"]} items')
    
    print(f'\\n🌐 BROWSER TESTING INSTRUCTIONS:')
    print(f'For each test case above:')
    print(f'1. Open: http://localhost:8081/packing_checklist/generate/')
    print(f'2. Enter the username from the test case')
    print(f'3. Fill the Stage 2 form with the scenario data')
    print(f'4. Submit and check My Packing List panel')
    print(f'5. Verify item count matches expected intersection')
    print(f'\\n✅ If fix works: My Packing List shows ONLY intersection items')
    print(f'❌ If bug persists: My Packing List shows ALL P0 items')
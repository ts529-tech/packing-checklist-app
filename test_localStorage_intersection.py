#!/usr/bin/env python3
"""
Test to debug localStorage intersection logic by checking what's stored vs what should be shown
"""

import requests
import json
from datetime import datetime, timedelta

def test_localStorage_intersection():
    print('🔍 LOCALSTORAGE INTERSECTION DEBUG TEST')
    print('=' * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Get CSRF token
    response = session.get(f'{base_url}/packing_checklist/generate/')
    csrf_token = None
    for line in response.text.split('\n'):
        if 'csrfmiddlewaretoken' in line and 'value=' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break
    
    print('✅ Got CSRF token')
    
    # Clear any existing data first by using a unique username
    test_username = f'localStorage_debug_user_{int(datetime.now().timestamp())}'
    
    # Stage 1: Create P0 with very specific items
    print(f'\n1️⃣ Creating P0 with username: {test_username}')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=5)
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'Chicago, USA',
        'destination': 'Miami, USA',  # Domestic to reduce complexity
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'Domestic',
        'duration_days': 5,
        'gender': 'Male',
        'age': 30,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': ['Medical Needs'],
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate first checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    p0_data = response.json()
    p0_checklist = p0_data.get('checklist', {})
    p0_items = p0_checklist.get('items', [])
    p0_checklist_id = p0_checklist.get('checklist_id')
    
    print(f'✅ Generated P0 with {len(p0_items)} items')
    
    # Select 5 very specific items that we can track
    specific_p0_items = []
    target_items = ['DOC-ID', 'TRV-WALLET', 'ELE-PHONE-HANDSET', 'TRV-KEYS', 'CLO-UNDERWEAR']
    
    for target_id in target_items:
        for item in p0_items:
            if item['item_id'] == target_id:
                specific_p0_items.append(item)
                break
    
    print(f'📦 P0 selected items ({len(specific_p0_items)}):')
    for item in specific_p0_items:
        print(f'   - {item["name"]} ({item["item_id"]})')
    
    # Submit P0
    submission_data = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': False,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(specific_p0_items)],
        'username': test_username,
        'comments': 'P0 with specific trackable items',
        'is_stage1': True,
        'interface_type': 'localStorage_debug_test',
        'submission_type': 'p0_localStorage_debug'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{p0_checklist_id}/',
        json=submission_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ P0 submitted')
    
    # Stage 2: Generate very different scenario
    print(f'\n2️⃣ Generating different scenario...')
    
    # Change to completely different scenario
    form_data.update({
        'destination': 'Las Vegas, USA',  # Different domestic destination
        'purpose': 'Business Trip',       # Different purpose
        'activities': ['Business Events', 'Entertainment'],  # Different activities
        'special_needs': [],              # NO special needs
        'duration_days': 3                # Different duration
    })
    
    # Generate second checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    second_data = response.json()
    second_checklist = second_data.get('checklist', {})
    second_items = second_checklist.get('items', [])
    
    print(f'✅ Generated second checklist with {len(second_items)} items')
    
    # Calculate intersection manually
    p0_item_ids = {item['item_id'] for item in specific_p0_items}
    second_item_ids = {item['item_id'] for item in second_items}
    actual_intersection = p0_item_ids & second_item_ids
    
    print(f'\n🧮 MANUAL INTERSECTION CALCULATION:')
    print(f'   P0 item IDs: {sorted(list(p0_item_ids))}')
    print(f'   Second run total items: {len(second_item_ids)}')
    print(f'   Actual intersection: {sorted(list(actual_intersection))} ({len(actual_intersection)} items)')
    
    # Show what should appear in My Packing List
    if actual_intersection:
        intersection_items = [item for item in second_items if item['item_id'] in actual_intersection]
        print(f'\n✅ SHOULD appear in My Packing List:')
        for item in intersection_items:
            print(f'   ✅ {item["name"]} ({item["item_id"]})')
    else:
        print(f'\n❌ My Packing List should be EMPTY (no intersection)')
    
    # Show what should NOT appear
    p0_only = p0_item_ids - second_item_ids
    if p0_only:
        p0_only_items = [item for item in specific_p0_items if item['item_id'] in p0_only]
        print(f'\n❌ Should NOT appear in My Packing List:')
        for item in p0_only_items:
            print(f'   ❌ {item["name"]} ({item["item_id"]}) - P0 only')
    
    # Now check what localStorage logic would do
    print(f'\n💾 LOCALSTORAGE SIMULATION:')
    print(f'   Username: {test_username}')
    print(f'   P0 data would contain: {len(specific_p0_items)} items')
    print(f'   Intersection filter would find: {len(actual_intersection)} items')
    print(f'   Expected rightPanelItems length: {len(actual_intersection)}')
    
    return {
        'username': test_username,
        'p0_items': len(specific_p0_items),
        'intersection_items': len(actual_intersection),
        'expected_my_packing_list': len(actual_intersection)
    }

if __name__ == "__main__":
    result = test_localStorage_intersection()
    print(f'\n📋 LOCALSTORAGE INTERSECTION TEST SUMMARY:')
    print(f'✅ Username: {result["username"]}')
    print(f'✅ P0 items stored: {result["p0_items"]}')
    print(f'✅ Expected intersection: {result["intersection_items"]}')
    print(f'\\n💡 Now test in browser with this username to see if My Packing List shows {result["expected_my_packing_list"]} items')
    print(f'🔧 If it shows more than {result["expected_my_packing_list"]} items, the localStorage intersection logic has a bug')
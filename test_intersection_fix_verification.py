#!/usr/bin/env python3
"""
Verification test for the intersection fix
"""

import requests
import json
from datetime import datetime, timedelta

def test_intersection_fix():
    print('✅ INTERSECTION FIX VERIFICATION')
    print('=' * 50)
    print('Testing the fix for "My Packing List shows all P0 items instead of intersection"')
    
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
    
    # Create a new test user to avoid cached data
    username = f'fix_test_user_{int(datetime.now().timestamp())}'
    
    print(f'🆔 Test username: {username}')
    
    # Stage 1: Medical scenario (seed)
    print(f'\n🏥 Stage 1: Creating medical scenario seed...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    medical_form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': username,
        'source': 'Boston, USA',
        'destination': 'London, UK',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 7,
        'gender': 'Male',
        'age': 45,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': ['Medical Needs'],  # Key: Medical scenario
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate medical scenario
    response = session.post(f'{base_url}/packing_checklist/generate/', data=medical_form_data)
    medical_data = response.json()
    medical_checklist = medical_data.get('checklist', {})
    medical_items = medical_checklist.get('items', [])
    medical_checklist_id = medical_checklist.get('checklist_id')
    
    print(f'✅ Generated medical scenario: {len(medical_items)} items')
    
    # Select 7 items including medical ones
    selected_medical = medical_items[:7]
    medical_item_ids = {item['item_id'] for item in selected_medical}
    
    print(f'📦 Selected 7 medical scenario items:')
    for i, item in enumerate(selected_medical):
        print(f'   {i+1}. {item["name"]} ({item["item_id"]})')
    
    # Submit medical scenario
    medical_submission = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': False,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(selected_medical)],
        'username': username,
        'comments': 'Medical scenario seed for intersection test',
        'is_stage1': True,
        'interface_type': 'intersection_fix_test',
        'submission_type': 'medical_seed'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{medical_checklist_id}/',
        json=medical_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ Medical scenario submitted')
    
    # Stage 2: Pet scenario (different special needs)
    print(f'\n🐕 Stage 2: Creating pet scenario...')
    
    pet_form_data = medical_form_data.copy()
    pet_form_data.update({
        'special_needs': ['With Pet'],  # Key: Changed to pet scenario
        'activities': ['Business Events', 'Photography'],
        'duration_days': 5
    })
    
    # Generate pet scenario
    response = session.post(f'{base_url}/packing_checklist/generate/', data=pet_form_data)
    pet_data = response.json()
    pet_checklist = pet_data.get('checklist', {})
    pet_items = pet_checklist.get('items', [])
    
    print(f'✅ Generated pet scenario: {len(pet_items)} items')
    
    # Calculate intersection
    pet_item_ids = {item['item_id'] for item in pet_items}
    intersection = medical_item_ids & pet_item_ids
    medical_only = medical_item_ids - pet_item_ids
    
    print(f'\n🧮 INTERSECTION CALCULATION:')
    print(f'   Medical scenario items: {len(medical_item_ids)}')
    print(f'   Pet scenario items: {len(pet_item_ids)}')
    print(f'   Intersection: {len(intersection)} items')
    print(f'   Medical-only (should NOT appear): {len(medical_only)} items')
    
    # Show results
    if intersection:
        intersection_items = [item for item in pet_items if item['item_id'] in intersection]
        print(f'\n✅ SHOULD appear in My Packing List ({len(intersection)} items):')
        for item in intersection_items:
            print(f'   ✅ {item["name"]} ({item["item_id"]})')
    else:
        print(f'\n✅ My Packing List should be EMPTY (no intersection)')
    
    if medical_only:
        medical_only_items = [item for item in selected_medical if item['item_id'] in medical_only]
        print(f'\n❌ Should NOT appear in My Packing List ({len(medical_only)} items):')
        for item in medical_only_items:
            print(f'   ❌ {item["name"]} ({item["item_id"]}) - medical-only')
    
    print(f'\n🔧 TESTING INSTRUCTIONS:')
    print(f'1. Open browser: {base_url}/packing_checklist/generate/')
    print(f'2. Enter username: {username}')
    print(f'3. Fill form with pet scenario data (special_needs: With Pet)')
    print(f'4. Submit form')
    print(f'5. Check My Packing List panel')
    print(f'6. Expected: {len(intersection)} items in My Packing List')
    print(f'7. If showing {len(medical_item_ids)} items instead, fix failed')
    print(f'8. If showing {len(intersection)} items, fix succeeded! ✅')
    
    return {
        'username': username,
        'medical_count': len(medical_item_ids),
        'intersection_count': len(intersection),
        'expected_display': len(intersection)
    }

if __name__ == "__main__":
    result = test_intersection_fix()
    print(f'\n🎯 FIX VERIFICATION SUMMARY:')
    print(f'   Test username: {result["username"]}')
    print(f'   Medical scenario items: {result["medical_count"]}')
    print(f'   Expected intersection: {result["intersection_count"]}')
    print(f'   SUCCESS = My Packing List shows {result["expected_display"]} items')
    print(f'   FAILURE = My Packing List shows {result["medical_count"]} items')
    print(f'\\n💡 Test in browser with username: {result["username"]}')
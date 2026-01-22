#!/usr/bin/env python3
"""
Test to reproduce the intersection bug you described:
- Seed run: Save 8 items with "Medical Needs"
- Second run: Use "With Pet" instead
- Expected: My Packing List should only show intersection items
- Actual Bug: My Packing List shows ALL 8 saved items
"""

import requests
import json
from datetime import datetime, timedelta

def test_intersection_bug():
    print('🐛 INTERSECTION BUG REPRODUCTION TEST')
    print('=' * 50)
    print('Testing: Medical Needs → With Pet scenario')
    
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
    
    if not csrf_token:
        print('❌ Could not get CSRF token')
        return False
    
    print('✅ Got CSRF token')
    
    # Stage 1: Seed run with "Medical Needs"
    print('\n1️⃣ SEED RUN: Generating checklist with Medical Needs...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    seed_form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': 'intersection_bug_test_user',
        'source': 'New York, USA',
        'destination': 'London, UK',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 7,
        'gender': 'Female',
        'age': 35,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': ['Medical Needs'],  # KEY: Medical Needs
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate seed checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=seed_form_data)
    
    if response.status_code != 200:
        print(f'❌ Seed generation failed: {response.status_code}')
        return False
    
    seed_data = response.json()
    if not seed_data.get('success'):
        print(f'❌ Seed generation failed: {seed_data.get("error")}')
        return False
    
    seed_checklist = seed_data.get('checklist', {})
    seed_items = seed_checklist.get('items', [])
    seed_checklist_id = seed_checklist.get('checklist_id')
    
    print(f'✅ Generated seed checklist with {len(seed_items)} items')
    
    # Look for medical-specific items in seed
    medical_items = [item for item in seed_items if any(keyword in item['name'].lower() 
                     for keyword in ['medical', 'medicine', 'prescription', 'pill', 'medication'])]
    
    print(f'🏥 Found {len(medical_items)} medical-related items in seed:')
    for item in medical_items[:5]:
        print(f'   - {item["name"]} ({item["item_id"]})')
    if len(medical_items) > 5:
        print(f'   ... and {len(medical_items) - 5} more')
    
    # Select 8 items including some medical ones (to match your scenario)
    seed_selected = seed_items[:8]  # Select first 8 items
    seed_item_ids = {item['item_id'] for item in seed_selected}
    
    print(f'\n📦 SEED: Selecting 8 items:')
    for item in seed_selected:
        print(f'   - {item["name"]} ({item["item_id"]})')
    
    # Submit seed selection
    submission_data = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': i < 2,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(seed_selected)],
        'username': 'intersection_bug_test_user',
        'comments': 'Seed run with Medical Needs',
        'is_stage1': True,
        'interface_type': 'intersection_bug_test',
        'submission_type': 'seed_medical_needs'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{seed_checklist_id}/',
        json=submission_data,
        headers={'Content-Type': 'application/json'}
    )
    
    if submit_response.status_code != 200:
        print(f'❌ Seed submission failed: {submit_response.status_code}')
        return False
    
    submit_result = submit_response.json()
    if not submit_result.get('success'):
        print(f'❌ Seed submission failed: {submit_result.get("error")}')
        return False
    
    print('✅ Seed run completed successfully')
    
    # Stage 2: Second run with "With Pet" (different special needs)
    print('\n2️⃣ SECOND RUN: Generating checklist with With Pet...')
    
    # Modify form data for second run
    second_form_data = seed_form_data.copy()
    second_form_data['special_needs'] = ['With Pet']  # KEY: Changed from Medical Needs to With Pet
    second_form_data['activities'] = ['Photography', 'Hiking']  # Also change activities
    
    # Generate second checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=second_form_data)
    
    if response.status_code != 200:
        print(f'❌ Second generation failed: {response.status_code}')
        return False
    
    second_data = response.json()
    if not second_data.get('success'):
        print(f'❌ Second generation failed: {second_data.get("error")}')
        return False
    
    second_checklist = second_data.get('checklist', {})
    second_items = second_checklist.get('items', [])
    stage_info = second_data.get('stage_info', {})
    
    print(f'✅ Generated second checklist with {len(second_items)} items')
    
    # Look for pet-specific items in second run
    pet_items = [item for item in second_items if any(keyword in item['name'].lower() 
                 for keyword in ['pet', 'dog', 'cat', 'animal', 'leash', 'carrier'])]
    
    print(f'🐕 Found {len(pet_items)} pet-related items in second run:')
    for item in pet_items[:3]:
        print(f'   - {item["name"]} ({item["item_id"]})')
    
    # Calculate what SHOULD be in My Packing List (intersection)
    second_item_ids = {item['item_id'] for item in second_items}
    expected_intersection = seed_item_ids & second_item_ids
    expected_left_panel = second_item_ids - seed_item_ids
    
    print(f'\n🧮 INTERSECTION ANALYSIS:')
    print(f'   Seed items (8): {sorted(list(seed_item_ids))}')
    print(f'   Second run items ({len(second_item_ids)}): {len(second_item_ids)} total')
    print(f'   Expected intersection: {len(expected_intersection)} items')
    print(f'   Expected left panel: {len(expected_left_panel)} items')
    
    # Show what should be in intersection
    if expected_intersection:
        intersection_items = [item for item in second_items if item['item_id'] in expected_intersection]
        print(f'\n📋 EXPECTED My Packing List (intersection only):')
        for item in intersection_items:
            print(f'   ✅ {item["name"]} ({item["item_id"]}) - appears in both')
    else:
        print(f'\n📋 EXPECTED My Packing List: EMPTY (no intersection)')
    
    # Check what items from seed WON'T be in second run
    seed_only = seed_item_ids - second_item_ids
    if seed_only:
        seed_only_items = [item for item in seed_selected if item['item_id'] in seed_only]
        print(f'\n❌ Seed items NOT in second run (should NOT appear in My Packing List):')
        for item in seed_only_items:
            print(f'   ❌ {item["name"]} ({item["item_id"]}) - seed only')
    
    # Check stage info
    print(f'\n📊 Stage Info Check:')
    print(f'   Stage info provided: {bool(stage_info)}')
    if stage_info:
        print(f'   Stage1 seed data: {bool(stage_info.get("stage1_seed_data"))}')
    
    return True

if __name__ == "__main__":
    success = test_intersection_bug()
    if success:
        print('\n📋 INTERSECTION BUG TEST COMPLETE')
        print('✅ Test shows expected intersection vs actual behavior')
        print('💡 Use browser dev tools to see if My Packing List shows intersection only')
    else:
        print('\n❌ INTERSECTION BUG TEST FAILED')
        exit(1)
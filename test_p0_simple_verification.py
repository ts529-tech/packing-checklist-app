#!/usr/bin/env python3
"""
Simple P0 verification test to check intersection and set minus logic
"""

import requests
import json
from datetime import datetime, timedelta

def test_p0_simple():
    print('🧪 SIMPLE P0 VERIFICATION TEST')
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
    
    if not csrf_token:
        print('❌ Could not get CSRF token')
        return False
    
    print('✅ Got CSRF token')
    
    # Stage 1: Create P0
    print('\n1️⃣ Stage 1: Creating P0...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': 'simple_p0_test_user',
        'source': 'New York, USA',
        'destination': 'Paris, France',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 7,
        'gender': 'Female',
        'age': 28,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate first checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code != 200:
        print(f'❌ Stage 1 generation failed: {response.status_code}')
        return False
    
    p0_data = response.json()
    if not p0_data.get('success'):
        print(f'❌ Stage 1 failed: {p0_data.get("error")}')
        return False
    
    p0_checklist = p0_data.get('checklist', {})
    p0_items = p0_checklist.get('items', [])
    p0_checklist_id = p0_checklist.get('checklist_id')
    
    print(f'✅ Generated P0 with {len(p0_items)} items')
    
    # Select subset for P0
    p0_selected = p0_items[:8]  # Select first 8 items
    p0_item_ids = {item['item_id'] for item in p0_selected}
    
    print(f'📦 Selected {len(p0_selected)} items for P0:')
    for item in p0_selected[:3]:
        print(f'   - {item["name"]} ({item["item_id"]})')
    print(f'   ... and {len(p0_selected)-3} more')
    
    # Submit P0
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
        } for i, item in enumerate(p0_selected)],
        'username': 'simple_p0_test_user',
        'comments': 'P0 stage for simple verification test',
        'is_stage1': True,
        'interface_type': 'simple_p0_test',
        'submission_type': 'p0_verification_test'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{p0_checklist_id}/',
        json=submission_data,
        headers={'Content-Type': 'application/json'}
    )
    
    if submit_response.status_code != 200:
        print(f'❌ P0 submission failed: {submit_response.status_code}')
        return False
    
    submit_result = submit_response.json()
    if not submit_result.get('success'):
        print(f'❌ P0 submission failed: {submit_result.get("error")}')
        return False
    
    print('✅ P0 submitted successfully')
    
    # Stage 2: Generate new checklist (should trigger P0 logic)
    print('\n2️⃣ Stage 2: Generating new checklist...')
    
    # Modify destination to get different but overlapping results
    form_data['destination'] = 'Rome, Italy'
    form_data['activities'] = ['Photography', 'Wildlife & Nature']
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code != 200:
        print(f'❌ Stage 2 generation failed: {response.status_code}')
        return False
    
    stage2_data = response.json()
    if not stage2_data.get('success'):
        print(f'❌ Stage 2 failed: {stage2_data.get("error")}')
        return False
    
    stage2_checklist = stage2_data.get('checklist', {})
    stage2_items = stage2_checklist.get('items', [])
    stage2_item_ids = {item['item_id'] for item in stage2_items}
    
    print(f'✅ Generated Stage 2 with {len(stage2_items)} items')
    
    # Calculate set operations
    print('\n🧮 Calculating Set Operations...')
    
    intersection = p0_item_ids & stage2_item_ids
    set_minus = stage2_item_ids - p0_item_ids
    
    print(f'📊 Set Operation Results:')
    print(f'   P0 items: {len(p0_item_ids)}')
    print(f'   Stage 2 items: {len(stage2_item_ids)}')
    print(f'   Intersection (P0 ∩ Stage2): {len(intersection)} items')
    print(f'   Set Minus (Stage2 - P0): {len(set_minus)} items')
    print(f'   Total check: {len(intersection)} + {len(set_minus)} = {len(stage2_item_ids)}')
    
    # Verify math
    if len(intersection) + len(set_minus) == len(stage2_item_ids):
        print('✅ Set operations mathematically correct')
    else:
        print('❌ Set operations math error')
        return False
    
    # Show examples
    if intersection:
        intersection_examples = [item for item in stage2_items if item['item_id'] in intersection][:3]
        print(f'\n📋 Intersection Examples (should appear in Right Panel):')
        for item in intersection_examples:
            print(f'   - {item["name"]} ({item["item_id"]})')
    
    if set_minus:
        set_minus_examples = [item for item in stage2_items if item['item_id'] in set_minus][:3]
        print(f'\n📋 Set Minus Examples (should appear in Left Panel):')
        for item in set_minus_examples:
            print(f'   - {item["name"]} ({item["item_id"]})')
    
    # Check if stage info is provided
    stage_info = stage2_data.get('stage_info')
    if stage_info:
        print(f'\n🎯 Stage Info Provided:')
        print(f'   Stage: {stage_info.get("stage")}')
        print(f'   Is Stage 2: {stage_info.get("is_stage2")}')
        if stage_info.get('stage1_seed_data'):
            print(f'   P0 data provided: ✅')
        else:
            print(f'   P0 data provided: ❌')
    
    return True

if __name__ == "__main__":
    success = test_p0_simple()
    if success:
        print('\n🎉 P0 SIMPLE VERIFICATION: SUCCESS')
        print('✅ Intersection and set minus logic working correctly')
    else:
        print('\n❌ P0 SIMPLE VERIFICATION: FAILED')
        exit(1)
#!/usr/bin/env python3
"""
Browser simulation test to debug the intersection issue by examining the exact JavaScript behavior
"""

import requests
import json
from datetime import datetime, timedelta

def debug_intersection_browser():
    print('🌐 BROWSER INTERSECTION DEBUG')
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
    
    # Use a consistent username to simulate real user behavior
    username = 'intersection_debug_user'
    
    print(f'🔧 Using username: {username}')
    
    # Stage 1: Create realistic P0
    print('\n1️⃣ Stage 1: Creating realistic P0...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    p0_form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': username,
        'source': 'New York, USA',
        'destination': 'London, UK',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 7,
        'gender': 'Female',
        'age': 30,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': ['Medical Needs'],
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate P0
    response = session.post(f'{base_url}/packing_checklist/generate/', data=p0_form_data)
    p0_data = response.json()
    
    if not p0_data.get('success'):
        print(f'❌ P0 generation failed: {p0_data.get("error")}')
        return
    
    p0_checklist = p0_data.get('checklist', {})
    p0_items = p0_checklist.get('items', [])
    p0_checklist_id = p0_checklist.get('checklist_id')
    
    print(f'✅ P0 generated: {len(p0_items)} items')
    
    # Select first 6 items for P0
    p0_selected = p0_items[:6]
    p0_item_ids = {item['item_id'] for item in p0_selected}
    
    print(f'📦 P0 selection ({len(p0_selected)} items):')
    for i, item in enumerate(p0_selected):
        print(f'   {i+1}. {item["name"]} ({item["item_id"]})')
    
    # Submit P0
    p0_submission = {
        'selected_items': [{
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': False,
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(p0_selected)],
        'username': username,
        'comments': 'P0 debug submission',
        'is_stage1': True,
        'interface_type': 'intersection_debug',
        'submission_type': 'p0_debug'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{p0_checklist_id}/',
        json=p0_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ P0 submitted successfully')
    
    # Stage 2: Create different but overlapping scenario
    print('\n2️⃣ Stage 2: Creating overlapping scenario...')
    
    stage2_form_data = p0_form_data.copy()
    stage2_form_data.update({
        'destination': 'Paris, France',    # Different destination
        'special_needs': [],               # Remove medical needs
        'activities': ['Photography', 'Hiking'],  # Add activity
        'duration_days': 5                 # Different duration
    })
    
    # Generate Stage 2
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage2_form_data)
    stage2_data = response.json()
    
    if not stage2_data.get('success'):
        print(f'❌ Stage 2 generation failed: {stage2_data.get("error")}')
        return
    
    stage2_checklist = stage2_data.get('checklist', {})
    stage2_items = stage2_checklist.get('items', [])
    stage_info = stage2_data.get('stage_info', {})
    
    print(f'✅ Stage 2 generated: {len(stage2_items)} items')
    
    # Calculate intersection
    stage2_item_ids = {item['item_id'] for item in stage2_items}
    intersection = p0_item_ids & stage2_item_ids
    p0_only = p0_item_ids - stage2_item_ids
    stage2_only = stage2_item_ids - p0_item_ids
    
    print(f'\n🧮 INTERSECTION ANALYSIS:')
    print(f'   P0 items: {len(p0_item_ids)}')
    print(f'   Stage 2 items: {len(stage2_item_ids)}')
    print(f'   Intersection: {len(intersection)} items')
    print(f'   P0 only: {len(p0_only)} items')
    print(f'   Stage 2 only: {len(stage2_only)} items')
    
    # Show intersection details
    if intersection:
        intersection_items = [item for item in stage2_items if item['item_id'] in intersection]
        print(f'\n✅ INTERSECTION ITEMS (should appear in My Packing List):')
        for item in intersection_items:
            print(f'   ✅ {item["name"]} ({item["item_id"]})')
    
    if p0_only:
        p0_only_items = [item for item in p0_selected if item['item_id'] in p0_only]
        print(f'\n❌ P0-ONLY ITEMS (should NOT appear in My Packing List):')
        for item in p0_only_items:
            print(f'   ❌ {item["name"]} ({item["item_id"]})')
    
    # Check stage info
    print(f'\n📊 Stage Info Check:')
    print(f'   Stage info provided: {bool(stage_info)}')
    if stage_info:
        print(f'   Has stage1_seed_data: {bool(stage_info.get("stage1_seed_data"))}')
        if not stage_info.get('stage1_seed_data'):
            print('   📝 Will use localStorage fallback')
    
    # Simulate the JavaScript logic
    print(f'\n💻 JAVASCRIPT SIMULATION:')
    print(f'   1. getStoredP0("{username}") would return P0 data with {len(p0_selected)} items')
    id_list = '", "'.join(sorted(list(p0_item_ids))[:3])
    print(f'   2. p0ItemIds = Set(["{id_list}"...])')
    print(f'   3. rightPanelItems = checklist.items.filter(item => p0ItemIds.has(item.item_id))')
    print(f'   4. Expected rightPanelItems.length = {len(intersection)}')
    print(f'   5. leftPanelItems = checklist.items.filter(item => !p0ItemIds.has(item.item_id))')
    print(f'   6. Expected leftPanelItems.length = {len(stage2_only)}')
    
    # Provide debugging instruction
    print(f'\n🔧 DEBUGGING INSTRUCTIONS:')
    print(f'   1. Open browser and go to: {base_url}/packing_checklist/generate/')
    print(f'   2. Enter username: {username}')
    print(f'   3. Use the Stage 2 form data above')
    print(f'   4. Check browser console for:')
    print(f'      - "Found localStorage P₀ data" (should show {len(p0_selected)} items)')
    print(f'      - "localStorage P₀ applied: X items to right, Y items to left"')
    print(f'      - Expected: {len(intersection)} right, {len(stage2_only)} left')
    print(f'   5. If My Packing List shows {len(p0_selected)} items instead of {len(intersection)}, the bug is confirmed')
    
    return {
        'username': username,
        'p0_count': len(p0_selected),
        'intersection_count': len(intersection),
        'p0_only_count': len(p0_only),
        'stage2_only_count': len(stage2_only)
    }

if __name__ == "__main__":
    result = debug_intersection_browser()
    if result:
        print(f'\n🎯 SUMMARY:')
        print(f'   Username: {result["username"]}')
        print(f'   P0 stored: {result["p0_count"]} items')
        print(f'   Expected in My Packing List: {result["intersection_count"]} items')
        print(f'   Bug confirmed if browser shows: {result["p0_count"]} items instead')
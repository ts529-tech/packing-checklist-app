#!/usr/bin/env python3
"""
Debug the visual P0 display issue
"""

import requests
import json
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

def debug_visual_p0():
    print('🔍 DEBUG VISUAL P0 DISPLAY')
    print('=' * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Step 1: Check basic page load
    print('1️⃣ Testing basic page load...')
    response = session.get(f'{base_url}/packing_checklist/generate/')
    
    if response.status_code != 200:
        print(f'❌ Page load failed: {response.status_code}')
        return False
    
    print(f'✅ Page loaded successfully ({len(response.content)} bytes)')
    
    # Check for key elements
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Check for selectedItemsList
    selected_items_list = soup.find('div', {'id': 'selectedItemsList'})
    if selected_items_list:
        print('✅ selectedItemsList found in HTML')
    else:
        print('❌ selectedItemsList NOT found in HTML')
        # Look for alternatives
        potential_elements = soup.find_all('div', {'id': True})
        print('Available div IDs:', [elem.get('id') for elem in potential_elements if 'list' in elem.get('id', '').lower()])
        return False
    
    # Check for drag-and-drop structure
    drag_container = soup.find('div', {'class': 'drag-drop-container'})
    if drag_container:
        print('✅ Drag-drop container found')
    else:
        print('❌ Drag-drop container not found')
    
    # Get CSRF token
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    if not csrf_token:
        print('❌ CSRF token not found')
        return False
    
    csrf_value = csrf_token['value']
    print('✅ CSRF token extracted')
    
    # Step 2: Create P0 data
    print('\n2️⃣ Creating P0 submission...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=5)
    
    form_data = {
        'csrfmiddlewaretoken': csrf_value,
        'username': 'debug_visual_test_user',
        'source': 'Boston, USA',
        'destination': 'Paris, France',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 5,
        'gender': 'Male',
        'age': 32,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate checklist
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code != 200:
        print(f'❌ Checklist generation failed: {response.status_code}')
        return False
    
    checklist_data = response.json()
    if not checklist_data.get('success'):
        print(f'❌ Checklist generation failed: {checklist_data.get("error")}')
        return False
    
    checklist = checklist_data.get('checklist', {})
    items = checklist.get('items', [])
    checklist_id = checklist.get('checklist_id')
    
    print(f'✅ Generated checklist with {len(items)} items')
    
    # Select specific items for P0
    p0_items = [
        {'item_id': 'DOC-PASSPORT', 'name': 'Passport'},
        {'item_id': 'TRV-WALLET', 'name': 'Wallet'},
        {'item_id': 'ELE-PHONE-HANDSET', 'name': 'Phone'},
    ]
    
    # Find these items in the generated list
    actual_p0_items = []
    for target_item in p0_items:
        for generated_item in items:
            if generated_item['item_id'] == target_item['item_id']:
                actual_p0_items.append(generated_item)
                break
    
    print(f'📦 Found {len(actual_p0_items)} target items in checklist:')
    for item in actual_p0_items:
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
            'packed': i == 0,  # Pack first item
            'reasons': item.get('reasons', [])
        } for i, item in enumerate(actual_p0_items)],
        'username': 'debug_visual_test_user',
        'comments': 'Debug visual P0 test',
        'is_stage1': True,
        'interface_type': 'debug_visual_test',
        'submission_type': 'p0_visual_debug'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{checklist_id}/',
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
    
    # Step 3: Generate new checklist (Stage 2)
    print('\n3️⃣ Generating Stage 2 checklist...')
    
    # Modify for Stage 2
    form_data['destination'] = 'Rome, Italy'
    form_data['activities'] = ['Business Events', 'Photography']
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code != 200:
        print(f'❌ Stage 2 generation failed: {response.status_code}')
        return False
    
    stage2_data = response.json()
    if not stage2_data.get('success'):
        print(f'❌ Stage 2 generation failed: {stage2_data.get("error")}')
        return False
    
    stage2_checklist = stage2_data.get('checklist', {})
    stage2_items = stage2_checklist.get('items', [])
    stage_info = stage2_data.get('stage_info', {})
    
    print(f'✅ Generated Stage 2 with {len(stage2_items)} items')
    
    # Check stage info
    print(f'\n📊 Stage Info Analysis:')
    print(f'   Stage info provided: {bool(stage_info)}')
    if stage_info:
        print(f'   Stage: {stage_info.get("stage")}')
        print(f'   Is Stage 2: {stage_info.get("is_stage2")}')
        print(f'   P0 data provided: {bool(stage_info.get("stage1_seed_data"))}')
        
        if stage_info.get('stage1_seed_data'):
            p0_data = stage_info['stage1_seed_data']
            p0_selected = p0_data.get('selected_items', [])
            print(f'   P0 items in stage_info: {len(p0_selected)}')
            
            # Check intersection
            p0_item_ids = {item['item_id'] for item in p0_selected}
            stage2_item_ids = {item['item_id'] for item in stage2_items}
            intersection = p0_item_ids & stage2_item_ids
            
            print(f'   Expected intersection: {len(intersection)} items')
            print(f'   Intersection items: {list(intersection)}')
            
            return True
        else:
            print('   ❌ No P0 data in stage_info')
            return False
    else:
        print('   ❌ No stage_info provided')
        return False
    
    return True

if __name__ == "__main__":
    success = debug_visual_p0()
    if success:
        print('\n🎉 DEBUG VISUAL P0: SUCCESS')
        print('✅ P0 data flow working correctly')
    else:
        print('\n❌ DEBUG VISUAL P0: FAILED')
        print('💡 Check server logs and frontend JavaScript')
        exit(1)
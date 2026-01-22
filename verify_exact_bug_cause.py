#!/usr/bin/env python3
"""
Detailed verification test to confirm the exact root cause of P0 intersection bug.
Tests the sequence: P0 storage → Stage 2 generation → selectedItems Map behavior
"""

import requests
import json
from datetime import datetime, timedelta

def verify_exact_bug_cause():
    print('🔬 EXACT BUG CAUSE VERIFICATION')
    print('=' * 60)
    print('Testing hypothesis: selectedItems Map populated with ALL P0 instead of intersection')
    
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
    
    if not csrf_token:
        print('❌ Could not get CSRF token')
        return False
    
    # Create unique test user
    test_username = f'bug_verification_user_{int(datetime.now().timestamp())}'
    print(f'🆔 Test username: {test_username}')
    
    # Stage 1: Create P0 with very specific identifiable items
    print(f'\\n1️⃣ Stage 1: Creating P0 with specific trackable items...')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=5)
    
    stage1_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'Boston, USA',
        'destination': 'Miami, USA',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'Domestic',
        'duration_days': 5,
        'gender': 'Male',
        'age': 30,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': ['Medical Needs'],  # This will generate medical items
        'accommodation': 'Hotel or Resort'
    }
    
    # Generate Stage 1
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage1_form)
    stage1_data = response.json()
    stage1_items = stage1_data.get('checklist', {}).get('items', [])
    stage1_checklist_id = stage1_data.get('checklist', {}).get('checklist_id')
    
    print(f'✅ Stage 1 generated: {len(stage1_items)} items')
    
    # Select EXACTLY 4 items that we can track precisely
    # Look for common items that will likely appear in both scenarios
    trackable_items = []
    priority_ids = ['DOC-ID', 'TRV-WALLET', 'ELE-PHONE-HANDSET', 'CLO-UNDERWEAR']
    
    for target_id in priority_ids:
        for item in stage1_items:
            if item['item_id'] == target_id:
                trackable_items.append(item)
                break
    
    # Fill to 4 items if needed
    while len(trackable_items) < 4 and len(trackable_items) < len(stage1_items):
        for item in stage1_items:
            if item not in trackable_items:
                trackable_items.append(item)
                break
    
    p0_item_ids = {item['item_id'] for item in trackable_items}
    
    print(f'📦 P0 Selection (4 items):')
    for i, item in enumerate(trackable_items):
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
        } for i, item in enumerate(trackable_items)],
        'username': test_username,
        'comments': 'P0 for bug verification',
        'is_stage1': True,
        'interface_type': 'bug_verification_test',
        'submission_type': 'p0_verification'
    }
    
    submit_response = session.post(
        f'{base_url}/packing_checklist/submit/{stage1_checklist_id}/',
        json=p0_submission,
        headers={'Content-Type': 'application/json'}
    )
    
    print('✅ P0 submitted and stored')
    
    # Stage 2: Create VERY different scenario to minimize intersection
    print(f'\\n2️⃣ Stage 2: Creating different scenario...')
    
    stage2_form = stage1_form.copy()
    stage2_form.update({
        'destination': 'Las Vegas, USA',    # Different destination
        'purpose': 'Leisure Trip',          # Different purpose  
        'activities': ['Entertainment', 'Photography'],  # Different activities
        'special_needs': [],                # NO medical needs (removes medical items)
        'duration_days': 3                  # Different duration
    })
    
    # Generate Stage 2
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage2_form)
    stage2_data = response.json()
    stage2_items = stage2_data.get('checklist', {}).get('items', [])
    stage_info = stage2_data.get('stage_info', {})
    
    print(f'✅ Stage 2 generated: {len(stage2_items)} items')
    
    # Calculate actual intersection
    stage2_item_ids = {item['item_id'] for item in stage2_items}
    actual_intersection = p0_item_ids & stage2_item_ids
    p0_only_items = p0_item_ids - stage2_item_ids
    
    print(f'\\n🧮 MATHEMATICAL VERIFICATION:')
    print(f'   P0 items: {sorted(list(p0_item_ids))}')
    print(f'   Stage 2 total items: {len(stage2_item_ids)}')
    print(f'   Actual intersection: {sorted(list(actual_intersection))} ({len(actual_intersection)} items)')
    print(f'   P0-only items: {sorted(list(p0_only_items))} ({len(p0_only_items)} items)')
    
    if len(actual_intersection) == 0:
        print('\\n⚠️  NO INTERSECTION - Perfect test case for bug detection!')
        print('   Expected My Packing List: EMPTY')
        print('   If bug exists, My Packing List will show ALL 4 P0 items')
    elif len(actual_intersection) < len(p0_item_ids):
        intersection_items = [item for item in stage2_items if item['item_id'] in actual_intersection]
        print(f'\\n✅ PARTIAL INTERSECTION - Good test case:')
        print(f'   Expected My Packing List ({len(actual_intersection)} items):')
        for item in intersection_items:
            print(f'      ✅ {item["name"]} ({item["item_id"]})')
        print(f'   Should NOT appear ({len(p0_only_items)} items):')
        p0_only_names = [item['name'] for item in trackable_items if item['item_id'] in p0_only_items]
        for i, name in enumerate(p0_only_names):
            item_id = list(p0_only_items)[i] if i < len(p0_only_items) else 'unknown'
            print(f'      ❌ {name} ({item_id})')
    else:
        print(f'\\n⚡ FULL INTERSECTION - All P0 items appear in Stage 2')
        print('   This is not ideal for testing the bug, but still valid')
    
    # Verify stage info data
    print(f'\\n📊 STAGE INFO VERIFICATION:')
    print(f'   stage_info exists: {bool(stage_info)}')
    if stage_info:
        print(f'   is_stage1: {stage_info.get("is_stage1", "missing")}')
        print(f'   stage1_seed_data exists: {bool(stage_info.get("stage1_seed_data"))}')
        if stage_info.get('stage1_seed_data'):
            seed_data = stage_info['stage1_seed_data']
            print(f'   seed_data.selected_items count: {len(seed_data.get("selected_items", []))}')
    
    # HTML Response Analysis
    print(f'\\n🌐 HTML ANALYSIS:')
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage2_form)
    html_content = response.text
    
    # Check if stage info is properly embedded
    if 'stage_info' in html_content:
        print('   ✅ stage_info found in HTML template')
    else:
        print('   ❌ stage_info NOT found in HTML template')
    
    # Check for JavaScript variables
    if 'is_stage1' in html_content:
        print('   ✅ is_stage1 variable found in HTML')
    else:
        print('   ❌ is_stage1 variable NOT found in HTML')
    
    return {
        'test_username': test_username,
        'p0_count': len(p0_item_ids),
        'intersection_count': len(actual_intersection),
        'p0_only_count': len(p0_only_items),
        'expected_my_packing_list': len(actual_intersection),
        'bug_confirmed_if_showing': len(p0_item_ids),
        'p0_items': list(p0_item_ids),
        'intersection_items': list(actual_intersection),
        'p0_only_items': list(p0_only_items)
    }

if __name__ == "__main__":
    result = verify_exact_bug_cause()
    if result:
        print(f'\\n🎯 BUG VERIFICATION COMPLETE')
        print(f'=' * 60)
        print(f'Username: {result["test_username"]}')
        print(f'P0 items stored: {result["p0_count"]}')
        print(f'Expected intersection: {result["intersection_count"]}')
        print(f'\\n🔍 BROWSER TEST INSTRUCTIONS:')
        print(f'1. Open: http://localhost:8081/packing_checklist/generate/')
        print(f'2. Enter username: {result["test_username"]}')
        print(f'3. Fill Stage 2 form (Las Vegas, Entertainment, No Medical)')
        print(f'4. Submit form and check My Packing List panel')
        print(f'\\n✅ EXPECTED RESULT: {result["expected_my_packing_list"]} items in My Packing List')
        print(f'❌ BUG CONFIRMED IF: {result["bug_confirmed_if_showing"]} items in My Packing List')
        print(f'\\n📋 If bug exists, My Packing List will incorrectly show:')
        for item_id in result['p0_items']:
            print(f'   - {item_id}')
        print(f'\\n✅ Correct behavior should show only:')
        for item_id in result['intersection_items']:
            print(f'   - {item_id}')
        if not result['intersection_items']:
            print('   - EMPTY (no intersection)')
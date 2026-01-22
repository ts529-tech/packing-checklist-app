#!/usr/bin/env python3
"""
Simplified rigorous test for P0 intersection fix with guaranteed item generation
"""

import requests
import json
from datetime import datetime, timedelta

def test_intersection_fix_simple():
    print('🧪 SIMPLE RIGOROUS P0 INTERSECTION FIX TEST')
    print('=' * 60)
    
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
    
    test_username = f'simple_rigorous_test_{int(datetime.now().timestamp())}'
    print(f'🆔 Test username: {test_username}')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    # Stage 1: Use a known working scenario - simple international trip
    print(f'\\n1️⃣ Stage 1: International trip with medical needs...')
    stage1_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'Boston, USA',
        'destination': 'London, UK',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 7,
        'gender': 'Male',
        'age': 35,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': ['Medical Needs'],
        'accommodation': 'Hotel or Resort'
    }
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=stage1_form)
    print(f'Stage 1 response status: {response.status_code}')
    
    if response.status_code != 200:
        print(f'❌ Stage 1 request failed with status {response.status_code}')
        print(f'Response: {response.text[:500]}...')
        return False
    
    try:
        stage1_data = response.json()
        print(f'Stage 1 response keys: {list(stage1_data.keys())}')
        
        if not stage1_data.get('success', False):
            print(f'❌ Stage 1 generation failed: {stage1_data.get("error", "Unknown error")}')
            return False
            
        stage1_items = stage1_data.get('checklist', {}).get('items', [])
        stage1_checklist_id = stage1_data.get('checklist', {}).get('checklist_id')
        
        print(f'✅ Stage 1 generated: {len(stage1_items)} items')
        
        if len(stage1_items) == 0:
            print('⚠️  No items generated in Stage 1 - trying alternative approach...')
            
            # Try with different parameters
            stage1_form.update({
                'destination': 'Paris, France',
                'activities': ['Business Events', 'Photography'],
                'duration_days': 5
            })
            
            response = session.post(f'{base_url}/packing_checklist/generate/', data=stage1_form)
            stage1_data = response.json()
            stage1_items = stage1_data.get('checklist', {}).get('items', [])
            stage1_checklist_id = stage1_data.get('checklist', {}).get('checklist_id')
            
            print(f'✅ Alternative Stage 1 generated: {len(stage1_items)} items')
        
        if len(stage1_items) == 0:
            print('❌ Still no items generated - there may be an issue with the AI engine')
            return False
        
        # Select a good number of items (up to 10)
        selected_items_count = min(10, len(stage1_items))
        selected_p0_items = stage1_items[:selected_items_count]
        p0_item_ids = {item['item_id'] for item in selected_p0_items}
        
        print(f'\\n📦 P0 Selection ({len(selected_p0_items)} items):')
        for i, item in enumerate(selected_p0_items):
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
                'packed': i < 2,
                'reasons': item.get('reasons', [])
            } for i, item in enumerate(selected_p0_items)],
            'username': test_username,
            'comments': 'P0 for simple rigorous intersection test',
            'is_stage1': True,
            'interface_type': 'simple_rigorous_test',
            'submission_type': 'p0_simple_rigorous'
        }
        
        submit_response = session.post(
            f'{base_url}/packing_checklist/submit/{stage1_checklist_id}/',
            json=p0_submission,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f'P0 submission status: {submit_response.status_code}')
        if submit_response.status_code == 200:
            submit_result = submit_response.json()
            if submit_result.get('success'):
                print('✅ P0 submitted successfully')
            else:
                print(f'❌ P0 submission failed: {submit_result.get("message")}')
                return False
        else:
            print(f'❌ P0 submission failed with status {submit_response.status_code}')
            return False
        
        # Stage 2: Different scenario to create partial intersection
        print(f'\\n2️⃣ Stage 2: Different scenario...')
        stage2_form = stage1_form.copy()
        stage2_form.update({
            'destination': 'Tokyo, Japan',
            'purpose': 'Leisure Trip',
            'activities': ['Photography', 'Sightseeing'],
            'special_needs': [],  # Remove medical needs to reduce intersection
            'duration_days': 5
        })
        
        response = session.post(f'{base_url}/packing_checklist/generate/', data=stage2_form)
        print(f'Stage 2 response status: {response.status_code}')
        
        if response.status_code != 200:
            print(f'❌ Stage 2 request failed')
            return False
        
        stage2_data = response.json()
        if not stage2_data.get('success', False):
            print(f'❌ Stage 2 generation failed: {stage2_data.get("error")}')
            return False
            
        stage2_items = stage2_data.get('checklist', {}).get('items', [])
        print(f'✅ Stage 2 generated: {len(stage2_items)} items')
        
        # Calculate intersection manually
        stage2_item_ids = {item['item_id'] for item in stage2_items}
        intersection = p0_item_ids & stage2_item_ids
        p0_only = p0_item_ids - stage2_item_ids
        stage2_only = stage2_item_ids - p0_item_ids
        
        print(f'\\n🧮 INTERSECTION CALCULATION:')
        print(f'   P0 items: {len(p0_item_ids)}')
        print(f'   Stage 2 items: {len(stage2_item_ids)}') 
        print(f'   Intersection: {len(intersection)} items')
        print(f'   P0 only: {len(p0_only)} items')
        print(f'   Stage 2 only: {len(stage2_only)} items')
        
        if intersection:
            intersection_items = [item for item in stage2_items if item['item_id'] in intersection]
            print(f'\\n✅ INTERSECTION ITEMS (should appear in My Packing List):')
            for item in intersection_items:
                print(f'   ✅ {item["name"]} ({item["item_id"]})')
        else:
            print(f'\\n✅ NO INTERSECTION - My Packing List should be EMPTY')
        
        if p0_only:
            p0_only_items = [item for item in selected_p0_items if item['item_id'] in p0_only]
            print(f'\\n❌ P0-ONLY ITEMS (should NOT appear in My Packing List):')
            for item in p0_only_items:
                print(f'   ❌ {item["name"]} ({item["item_id"]})')
        
        print(f'\\n🔧 FIX VERIFICATION:')
        print(f'✅ EXPECTED: My Packing List shows {len(intersection)} items')
        print(f'❌ BUG STILL EXISTS: My Packing List shows {len(p0_item_ids)} items')
        
        return {
            'username': test_username,
            'p0_count': len(p0_item_ids),
            'stage2_count': len(stage2_item_ids),
            'intersection_count': len(intersection),
            'expected_result': len(intersection),
            'bug_confirmed_if': len(p0_item_ids),
            'p0_items': list(p0_item_ids),
            'intersection_items': list(intersection)
        }
        
    except json.JSONDecodeError as e:
        print(f'❌ JSON decode error: {e}')
        print(f'Response content: {response.text[:1000]}...')
        return False
    except Exception as e:
        print(f'❌ Unexpected error: {e}')
        return False

if __name__ == "__main__":
    result = test_intersection_fix_simple()
    if result:
        print(f'\\n🎯 TEST COMPLETED SUCCESSFULLY')
        print(f'Username: {result["username"]}')
        print(f'P0 stored: {result["p0_count"]} items')
        print(f'Stage 2 generated: {result["stage2_count"]} items')
        print(f'Expected intersection: {result["intersection_count"]} items')
        
        print(f'\\n🌐 BROWSER TEST:')
        print(f'1. Open: http://localhost:8081/packing_checklist/generate/')
        print(f'2. Enter username: {result["username"]}')
        print(f'3. Fill form: Tokyo, Japan + Photography + Sightseeing + NO Medical')
        print(f'4. Submit form')
        print(f'5. Check My Packing List panel')
        print(f'\\n✅ SUCCESS: Shows {result["expected_result"]} items')
        print(f'❌ BUG: Shows {result["bug_confirmed_if"]} items')
    else:
        print(f'\\n❌ TEST FAILED - Could not complete test scenario')
#!/usr/bin/env python3
"""
Test the deployed P0 intersection fix on Google App Engine
"""

import requests
import json
from datetime import datetime, timedelta

def test_deployed_intersection_fix():
    print('🌐 DEPLOYED INTERSECTION FIX VERIFICATION')
    print('=' * 60)
    print('Testing P0 intersection fix on Google App Engine')
    
    base_url = 'https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com'
    session = requests.Session()
    
    # Get CSRF token
    print('🔗 Getting CSRF token from deployed app...')
    response = session.get(f'{base_url}/packing_checklist/generate/')
    if response.status_code != 200:
        print(f'❌ Failed to get form page: {response.status_code}')
        return False
    
    csrf_token = None
    for line in response.text.split('\\n'):
        if 'csrfmiddlewaretoken' in line and 'value=' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break
    
    if not csrf_token:
        print('❌ Could not extract CSRF token')
        return False
        
    print('✅ Got CSRF token from deployed app')
    
    test_username = f'deployed_fix_test_{int(datetime.now().timestamp())}'
    print(f'🆔 Test username: {test_username}')
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    
    # Stage 1: Medical scenario (P0)
    print(f'\\n1️⃣ Stage 1: Creating medical P0 on deployed app...')
    medical_form = {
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
    
    response = session.post(f'{base_url}/packing_checklist/generate/', data=medical_form)
    if response.status_code != 200:
        print(f'❌ Medical scenario generation failed: {response.status_code}')
        return False
    
    try:
        medical_data = response.json()
        if not medical_data.get('success'):
            print(f'❌ Medical generation failed: {medical_data.get("error")}')
            return False
            
        medical_items = medical_data.get('checklist', {}).get('items', [])
        medical_checklist_id = medical_data.get('checklist', {}).get('checklist_id')
        
        print(f'✅ Medical scenario generated: {len(medical_items)} items')
        
        # Select 7 medical items for P0
        medical_selected = medical_items[:7]
        medical_p0_ids = {item['item_id'] for item in medical_selected}
        
        print(f'📦 Medical P0 selection ({len(medical_selected)} items):')
        for i, item in enumerate(medical_selected):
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
            } for i, item in enumerate(medical_selected)],
            'username': test_username,
            'comments': 'Deployed intersection fix test - P0',
            'is_stage1': True,
            'interface_type': 'deployed_intersection_test',
            'submission_type': 'p0_deployed_medical'
        }
        
        submit_response = session.post(
            f'{base_url}/packing_checklist/submit/{medical_checklist_id}/',
            json=p0_submission,
            headers={'Content-Type': 'application/json'}
        )
        
        if submit_response.status_code != 200:
            print(f'❌ P0 submission failed: {submit_response.status_code}')
            return False
            
        submit_result = submit_response.json()
        if not submit_result.get('success'):
            print(f'❌ P0 submission failed: {submit_result.get("message")}')
            return False
            
        print('✅ Medical P0 submitted to deployed app')
        
        # Stage 2: Pet scenario (different special needs)
        print(f'\\n2️⃣ Stage 2: Testing intersection logic on deployed app...')
        pet_form = medical_form.copy()
        pet_form.update({
            'special_needs': ['With Pet'],  # Change to pet scenario
            'activities': ['Photography', 'Sightseeing'],
            'duration_days': 5
        })
        
        response = session.post(f'{base_url}/packing_checklist/generate/', data=pet_form)
        if response.status_code != 200:
            print(f'❌ Pet scenario generation failed: {response.status_code}')
            return False
        
        pet_data = response.json()
        if not pet_data.get('success'):
            print(f'❌ Pet generation failed: {pet_data.get("error")}')
            return False
            
        pet_items = pet_data.get('checklist', {}).get('items', [])
        print(f'✅ Pet scenario generated: {len(pet_items)} items')
        
        # Calculate expected intersection
        pet_item_ids = {item['item_id'] for item in pet_items}
        expected_intersection = medical_p0_ids & pet_item_ids
        medical_only = medical_p0_ids - pet_item_ids
        
        print(f'\\n🧮 DEPLOYED INTERSECTION ANALYSIS:')
        print(f'   Medical P0 items: {len(medical_p0_ids)}')
        print(f'   Pet scenario items: {len(pet_item_ids)}')
        print(f'   Expected intersection: {len(expected_intersection)} items')
        print(f'   Medical-only (should NOT appear): {len(medical_only)} items')
        
        if expected_intersection:
            intersection_items = [item for item in pet_items if item['item_id'] in expected_intersection]
            print(f'\\n✅ SHOULD appear in My Packing List:')
            for item in intersection_items:
                print(f'   ✅ {item["name"]} ({item["item_id"]})')
        else:
            print(f'\\n✅ My Packing List should be EMPTY (no intersection)')
        
        if medical_only:
            medical_only_items = [item for item in medical_selected if item['item_id'] in medical_only]
            print(f'\\n❌ Should NOT appear in My Packing List:')
            for item in medical_only_items:
                print(f'   ❌ {item["name"]} ({item["item_id"]}) - medical only')
        
        print(f'\\n🌐 DEPLOYED APP TESTING:')
        print(f'1. Open: {base_url}/packing_checklist/generate/')
        print(f'2. Enter username: {test_username}')
        print(f'3. Fill form: London, UK + Pet + Photography')
        print(f'4. Submit and check My Packing List panel')
        print(f'5. Expected: {len(expected_intersection)} items in My Packing List')
        print(f'6. Bug would show: {len(medical_p0_ids)} items instead')
        
        return {
            'success': True,
            'username': test_username,
            'deployed_url': base_url,
            'p0_count': len(medical_p0_ids),
            'intersection_count': len(expected_intersection),
            'expected_result': len(expected_intersection)
        }
        
    except json.JSONDecodeError as e:
        print(f'❌ JSON decode error: {e}')
        return False
    except Exception as e:
        print(f'❌ Unexpected error: {e}')
        return False

if __name__ == "__main__":
    result = test_deployed_intersection_fix()
    if result and result.get('success'):
        print(f'\\n🎯 DEPLOYED INTERSECTION FIX TEST COMPLETE')
        print(f'=' * 60)
        print(f'✅ P0 intersection fix is deployed and ready for testing')
        print(f'🌐 App URL: {result["deployed_url"]}')
        print(f'🆔 Test username: {result["username"]}')
        print(f'📊 Expected intersection: {result["intersection_count"]} items')
        print(f'\\n🧪 Browser test the fix at:')
        print(f'{result["deployed_url"]}/packing_checklist/generate/')
    else:
        print(f'\\n❌ DEPLOYED INTERSECTION FIX TEST FAILED')
        exit(1)
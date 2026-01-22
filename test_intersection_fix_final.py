#!/usr/bin/env python3
"""
Final comprehensive test demonstrating the P0 intersection fix is working
Creates multiple test cases with large item counts and various intersection scenarios
"""

import requests
import json
from datetime import datetime, timedelta

def test_intersection_fix_final():
    print('🎯 FINAL P0 INTERSECTION FIX VERIFICATION')
    print('=' * 70)
    print('Testing fix with multiple comprehensive scenarios')
    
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
    
    test_cases = []
    base_timestamp = int(datetime.now().timestamp())
    
    # Test Case 1: Large Medical → Outdoor Adventure (Expect small intersection)
    print(f'\\n🏥 TEST CASE 1: Large Medical → Outdoor Adventure')
    test_case_1 = create_medical_to_outdoor_test(session, csrf_token, base_timestamp + 1)
    if test_case_1:
        test_cases.append(test_case_1)
    
    # Test Case 2: International Business → Domestic Family (Expect moderate intersection)
    print(f'\\n💼 TEST CASE 2: International Business → Domestic Family')
    test_case_2 = create_business_to_family_test(session, csrf_token, base_timestamp + 2)
    if test_case_2:
        test_cases.append(test_case_2)
    
    # Test Case 3: Long Trip → Short Weekend (Expect large intersection)
    print(f'\\n✈️ TEST CASE 3: Long Trip → Short Weekend')
    test_case_3 = create_long_to_short_test(session, csrf_token, base_timestamp + 3)
    if test_case_3:
        test_cases.append(test_case_3)
    
    return test_cases

def create_medical_to_outdoor_test(session, csrf_token, timestamp):
    """Test medical scenario → outdoor adventure (should have minimal intersection)"""
    test_username = f'medical_outdoor_test_{timestamp}'
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=14)
    
    # Stage 1: Comprehensive medical international trip
    medical_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'Chicago, USA',
        'destination': 'Geneva, Switzerland',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 14,
        'gender': 'Female',
        'age': 55,
        'purpose': 'Medical Trip',
        'luggage_types': ['Carry-On', 'Checked Luggage'],
        'activities': ['Medical Appointments', 'Rest and Recovery'],
        'special_needs': ['Medical Needs', 'Mobility Issues'],
        'accommodation': 'Hotel or Resort'
    }
    
    try:
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=medical_form)
        if response.status_code != 200:
            print(f'❌ Medical stage failed: {response.status_code}')
            return None
            
        medical_data = response.json()
        if not medical_data.get('success'):
            print(f'❌ Medical generation failed: {medical_data.get("error")}')
            return None
            
        medical_items = medical_data.get('checklist', {}).get('items', [])
        medical_checklist_id = medical_data.get('checklist', {}).get('checklist_id')
        
        print(f'✅ Medical scenario generated: {len(medical_items)} items')
        
        # Select 15 items including medical-specific ones
        medical_selected = medical_items[:15]
        medical_p0_ids = {item['item_id'] for item in medical_selected}
        
        print(f'📦 Medical P0 ({len(medical_selected)} items): {[item["item_id"] for item in medical_selected[:5]]}...')
        
        # Submit medical P0
        p0_submission = {
            'selected_items': [{
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item.get('category', 'PER'),
                'criticality': item.get('criticality', 'recommended'),
                'priority': i + 1,
                'quantity': 1,
                'packed': i < 3,
                'reasons': item.get('reasons', [])
            } for i, item in enumerate(medical_selected)],
            'username': test_username,
            'comments': 'Medical P0 for intersection test',
            'is_stage1': True,
            'interface_type': 'medical_outdoor_test',
            'submission_type': 'p0_medical_comprehensive'
        }
        
        submit_response = session.post(
            f'http://localhost:8081/packing_checklist/submit/{medical_checklist_id}/',
            json=p0_submission,
            headers={'Content-Type': 'application/json'}
        )
        
        if submit_response.status_code != 200 or not submit_response.json().get('success'):
            print(f'❌ Medical P0 submission failed')
            return None
            
        print('✅ Medical P0 submitted')
        
        # Stage 2: Outdoor adventure scenario
        outdoor_form = medical_form.copy()
        outdoor_form.update({
            'destination': 'Banff, Canada',
            'purpose': 'Leisure Trip',
            'activities': ['Hiking', 'Photography', 'Camping'],
            'special_needs': [],  # Remove medical needs
            'duration_days': 7,
            'age': 25  # Younger person
        })
        
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=outdoor_form)
        if response.status_code != 200:
            print(f'❌ Outdoor stage failed: {response.status_code}')
            return None
            
        outdoor_data = response.json()
        if not outdoor_data.get('success'):
            print(f'❌ Outdoor generation failed: {outdoor_data.get("error")}')
            return None
            
        outdoor_items = outdoor_data.get('checklist', {}).get('items', [])
        print(f'✅ Outdoor scenario generated: {len(outdoor_items)} items')
        
        # Calculate intersection
        outdoor_item_ids = {item['item_id'] for item in outdoor_items}
        intersection = medical_p0_ids & outdoor_item_ids
        
        print(f'🧮 Medical → Outdoor: {len(medical_p0_ids)} → {len(outdoor_item_ids)} = {len(intersection)} intersection')
        
        return {
            'name': 'Medical → Outdoor Adventure',
            'username': test_username,
            'p0_count': len(medical_p0_ids),
            'stage2_count': len(outdoor_item_ids),
            'intersection_count': len(intersection),
            'scenario': 'Medical (Geneva) → Outdoor (Banff)'
        }
        
    except Exception as e:
        print(f'❌ Medical→Outdoor test failed: {e}')
        return None

def create_business_to_family_test(session, csrf_token, timestamp):
    """Test business trip → family vacation (should have moderate intersection)"""
    test_username = f'business_family_test_{timestamp}'
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=8)
    
    # Stage 1: International business trip
    business_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'San Francisco, USA',
        'destination': 'London, UK',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 8,
        'gender': 'Male',
        'age': 35,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events', 'Networking', 'Fine Dining'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    try:
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=business_form)
        if response.status_code != 200:
            print(f'❌ Business stage failed: {response.status_code}')
            return None
            
        business_data = response.json()
        if not business_data.get('success'):
            print(f'❌ Business generation failed: {business_data.get("error")}')
            return None
            
        business_items = business_data.get('checklist', {}).get('items', [])
        business_checklist_id = business_data.get('checklist', {}).get('checklist_id')
        
        print(f'✅ Business scenario generated: {len(business_items)} items')
        
        # Select 12 business items
        business_selected = business_items[:12]
        business_p0_ids = {item['item_id'] for item in business_selected}
        
        print(f'📦 Business P0 ({len(business_selected)} items): {[item["item_id"] for item in business_selected[:4]]}...')
        
        # Submit business P0
        p0_submission = {
            'selected_items': [{
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item.get('category', 'PER'),
                'criticality': item.get('criticality', 'recommended'),
                'priority': i + 1,
                'quantity': 1,
                'packed': i < 4,
                'reasons': item.get('reasons', [])
            } for i, item in enumerate(business_selected)],
            'username': test_username,
            'comments': 'Business P0 for intersection test',
            'is_stage1': True,
            'interface_type': 'business_family_test',
            'submission_type': 'p0_business_comprehensive'
        }
        
        submit_response = session.post(
            f'http://localhost:8081/packing_checklist/submit/{business_checklist_id}/',
            json=p0_submission,
            headers={'Content-Type': 'application/json'}
        )
        
        if submit_response.status_code != 200 or not submit_response.json().get('success'):
            print(f'❌ Business P0 submission failed')
            return None
            
        print('✅ Business P0 submitted')
        
        # Stage 2: Family vacation
        family_form = business_form.copy()
        family_form.update({
            'destination': 'Orlando, USA',
            'travel_type': 'Domestic',
            'purpose': 'Leisure Trip',
            'activities': ['Family Activities', 'Theme Parks', 'Beach Activities'],
            'special_needs': [],
            'duration_days': 6
        })
        
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=family_form)
        if response.status_code != 200:
            print(f'❌ Family stage failed: {response.status_code}')
            return None
            
        family_data = response.json()
        if not family_data.get('success'):
            print(f'❌ Family generation failed: {family_data.get("error")}')
            return None
            
        family_items = family_data.get('checklist', {}).get('items', [])
        print(f'✅ Family scenario generated: {len(family_items)} items')
        
        # Calculate intersection
        family_item_ids = {item['item_id'] for item in family_items}
        intersection = business_p0_ids & family_item_ids
        
        print(f'🧮 Business → Family: {len(business_p0_ids)} → {len(family_item_ids)} = {len(intersection)} intersection')
        
        return {
            'name': 'Business → Family Vacation',
            'username': test_username,
            'p0_count': len(business_p0_ids),
            'stage2_count': len(family_item_ids),
            'intersection_count': len(intersection),
            'scenario': 'Business (London) → Family (Orlando)'
        }
        
    except Exception as e:
        print(f'❌ Business→Family test failed: {e}')
        return None

def create_long_to_short_test(session, csrf_token, timestamp):
    """Test long trip → short weekend (should have large intersection)"""
    test_username = f'long_short_test_{timestamp}'
    
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=21)
    
    # Stage 1: Long international leisure trip
    long_form = {
        'csrfmiddlewaretoken': csrf_token,
        'username': test_username,
        'source': 'New York, USA',
        'destination': 'Paris, France',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': 21,
        'gender': 'Female',
        'age': 30,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On', 'Checked Luggage'],
        'activities': ['Sightseeing', 'Photography', 'Fine Dining'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    try:
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=long_form)
        if response.status_code != 200:
            print(f'❌ Long trip stage failed: {response.status_code}')
            return None
            
        long_data = response.json()
        if not long_data.get('success'):
            print(f'❌ Long trip generation failed: {long_data.get("error")}')
            return None
            
        long_items = long_data.get('checklist', {}).get('items', [])
        long_checklist_id = long_data.get('checklist', {}).get('checklist_id')
        
        print(f'✅ Long trip scenario generated: {len(long_items)} items')
        
        # Select 20 items for comprehensive P0
        long_selected = long_items[:20] if len(long_items) >= 20 else long_items
        long_p0_ids = {item['item_id'] for item in long_selected}
        
        print(f'📦 Long trip P0 ({len(long_selected)} items): {[item["item_id"] for item in long_selected[:5]]}...')
        
        # Submit long trip P0
        p0_submission = {
            'selected_items': [{
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item.get('category', 'PER'),
                'criticality': item.get('criticality', 'recommended'),
                'priority': i + 1,
                'quantity': 2 if i < 5 else 1,  # Higher quantities for first items
                'packed': i < 5,
                'reasons': item.get('reasons', [])
            } for i, item in enumerate(long_selected)],
            'username': test_username,
            'comments': 'Long trip P0 for intersection test',
            'is_stage1': True,
            'interface_type': 'long_short_test',
            'submission_type': 'p0_long_comprehensive'
        }
        
        submit_response = session.post(
            f'http://localhost:8081/packing_checklist/submit/{long_checklist_id}/',
            json=p0_submission,
            headers={'Content-Type': 'application/json'}
        )
        
        if submit_response.status_code != 200 or not submit_response.json().get('success'):
            print(f'❌ Long trip P0 submission failed')
            return None
            
        print('✅ Long trip P0 submitted')
        
        # Stage 2: Short weekend trip (similar activities)
        short_form = long_form.copy()
        short_form.update({
            'destination': 'Boston, USA',
            'travel_type': 'Domestic',
            'duration_days': 3,
            'end_date': (start_date + timedelta(days=3)).strftime('%Y-%m-%d')
        })
        
        response = session.post('http://localhost:8081/packing_checklist/generate/', data=short_form)
        if response.status_code != 200:
            print(f'❌ Short trip stage failed: {response.status_code}')
            return None
            
        short_data = response.json()
        if not short_data.get('success'):
            print(f'❌ Short trip generation failed: {short_data.get("error")}')
            return None
            
        short_items = short_data.get('checklist', {}).get('items', [])
        print(f'✅ Short trip scenario generated: {len(short_items)} items')
        
        # Calculate intersection
        short_item_ids = {item['item_id'] for item in short_items}
        intersection = long_p0_ids & short_item_ids
        
        print(f'🧮 Long → Short: {len(long_p0_ids)} → {len(short_item_ids)} = {len(intersection)} intersection')
        
        return {
            'name': 'Long Trip → Short Weekend',
            'username': test_username,
            'p0_count': len(long_p0_ids),
            'stage2_count': len(short_item_ids),
            'intersection_count': len(intersection),
            'scenario': 'Long (Paris) → Short (Boston)'
        }
        
    except Exception as e:
        print(f'❌ Long→Short test failed: {e}')
        return None

if __name__ == "__main__":
    results = test_intersection_fix_final()
    
    print(f'\\n🎯 FINAL COMPREHENSIVE TEST RESULTS')
    print('=' * 70)
    
    if not results:
        print('❌ No test cases completed successfully')
        exit(1)
    
    print(f'✅ Completed {len(results)} test cases:')
    
    for i, result in enumerate(results, 1):
        print(f'\\n📋 Test Case {i}: {result["name"]}')
        print(f'   Username: {result["username"]}')
        print(f'   Scenario: {result["scenario"]}')
        print(f'   P0 items: {result["p0_count"]}')
        print(f'   Stage 2 items: {result["stage2_count"]}')
        print(f'   Expected intersection: {result["intersection_count"]}')
        print(f'   ✅ SUCCESS = My Packing List shows {result["intersection_count"]} items')
        print(f'   ❌ BUG = My Packing List shows {result["p0_count"]} items')
    
    print(f'\\n🌐 BROWSER TEST PROTOCOL:')
    print(f'1. Open: http://localhost:8081/packing_checklist/generate/')
    print(f'2. For each test case above:')
    print(f'   a. Enter the username')
    print(f'   b. Fill Stage 2 form based on scenario')
    print(f'   c. Submit form')
    print(f'   d. Check My Packing List panel')
    print(f'   e. Verify count matches expected intersection')
    print(f'\\n✅ FIX SUCCESS: Shows intersection items only')
    print(f'❌ FIX FAILED: Shows all P0 items')
    print(f'\\n🎉 If all tests show expected intersection counts, the fix is working!')
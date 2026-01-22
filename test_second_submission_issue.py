#!/usr/bin/env python3
"""
Test the specific issue with second submission after adding items
Focuses on the exact flow: Generate → Add Items → Submit → Generate Again → Add Items → Submit
"""
import requests
import json
import re
import time
from bs4 import BeautifulSoup

DEPLOYED_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def get_csrf_token(session, url):
    """Get CSRF token from the form page"""
    response = session.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    return csrf_input['value'] if csrf_input else None

def extract_checklist_id(response_text):
    """Extract checklist ID from response"""
    checklist_id_match = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response_text)
    return checklist_id_match.group(1) if checklist_id_match else None

def test_second_submission_with_items():
    """Test the specific issue with second submission after adding items"""
    print("🔍 TESTING SECOND SUBMISSION ISSUE")
    print("=" * 70)
    print(f"URL: {DEPLOYED_URL}")
    print("Flow: Generate → Add Items → Submit → Generate → Add Items → Submit")
    
    session = requests.Session()
    
    # =================================================================
    print(f"\n🟢 FIRST CYCLE: Baseline Test")
    print("-" * 50)
    
    # Step 1: First generation
    print("1️⃣ First generation...")
    csrf_token1 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token1:
        print("❌ Failed to get first CSRF token")
        return False
    
    print(f"✅ Got first CSRF token: {csrf_token1[:8]}...")
    
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Italy',
        'duration_days': '5',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '75.0',
        'user_id': 'second_submission_test_1'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    print(f"First generation status: {response1.status_code}")
    
    if response1.status_code != 200:
        print(f"❌ First generation failed: {response1.text[:500]}")
        return False
    
    checklist_id1 = extract_checklist_id(response1.text)
    if not checklist_id1:
        print("❌ Could not extract first checklist ID")
        return False
    
    print(f"✅ First checklist: {checklist_id1[:8]}...")
    
    # Step 2: Add items to first checklist
    print("2️⃣ Adding items to first checklist...")
    
    headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload1 = {
        'action': 'add_item',
        'item_name': 'Italian Guidebook',
        'category': 'DOC',
        'quantity': 1
    }
    
    add_response1 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/",
        data=json.dumps(add_payload1),
        headers=headers1
    )
    
    print(f"First add item status: {add_response1.status_code}")
    if add_response1.status_code != 200:
        print(f"❌ First add item failed: {add_response1.text}")
        return False
    
    try:
        add_result1 = add_response1.json()
        if add_result1.get('success'):
            print("✅ First item added successfully")
        else:
            print(f"❌ First add item returned failure: {add_result1}")
            return False
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON from first add item: {add_response1.text}")
        return False
    
    # Step 3: Submit first checklist
    print("3️⃣ Submitting first checklist...")
    
    submit_payload1 = {
        'user_id': 'second_submission_test_1',
        'comments': 'First submission with added item',
        'items_removed_count': 0
    }
    
    submit_headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1
    }
    
    submit_response1 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/",
        data=json.dumps(submit_payload1),
        headers=submit_headers1
    )
    
    print(f"First submission status: {submit_response1.status_code}")
    print(f"First submission response length: {len(submit_response1.text)}")
    
    if submit_response1.status_code != 200:
        print(f"❌ First submission failed: {submit_response1.text}")
        return False
    
    try:
        submit_result1 = submit_response1.json()
        if submit_result1.get('success'):
            print(f"✅ First submission successful")
            print(f"   Stats: {submit_result1.get('stats', {})}")
        else:
            print(f"❌ First submission returned failure: {submit_result1}")
            return False
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON from first submission: {submit_response1.text}")
        return False
    
    # =================================================================
    print(f"\n🟡 SECOND CYCLE: Testing the Problematic Flow")
    print("-" * 50)
    
    # Step 4: Simulate redirect/refresh and get new page
    print("4️⃣ Simulating redirect and getting fresh page...")
    time.sleep(2)  # Simulate user delay
    
    # Get fresh CSRF token
    csrf_token2 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token2:
        print("❌ Failed to get second CSRF token")
        return False
    
    print(f"✅ Got second CSRF token: {csrf_token2[:8]}...")
    print(f"   Token changed: {csrf_token1 != csrf_token2}")
    
    # Step 5: Second generation
    print("5️⃣ Second generation...")
    
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic',
        'destination': 'San Francisco',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['meetings'],
        'temperature_f': '65.0',
        'user_id': 'second_submission_test_2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    print(f"Second generation status: {response2.status_code}")
    
    if response2.status_code != 200:
        print(f"❌ Second generation failed: {response2.text[:500]}")
        return False
    
    checklist_id2 = extract_checklist_id(response2.text)
    if not checklist_id2:
        print("❌ Could not extract second checklist ID")
        return False
    
    print(f"✅ Second checklist: {checklist_id2[:8]}...")
    print(f"   Checklist changed: {checklist_id1 != checklist_id2}")
    
    # Step 6: Add items to second checklist
    print("6️⃣ Adding items to second checklist...")
    
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload2 = {
        'action': 'add_item',
        'item_name': 'Business Portfolio',
        'category': 'TRV',
        'quantity': 1
    }
    
    add_response2 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/",
        data=json.dumps(add_payload2),
        headers=headers2
    )
    
    print(f"Second add item status: {add_response2.status_code}")
    print(f"Second add item response length: {len(add_response2.text)}")
    
    if add_response2.status_code != 200:
        print(f"❌ Second add item failed: {add_response2.text}")
        return False
    
    try:
        add_result2 = add_response2.json()
        if add_result2.get('success'):
            print("✅ Second item added successfully")
        else:
            print(f"⚠️ Second add item returned failure but may have worked: {add_result2}")
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON from second add item: {add_response2.text}")
        return False
    
    # Step 7: CRITICAL TEST - Submit second checklist with added items
    print("7️⃣ Submitting second checklist (CRITICAL TEST)...")
    
    submit_payload2 = {
        'user_id': 'second_submission_test_2',
        'comments': 'Second submission with added item - testing for issues',
        'items_removed_count': 0
    }
    
    submit_headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2
    }
    
    submit_response2 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id2}/",
        data=json.dumps(submit_payload2),
        headers=submit_headers2
    )
    
    print(f"🔍 DETAILED SECOND SUBMISSION ANALYSIS:")
    print(f"   Status Code: {submit_response2.status_code}")
    print(f"   Response Length: {len(submit_response2.text)}")
    print(f"   Response Headers: {dict(submit_response2.headers)}")
    
    if submit_response2.status_code != 200:
        print(f"❌ SECOND SUBMISSION FAILED!")
        print(f"   Full Response: {submit_response2.text}")
        print(f"   Request URL: {submit_response2.url}")
        return False
    
    try:
        submit_result2 = submit_response2.json()
        if submit_result2.get('success'):
            print(f"✅ Second submission successful!")
            print(f"   Stats: {submit_result2.get('stats', {})}")
        else:
            print(f"❌ SECOND SUBMISSION RETURNED FAILURE:")
            print(f"   Result: {submit_result2}")
            return False
    except json.JSONDecodeError:
        print(f"❌ INVALID JSON FROM SECOND SUBMISSION:")
        print(f"   Raw Response: {submit_response2.text}")
        return False
    
    # Step 8: Test a third cycle to see if pattern continues
    print("\n8️⃣ Testing third cycle to verify pattern...")
    
    csrf_token3 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    
    form_data3 = {
        'csrfmiddlewaretoken': csrf_token3,
        'travel_type': 'International',
        'destination': 'France',
        'duration_days': '4',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'museums'],
        'temperature_f': '70.0',
        'user_id': 'second_submission_test_3'
    }
    
    response3 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data3)
    checklist_id3 = extract_checklist_id(response3.text)
    
    if response3.status_code == 200 and checklist_id3:
        print(f"✅ Third generation successful: {checklist_id3[:8]}...")
        
        # Quick submit without adding items
        submit_payload3 = {
            'user_id': 'second_submission_test_3',
            'comments': 'Third submission without added items',
            'items_removed_count': 0
        }
        
        submit_response3 = session.post(
            f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id3}/",
            data=json.dumps(submit_payload3),
            headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token3}
        )
        
        if submit_response3.status_code == 200:
            print("✅ Third submission (without additions) successful")
        else:
            print(f"❌ Third submission failed: {submit_response3.status_code}")
    
    return True

def main():
    print("🧪 SECOND SUBMISSION ISSUE INVESTIGATION")
    print("Reproducing the specific issue with second submission after adding items")
    
    success = test_second_submission_with_items()
    
    print(f"\n" + "=" * 70)
    if success:
        print("✅ SECOND SUBMISSION TEST COMPLETED")
        print("If issues occurred, they should be visible in the detailed output above")
    else:
        print("❌ SECOND SUBMISSION TEST FAILED")
        print("Specific issues identified and logged above")

if __name__ == "__main__":
    main()
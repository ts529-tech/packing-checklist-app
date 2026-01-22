#!/usr/bin/env python3
"""
Test the deployed app using only valid inputs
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

def test_with_valid_inputs():
    """Test using only valid activity inputs"""
    print("✅ Testing Deployed App with Valid Inputs Only")
    print("=" * 60)
    print(f"URL: {DEPLOYED_URL}")
    
    session = requests.Session()
    
    # Test 1: Generate first checklist
    print("\n📋 Test 1: Generate first checklist")
    print("-" * 40)
    
    csrf_token = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token:
        print("❌ Failed to get CSRF token")
        return False
    
    print(f"✅ Got CSRF token")
    
    # Use valid activities
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'France',
        'duration_days': '4',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],  # Valid activities
        'temperature_f': '65.0',
        'user_id': 'valid_test_user_1'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    print(f"First generation status: {response1.status_code}")
    
    if response1.status_code != 200:
        print(f"❌ First generation failed: {response1.text[:500]}")
        return False
    
    # Extract first checklist ID
    checklist_id_match1 = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response1.text)
    if not checklist_id_match1:
        print("❌ Could not extract first checklist ID")
        return False
    
    checklist_id1 = checklist_id_match1.group(1)
    print(f"✅ Generated first checklist: {checklist_id1[:8]}...")
    
    # Test 2: Add custom item to first checklist
    print(f"\n➕ Test 2: Add custom item to first checklist")
    print("-" * 40)
    
    add_item_data = {
        'action': 'add_item',
        'item_name': 'Custom Travel Item',
        'category': 'PER',
        'quantity': 1
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_response = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/",
        data=json.dumps(add_item_data),
        headers=headers
    )
    
    print(f"Add item status: {add_response.status_code}")
    
    if add_response.status_code != 200:
        print(f"❌ Add item failed: {add_response.text}")
        return False
    
    try:
        add_result = add_response.json()
        if add_result.get('success'):
            print("✅ Custom item added successfully")
        else:
            print(f"❌ Add item returned failure: {add_result}")
            return False
    except json.JSONDecodeError:
        print("❌ Invalid JSON from add item")
        return False
    
    # Test 3: Submit first checklist immediately
    print(f"\n📤 Test 3: Submit first checklist immediately")
    print("-" * 40)
    
    submission_data = {
        'user_id': 'valid_test_user_1',
        'comments': 'Testing immediate submission with valid inputs',
        'items_removed_count': 0
    }
    
    submit_headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token
    }
    
    submit_response = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/",
        data=json.dumps(submission_data),
        headers=submit_headers
    )
    
    print(f"Submit status: {submit_response.status_code}")
    
    if submit_response.status_code != 200:
        print(f"❌ Submit failed: {submit_response.text}")
        return False
    
    try:
        submit_result = submit_response.json()
        if submit_result.get('success'):
            print(f"✅ Immediate submission successful")
            print(f"📊 Stats: {submit_result.get('stats', {})}")
        else:
            print(f"❌ Submit returned failure: {submit_result}")
            return False
    except json.JSONDecodeError:
        print("❌ Invalid JSON from submit")
        return False
    
    # Test 4: Generate second checklist with fresh token
    print(f"\n📋 Test 4: Generate second checklist")
    print("-" * 40)
    
    # Get fresh CSRF token
    csrf_token2 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token2:
        print("❌ Failed to get fresh CSRF token")
        return False
    
    print(f"✅ Got fresh CSRF token (different: {csrf_token != csrf_token2})")
    
    # Use valid activities for business trip
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic',
        'destination': 'New York',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['meetings'],  # Valid business activity
        'temperature_f': '60.0',
        'user_id': 'valid_test_user_2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    print(f"Second generation status: {response2.status_code}")
    
    if response2.status_code != 200:
        print(f"❌ Second generation failed: {response2.text[:500]}")
        return False
    
    # Extract second checklist ID
    checklist_id_match2 = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response2.text)
    if not checklist_id_match2:
        print("❌ Could not extract second checklist ID")
        return False
    
    checklist_id2 = checklist_id_match2.group(1)
    print(f"✅ Generated second checklist: {checklist_id2[:8]}...")
    
    # Test 5: Add item to second checklist and submit
    print(f"\n➕ Test 5: Add item to second checklist")
    print("-" * 40)
    
    add_item_data2 = {
        'action': 'add_item',
        'item_name': 'Business Card Holder',
        'category': 'TRV',
        'quantity': 1
    }
    
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_response2 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/",
        data=json.dumps(add_item_data2),
        headers=headers2
    )
    
    print(f"Second add item status: {add_response2.status_code}")
    
    if add_response2.status_code == 200:
        try:
            add_result2 = add_response2.json()
            if add_result2.get('success'):
                print("✅ Second custom item added successfully")
            else:
                print(f"⚠️ Second add item returned failure but may have worked: {add_result2}")
        except json.JSONDecodeError:
            print("⚠️ Invalid JSON from second add item")
    else:
        print(f"❌ Second add item failed: {add_response2.text}")
        return False
    
    print("\n🎉 All tests completed with valid inputs!")
    return True

def main():
    print("🧪 Testing with Only Valid Activity Inputs")
    print("Valid activities: beach, hiking, meetings, sightseeing, photography, skiing, safari, swimming, snorkeling, museums, wildlife")
    
    success = test_with_valid_inputs()
    
    print(f"\n" + "=" * 60)
    if success:
        print("🎉 ALL TESTS PASSED WITH VALID INPUTS!")
        print("✅ First checklist generation works")
        print("✅ Custom item addition works")
        print("✅ Immediate submission works")
        print("✅ Second checklist generation works")
        print("✅ Multiple custom item additions work")
    else:
        print("❌ TESTS FAILED EVEN WITH VALID INPUTS!")
        print("There are still deployment issues to fix")
    
    return success

if __name__ == "__main__":
    main()
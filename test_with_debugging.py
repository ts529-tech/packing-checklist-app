#!/usr/bin/env python3
"""
Test the deployed app extensively to reproduce the issue with enhanced debugging
Focus on the second submission after item additions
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

def test_comprehensive_second_submission():
    """Test the complete flow that causes second submission issues"""
    print("🔍 COMPREHENSIVE SECOND SUBMISSION TEST WITH DEBUGGING")
    print("=" * 80)
    print(f"Testing: {DEPLOYED_URL}")
    print("Flow: Generate → Add → Submit → Generate → Add → Submit")
    
    session = requests.Session()
    
    # =================================================================
    print(f"\n📋 CYCLE 1: First Complete Workflow")
    print("-" * 60)
    
    print("1️⃣ First generation...")
    csrf_token1 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token1:
        print("❌ Failed to get first CSRF token")
        return False
    
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Italy',
        'duration_days': '5',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '75.0',
        'user_id': 'debugging_test_user1'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    checklist_id1 = extract_checklist_id(response1.text)
    print(f"✅ First checklist generated: {checklist_id1[:8]}...")
    
    print("2️⃣ Adding custom item to first checklist...")
    headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload1 = {
        'action': 'add_item',
        'item_name': 'Italian Travel Guide',
        'category': 'DOC',
        'quantity': 1
    }
    
    add_response1 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/",
        data=json.dumps(add_payload1),
        headers=headers1
    )
    
    print(f"   Add item status: {add_response1.status_code}")
    if add_response1.status_code == 200:
        try:
            result1 = add_response1.json()
            if result1.get('success'):
                print("   ✅ First item added successfully")
            else:
                print(f"   ❌ First add returned failure: {result1}")
                return False
        except json.JSONDecodeError:
            print(f"   ❌ Invalid JSON from first add: {add_response1.text[:200]}")
            return False
    else:
        print(f"   ❌ First add failed: {add_response1.text[:200]}")
        return False
    
    print("3️⃣ Submitting first checklist...")
    submit_payload1 = {
        'user_id': 'debugging_test_user1',
        'comments': 'First submission for debugging test',
        'items_removed_count': 0
    }
    
    submit_response1 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/",
        data=json.dumps(submit_payload1),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token1}
    )
    
    print(f"   Submit status: {submit_response1.status_code}")
    if submit_response1.status_code == 200:
        print("   ✅ First submission successful")
    else:
        print(f"   ❌ First submission failed: {submit_response1.text}")
        return False
    
    # =================================================================
    print(f"\n📋 CYCLE 2: Second Workflow (Critical Test)")
    print("-" * 60)
    print("🚨 This is where the issue typically occurs!")
    
    # Simulate realistic user delay after redirect
    print("4️⃣ Simulating post-redirect delay...")
    time.sleep(3)
    
    print("5️⃣ Second generation (fresh session state)...")
    csrf_token2 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    if not csrf_token2:
        print("❌ Failed to get second CSRF token")
        return False
    
    print(f"   Fresh CSRF token: {csrf_token2[:12]}...")
    print(f"   Token changed: {csrf_token1 != csrf_token2}")
    
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic', 
        'destination': 'San Francisco',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['meetings'],
        'temperature_f': '65.0',
        'user_id': 'debugging_test_user2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    checklist_id2 = extract_checklist_id(response2.text)
    print(f"✅ Second checklist generated: {checklist_id2[:8]}...")
    print(f"   Different ID: {checklist_id1 != checklist_id2}")
    
    print("6️⃣ Adding multiple items to second checklist...")
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    # Add multiple items with delays to simulate real user behavior
    items_to_add = [
        {'name': 'Business Card Holder', 'category': 'TRV'},
        {'name': 'Laptop Charger Extra', 'category': 'ELE'},
        {'name': 'Meeting Notes Folder', 'category': 'DOC'}
    ]
    
    for i, item in enumerate(items_to_add, 1):
        print(f"   Adding item {i}: {item['name']}")
        
        add_payload2 = {
            'action': 'add_item',
            'item_name': item['name'],
            'category': item['category'],
            'quantity': 1
        }
        
        add_response2 = session.post(
            f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/",
            data=json.dumps(add_payload2),
            headers=headers2
        )
        
        print(f"      Status: {add_response2.status_code}")
        
        if add_response2.status_code == 200:
            try:
                result2 = add_response2.json()
                if result2.get('success'):
                    print(f"      ✅ {item['name']} added")
                else:
                    print(f"      ❌ {item['name']} failed: {result2}")
                    return False
            except json.JSONDecodeError:
                print(f"      ❌ Invalid JSON for {item['name']}: {add_response2.text[:100]}")
                return False
        else:
            print(f"      ❌ HTTP error for {item['name']}: {add_response2.text[:100]}")
            return False
        
        # Delay between additions to simulate real user behavior
        time.sleep(1.5)
    
    print("7️⃣ Critical test: Submitting second checklist...")
    print("   🚨 This is typically where 404 errors occur!")
    
    submit_payload2 = {
        'user_id': 'debugging_test_user2',
        'comments': 'Second submission - testing for 404 errors',
        'items_removed_count': 0
    }
    
    print(f"   Submitting to: /packing_checklist/submit/{checklist_id2}/")
    submit_response2 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id2}/",
        data=json.dumps(submit_payload2),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token2}
    )
    
    print(f"🔍 CRITICAL SECOND SUBMISSION RESULT:")
    print(f"   Status: {submit_response2.status_code}")
    print(f"   URL: {submit_response2.url}")
    print(f"   Response length: {len(submit_response2.text)}")
    
    if submit_response2.status_code == 404:
        print("❌ REPRODUCED THE 404 ERROR!")
        print(f"   Response: {submit_response2.text}")
        print("   This confirms the cache expiration/ID mismatch issue")
        return False
    elif submit_response2.status_code == 200:
        try:
            result2 = submit_response2.json()
            if result2.get('success'):
                print("✅ Second submission successful!")
                print(f"   Stats: {result2.get('stats', {})}")
            else:
                print(f"❌ Second submission returned failure: {result2}")
                return False
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON from second submission: {submit_response2.text}")
            return False
    else:
        print(f"❌ Unexpected status {submit_response2.status_code}: {submit_response2.text}")
        return False
    
    # =================================================================
    print(f"\n📋 CYCLE 3: Rapid Third Test")
    print("-" * 60)
    
    print("8️⃣ Quick third cycle without delays...")
    csrf_token3 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    
    form_data3 = {
        'csrfmiddlewaretoken': csrf_token3,
        'travel_type': 'International',
        'destination': 'Japan',
        'duration_days': '7',
        'purpose': 'Family',
        'luggage_type': 'Checked',
        'activities': ['sightseeing'],
        'temperature_f': '68.0',
        'user_id': 'debugging_test_user3'
    }
    
    response3 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data3)
    checklist_id3 = extract_checklist_id(response3.text)
    print(f"✅ Third checklist: {checklist_id3[:8]}...")
    
    # Quick add and submit
    quick_add = {
        'action': 'add_item',
        'item_name': 'Quick Test Item',
        'category': 'PER',
        'quantity': 1
    }
    
    session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id3}/",
        data=json.dumps(quick_add),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token3, 'X-Requested-With': 'XMLHttpRequest'}
    )
    
    quick_submit = {
        'user_id': 'debugging_test_user3',
        'comments': 'Quick third submission test',
        'items_removed_count': 0
    }
    
    submit_response3 = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id3}/",
        data=json.dumps(quick_submit),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token3}
    )
    
    print(f"   Third submission status: {submit_response3.status_code}")
    if submit_response3.status_code == 200:
        print("   ✅ Quick third submission successful")
    else:
        print(f"   ❌ Third submission failed: {submit_response3.text[:200]}")
    
    return True

def main():
    print("🧪 COMPREHENSIVE DEBUGGING TEST")
    print("Testing the deployed app to reproduce second submission issues")
    print("Enhanced with debugging logs to track checklist ID state")
    
    success = test_comprehensive_second_submission()
    
    print(f"\n" + "=" * 80)
    if success:
        print("✅ ALL TESTS COMPLETED")
        print("If issues occurred, the enhanced debugging should show the root cause")
        print("\nNext step: User testing with browser console open to see:")
        print("- Checklist ID state tracking")
        print("- Add item debugging logs") 
        print("- Submit function validation")
    else:
        print("❌ REPRODUCED THE ISSUE!")
        print("The automated test found the same problems you're experiencing")
    
    return success

if __name__ == "__main__":
    main()
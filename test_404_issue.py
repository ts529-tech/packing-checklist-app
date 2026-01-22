#!/usr/bin/env python3
"""
Test the specific 404 issue during submission after adding items
This reproduces the cache expiration problem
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

def test_404_submission_issue():
    """Reproduce the 404 submission issue"""
    print("🚨 TESTING 404 SUBMISSION ISSUE")
    print("=" * 60)
    print("Reproducing: Add items → 'Failed' message → Try to submit → 404 error")
    
    session = requests.Session()
    
    # Generate checklist
    print("1️⃣ Generating checklist...")
    csrf_token = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Italy',
        'duration_days': '5',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '75.0',
        'user_id': 'test_404_issue'
    }
    
    response = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data)
    checklist_id = extract_checklist_id(response.text)
    print(f"✅ Generated checklist: {checklist_id}")
    
    # Add multiple items with delays to potentially trigger cache expiration
    print("2️⃣ Adding items with delays (simulating real user behavior)...")
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    items_to_add = [
        {'name': 'Italian Guidebook', 'category': 'DOC'},
        {'name': 'Camera Battery Pack', 'category': 'ELE'},
        {'name': 'Comfortable Walking Shoes', 'category': 'CLO'},
        {'name': 'Travel Pillow', 'category': 'TRV'}
    ]
    
    for i, item in enumerate(items_to_add, 1):
        print(f"   Adding item {i}: {item['name']}")
        
        add_payload = {
            'action': 'add_item',
            'item_name': item['name'],
            'category': item['category'],
            'quantity': 1
        }
        
        add_response = session.post(
            f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id}/",
            data=json.dumps(add_payload),
            headers=headers
        )
        
        print(f"   Status: {add_response.status_code}")
        print(f"   Response length: {len(add_response.text)}")
        
        if add_response.status_code == 200:
            try:
                result = add_response.json()
                if result.get('success'):
                    print(f"   ✅ Successfully added {item['name']}")
                else:
                    print(f"   ❌ Failed to add {item['name']}: {result}")
            except json.JSONDecodeError:
                print(f"   ❌ Invalid JSON response: {add_response.text[:200]}")
        else:
            print(f"   ❌ HTTP error adding {item['name']}: {add_response.text[:200]}")
        
        # Add delay to simulate real user behavior and potentially trigger cache expiration
        time.sleep(2)
    
    # Try to submit - this is where the 404 might occur
    print("3️⃣ Attempting submission (where 404 might occur)...")
    
    submission_payload = {
        'user_id': 'test_404_issue',
        'comments': 'Testing for 404 error during submission',
        'items_removed_count': 0
    }
    
    submit_headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token
    }
    
    print(f"   Submitting to: /packing_checklist/submit/{checklist_id}/")
    
    submit_response = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id}/",
        data=json.dumps(submission_payload),
        headers=submit_headers
    )
    
    print(f"🔍 SUBMISSION RESULT:")
    print(f"   Status Code: {submit_response.status_code}")
    print(f"   Response Length: {len(submit_response.text)}")
    print(f"   URL: {submit_response.url}")
    
    if submit_response.status_code == 404:
        print("❌ REPRODUCED THE 404 ERROR!")
        print("   This confirms cache expiration issue")
        print(f"   Response: {submit_response.text}")
        return False
    elif submit_response.status_code == 200:
        try:
            result = submit_response.json()
            if result.get('success'):
                print("✅ Submission successful")
                return True
            else:
                print(f"❌ Submission failed: {result}")
                return False
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON: {submit_response.text}")
            return False
    else:
        print(f"❌ Unexpected status: {submit_response.status_code}")
        print(f"   Response: {submit_response.text}")
        return False

def test_immediate_submission():
    """Test immediate submission without delays"""
    print("\n⚡ Testing Immediate Submission (No Delays)")
    print("=" * 60)
    
    session = requests.Session()
    
    # Generate checklist
    csrf_token = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'Domestic',
        'destination': 'New York',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['meetings'],
        'temperature_f': '60.0',
        'user_id': 'test_immediate'
    }
    
    response = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data)
    checklist_id = extract_checklist_id(response.text)
    
    # Add item immediately
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload = {
        'action': 'add_item',
        'item_name': 'Business Cards',
        'category': 'DOC',
        'quantity': 1
    }
    
    session.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id}/", data=json.dumps(add_payload), headers=headers)
    
    # Submit immediately
    submission_payload = {
        'user_id': 'test_immediate',
        'comments': 'Immediate submission test',
        'items_removed_count': 0
    }
    
    submit_response = session.post(
        f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id}/",
        data=json.dumps(submission_payload),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token}
    )
    
    print(f"Immediate submission status: {submit_response.status_code}")
    
    if submit_response.status_code == 200:
        print("✅ Immediate submission works")
        return True
    else:
        print(f"❌ Immediate submission failed: {submit_response.text}")
        return False

def main():
    print("🚨 REPRODUCING THE SPECIFIC 404 ISSUE YOU REPORTED")
    print("Testing the exact flow: Add items → 'Failed' → Submit → 404")
    
    delayed_test = test_404_submission_issue()
    immediate_test = test_immediate_submission()
    
    print(f"\n" + "=" * 60)
    print("📊 404 ISSUE TEST RESULTS:")
    print(f"Delayed submission (real user behavior): {'✅ PASSED' if delayed_test else '❌ FAILED (404 ERROR)'}")
    print(f"Immediate submission (no delays): {'✅ PASSED' if immediate_test else '❌ FAILED'}")
    
    if not delayed_test:
        print("\n🚨 ISSUE CONFIRMED!")
        print("The cache is expiring when users take time to add items")
        print("Solution needed: Extend cache timeout or refresh cache on item operations")
    else:
        print("\n✅ Unable to reproduce 404 - cache timing may vary")

if __name__ == "__main__":
    main()
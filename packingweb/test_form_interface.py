#!/usr/bin/env python3
"""
Test the web form interface to simulate real user interaction
"""
import requests
import json
import re
from bs4 import BeautifulSoup

BASE_URL = "http://localhost:8082"

def get_csrf_token(session):
    """Get CSRF token from the form page"""
    response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    return csrf_input['value'] if csrf_input else None

def test_form_submission():
    """Test form submission like a real user would"""
    print("🌐 Testing Web Form Interface")
    print("=" * 50)
    
    # Create session to maintain cookies
    session = requests.Session()
    
    # Step 1: Load the form page and get CSRF token
    print("\n📄 Loading form page...")
    csrf_token = get_csrf_token(session)
    if not csrf_token:
        print("❌ Failed to get CSRF token")
        return False
    print(f"✅ Got CSRF token: {csrf_token[:20]}...")
    
    # Step 2: Submit the form
    print("\n🧳 Submitting packing checklist form...")
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Japan',
        'duration_days': '5',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '45.0',
        'user_id': 'test_form_user'
    }
    
    response = session.post(f"{BASE_URL}/packing_checklist/generate/", data=form_data)
    
    if response.status_code != 200:
        print(f"❌ Form submission failed: {response.status_code}")
        return False
    
    # Check if we got a checklist in the response
    if 'checklist_id' not in response.text:
        print("❌ No checklist ID found in response")
        return False
    
    print("✅ Form submitted successfully")
    
    # Step 3: Extract checklist ID from response
    # Look for JavaScript variable or data attribute
    checklist_id_match = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response.text)
    if not checklist_id_match:
        print("❌ Could not extract checklist ID from response")
        return False
    
    checklist_id = checklist_id_match.group(1)
    print(f"✅ Extracted checklist ID: {checklist_id}")
    
    # Step 4: Test adding custom item via AJAX (simulating JavaScript)
    print("\n➕ Testing custom item addition...")
    
    add_item_data = {
        'action': 'add_item',
        'item_name': 'Test Form Custom Item',
        'category': 'PER',
        'quantity': 3
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'X-Requested-With': 'XMLHttpRequest'  # Simulate AJAX
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/edit/{checklist_id}/",
        data=json.dumps(add_item_data),
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Custom item addition failed: {response.status_code}")
        print(f"Response: {response.text}")
        return False
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ Custom item addition failed: {result}")
        return False
    
    # Check if our custom item was added
    items = result.get('checklist', {}).get('items', [])
    custom_item = next((item for item in items if item.get('name') == 'Test Form Custom Item'), None)
    
    if not custom_item:
        print("❌ Custom item not found in response")
        return False
    
    print(f"✅ Custom item added successfully: {custom_item['name']} (qty: {custom_item['quantity']})")
    
    # Step 5: Test final submission
    print("\n📤 Testing final checklist submission...")
    
    submission_data = {
        'user_id': 'test_form_user',
        'comments': 'Testing form interface with BigQuery integration',
        'items_removed_count': 1
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/submit/{checklist_id}/",
        data=json.dumps(submission_data),
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Final submission failed: {response.status_code}")
        return False
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ Final submission failed: {result}")
        return False
    
    print(f"✅ Final submission successful: {result.get('message')}")
    print(f"📊 Stats: {result.get('stats', {})}")
    
    return True

def main():
    try:
        success = test_form_submission()
        
        print("\n" + "=" * 50)
        if success:
            print("🎉 ALL FORM TESTS PASSED!")
            print("✅ Form page loads correctly")
            print("✅ CSRF tokens work properly") 
            print("✅ Checklist generation through form works")
            print("✅ Custom item addition via AJAX works")
            print("✅ Final submission to BigQuery works")
        else:
            print("❌ SOME TESTS FAILED!")
        
    except Exception as e:
        print(f"💥 Test failed with exception: {e}")
        return False

if __name__ == "__main__":
    main()
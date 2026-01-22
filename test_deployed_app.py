#!/usr/bin/env python3
"""
Test the deployed app to check for the issues reported by user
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

def test_deployed_app():
    """Test the deployed app for the reported issues"""
    print("🌐 Testing Deployed App Issues")
    print("=" * 60)
    print(f"URL: {DEPLOYED_URL}")
    
    session = requests.Session()
    
    # Test 1: Generate checklist and test custom item addition
    print("\n📋 Test 1: Generate checklist and add custom item")
    print("-" * 40)
    
    try:
        # Get CSRF token
        csrf_token = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
        if not csrf_token:
            print("❌ Failed to get CSRF token")
            return False
        
        print(f"✅ Got CSRF token: {csrf_token[:20]}...")
        
        # Generate checklist
        form_data = {
            'csrfmiddlewaretoken': csrf_token,
            'travel_type': 'International',
            'destination': 'France',
            'duration_days': '4',
            'purpose': 'Leisure',
            'luggage_type': 'Carry-on',
            'activities': ['sightseeing', 'photography'],
            'temperature_f': '65.0',
            'user_id': 'deployed_test_user'
        }
        
        response = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data)
        print(f"Generation response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code}")
            print(response.text[:500])
            return False
        
        # Extract checklist ID
        checklist_id_match = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response.text)
        if not checklist_id_match:
            print("❌ Could not extract checklist ID from response")
            print("Response content preview:")
            print(response.text[:1000])
            return False
        
        checklist_id = checklist_id_match.group(1)
        print(f"✅ Generated checklist: {checklist_id}")
        
        # Test adding custom item
        print(f"\n➕ Adding custom item to checklist {checklist_id[:8]}...")
        
        add_item_data = {
            'action': 'add_item',
            'item_name': 'Test Item Deployed',
            'category': 'PER',
            'quantity': 2
        }
        
        headers = {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest'
        }
        
        add_response = session.post(
            f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id}/",
            data=json.dumps(add_item_data),
            headers=headers
        )
        
        print(f"Add item response status: {add_response.status_code}")
        print(f"Add item response headers: {dict(add_response.headers)}")
        
        if add_response.status_code != 200:
            print(f"❌ Custom item addition failed: {add_response.status_code}")
            print(f"Response text: {add_response.text}")
            return False
        
        try:
            add_result = add_response.json()
        except json.JSONDecodeError:
            print("❌ Invalid JSON response from add item")
            print(f"Raw response: {add_response.text}")
            return False
        
        if not add_result.get('success'):
            print(f"❌ Add item API returned failure: {add_result}")
            return False
        
        print("✅ Custom item addition API returned success")
        
        # Check if item was actually added
        items = add_result.get('checklist', {}).get('items', [])
        custom_item = next((item for item in items if item.get('name') == 'Test Item Deployed'), None)
        
        if not custom_item:
            print("❌ Custom item not found in response, but API said success")
            return False
        
        print(f"✅ Custom item found in response: {custom_item['name']} (qty: {custom_item['quantity']})")
        
        # Test immediate submission
        print(f"\n📤 Testing immediate submission...")
        
        submission_data = {
            'user_id': 'deployed_test_user',
            'comments': 'Testing immediate submission after custom item addition',
            'items_removed_count': 0
        }
        
        submit_headers = {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token
        }
        
        submit_response = session.post(
            f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id}/",
            data=json.dumps(submission_data),
            headers=submit_headers
        )
        
        print(f"Submit response status: {submit_response.status_code}")
        
        if submit_response.status_code != 200:
            print(f"❌ Immediate submission failed: {submit_response.status_code}")
            print(f"Response text: {submit_response.text}")
            return False
        
        try:
            submit_result = submit_response.json()
        except json.JSONDecodeError:
            print("❌ Invalid JSON response from submission")
            print(f"Raw response: {submit_response.text}")
            return False
        
        if not submit_result.get('success'):
            print(f"❌ Submission API returned failure: {submit_result}")
            return False
        
        print(f"✅ Immediate submission successful: {submit_result.get('message')}")
        print(f"📊 Stats: {submit_result.get('stats', {})}")
        
    except Exception as e:
        print(f"💥 Test 1 failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 2: Generate second checklist
    print(f"\n📋 Test 2: Generate second checklist")
    print("-" * 40)
    
    try:
        # Wait a moment
        time.sleep(2)
        
        # Generate another checklist
        form_data2 = {
            'csrfmiddlewaretoken': csrf_token,
            'travel_type': 'Domestic',
            'destination': 'California',
            'duration_days': '3',
            'purpose': 'Business',
            'luggage_type': 'Checked',
            'activities': ['business'],
            'temperature_f': '72.0',
            'user_id': 'deployed_test_user_2'
        }
        
        response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
        print(f"Second generation response status: {response2.status_code}")
        
        if response2.status_code != 200:
            print(f"❌ Second generation failed: {response2.status_code}")
            return False
        
        # Extract second checklist ID
        checklist_id_match2 = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response2.text)
        if not checklist_id_match2:
            print("❌ Could not extract second checklist ID")
            return False
        
        checklist_id2 = checklist_id_match2.group(1)
        print(f"✅ Generated second checklist: {checklist_id2}")
        
        print("✅ Second checklist generation successful")
        
    except Exception as e:
        print(f"💥 Test 2 failed with exception: {e}")
        return False
    
    return True

def main():
    success = test_deployed_app()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 DEPLOYED APP TESTS PASSED!")
        print("✅ Custom item addition works")
        print("✅ Immediate submission works")
        print("✅ Second checklist generation works")
    else:
        print("❌ DEPLOYED APP HAS ISSUES!")
        print("User reported issues may be valid")
    
    return success

if __name__ == "__main__":
    main()
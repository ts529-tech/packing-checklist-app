#!/usr/bin/env python3
"""
Debug the specific issues with the deployed app
"""
import requests
import json
import re
from bs4 import BeautifulSoup

DEPLOYED_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def get_csrf_token_fresh(session, url):
    """Get a fresh CSRF token"""
    response = session.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    return csrf_input['value'] if csrf_input else None, response.status_code

def debug_csrf_issue():
    """Debug CSRF token issues"""
    print("🔍 Debugging CSRF Token Issues")
    print("=" * 50)
    
    session = requests.Session()
    
    # Test 1: Fresh session
    print("\n1️⃣ Testing fresh session...")
    csrf_token1, status1 = get_csrf_token_fresh(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    print(f"First CSRF token: {csrf_token1[:20] if csrf_token1 else 'None'}... (status: {status1})")
    
    # Test 2: Reuse session for second request
    print("\n2️⃣ Testing session reuse...")
    csrf_token2, status2 = get_csrf_token_fresh(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    print(f"Second CSRF token: {csrf_token2[:20] if csrf_token2 else 'None'}... (status: {status2})")
    print(f"Tokens match: {csrf_token1 == csrf_token2}")
    
    # Test 3: Submit first form
    print("\n3️⃣ Submitting first form...")
    form_data = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Spain',
        'duration_days': '5',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing'],
        'temperature_f': '70.0',
        'user_id': 'debug_user'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data)
    print(f"First form submission status: {response1.status_code}")
    
    if response1.status_code != 200:
        print(f"❌ First form failed: {response1.text[:500]}")
        return False
    
    # Test 4: Get new CSRF token after first submission
    print("\n4️⃣ Getting CSRF token after first submission...")
    csrf_token3, status3 = get_csrf_token_fresh(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    print(f"Third CSRF token: {csrf_token3[:20] if csrf_token3 else 'None'}... (status: {status3})")
    print(f"Third token matches first: {csrf_token1 == csrf_token3}")
    print(f"Third token matches second: {csrf_token2 == csrf_token3}")
    
    # Test 5: Submit second form with new token
    print("\n5️⃣ Submitting second form with fresh token...")
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token3,  # Use fresh token
        'travel_type': 'Domestic',
        'destination': 'New York',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['business'],
        'temperature_f': '65.0',
        'user_id': 'debug_user_2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    print(f"Second form submission status: {response2.status_code}")
    
    if response2.status_code != 200:
        print(f"❌ Second form failed: {response2.text[:500]}")
        print("\n🔍 Checking response headers for clues...")
        print(f"Response headers: {dict(response2.headers)}")
        return False
    
    print("✅ Both forms submitted successfully")
    return True

def debug_item_addition():
    """Debug item addition showing false errors"""
    print("\n🔍 Debugging Item Addition False Errors")
    print("=" * 50)
    
    session = requests.Session()
    
    # Generate a checklist first
    csrf_token, _ = get_csrf_token_fresh(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Italy',
        'duration_days': '6',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '75.0',
        'user_id': 'debug_item_user'
    }
    
    response = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data)
    
    if response.status_code != 200:
        print("❌ Could not generate checklist for item test")
        return False
    
    # Extract checklist ID
    checklist_id_match = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response.text)
    if not checklist_id_match:
        print("❌ Could not extract checklist ID")
        return False
    
    checklist_id = checklist_id_match.group(1)
    print(f"Generated checklist for item test: {checklist_id}")
    
    # Test adding item
    add_item_data = {
        'action': 'add_item',
        'item_name': 'Debug Test Item',
        'category': 'PER',
        'quantity': 1
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    print(f"\n➕ Adding item with headers: {headers}")
    
    add_response = session.post(
        f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id}/",
        data=json.dumps(add_item_data),
        headers=headers
    )
    
    print(f"Add item status: {add_response.status_code}")
    print(f"Add item headers: {dict(add_response.headers)}")
    
    if add_response.status_code == 200:
        try:
            result = add_response.json()
            print(f"Add item result: {result.get('success')} - {result.get('message', 'No message')}")
            return result.get('success', False)
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in response: {add_response.text}")
            return False
    else:
        print(f"❌ Add item failed: {add_response.text}")
        return False

def main():
    print("🕵️ Debugging Deployed App Issues")
    print("Based on user report:")
    print("- Custom item shows 'failed' error but item is actually added")
    print("- Can't submit checklist immediately after adding item")
    print("- Second checklist generation fails")
    
    csrf_ok = debug_csrf_issue()
    item_ok = debug_item_addition()
    
    print(f"\n" + "=" * 50)
    print("🔍 Debug Results:")
    print(f"CSRF Token Issues: {'✅ Resolved' if csrf_ok else '❌ Found'}")
    print(f"Item Addition Issues: {'✅ Working' if item_ok else '❌ Found'}")
    
    if not csrf_ok or not item_ok:
        print("\n🚨 Issues confirmed - need to fix deployment")
    else:
        print("\n✅ No issues found - user issue may be browser-specific")

if __name__ == "__main__":
    main()
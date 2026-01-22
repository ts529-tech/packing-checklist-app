#!/usr/bin/env python3
"""
Test specific scenarios that might cause second submission issues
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

def test_rapid_second_submission():
    """Test rapid second submission without delay"""
    print("🚀 Testing Rapid Second Submission (No Delay)")
    print("=" * 60)
    
    session = requests.Session()
    
    # First cycle
    csrf_token1 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Japan',
        'duration_days': '7',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing'],
        'temperature_f': '65.0',
        'user_id': 'rapid_test_1'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    checklist_id1 = extract_checklist_id(response1.text)
    
    # Add item and submit quickly
    headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload1 = {'action': 'add_item', 'item_name': 'Quick Item 1', 'category': 'PER', 'quantity': 1}
    session.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/", data=json.dumps(add_payload1), headers=headers1)
    
    submit_payload1 = {'user_id': 'rapid_test_1', 'comments': 'Rapid first submission', 'items_removed_count': 0}
    session.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/", data=json.dumps(submit_payload1), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token1})
    
    print("✅ First rapid cycle completed")
    
    # Second cycle immediately (no delay)
    csrf_token2 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic',
        'destination': 'Chicago',
        'duration_days': '3',
        'purpose': 'Business',
        'luggage_type': 'Checked',
        'activities': ['meetings'],
        'temperature_f': '50.0',
        'user_id': 'rapid_test_2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    checklist_id2 = extract_checklist_id(response2.text)
    
    # Add item and submit rapidly
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload2 = {'action': 'add_item', 'item_name': 'Quick Item 2', 'category': 'TRV', 'quantity': 1}
    add_response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/", data=json.dumps(add_payload2), headers=headers2)
    
    submit_payload2 = {'user_id': 'rapid_test_2', 'comments': 'Rapid second submission', 'items_removed_count': 0}
    submit_response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id2}/", data=json.dumps(submit_payload2), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token2})
    
    print(f"Second submission status: {submit_response2.status_code}")
    if submit_response2.status_code == 200:
        print("✅ Rapid second submission successful")
        return True
    else:
        print(f"❌ Rapid second submission failed: {submit_response2.text}")
        return False

def test_multiple_item_additions():
    """Test second submission with multiple item additions"""
    print("\n📝 Testing Multiple Item Additions Before Second Submission")
    print("=" * 60)
    
    session = requests.Session()
    
    # First cycle
    csrf_token1 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Spain',
        'duration_days': '6',
        'purpose': 'Leisure',
        'luggage_type': 'Carry-on',
        'activities': ['sightseeing', 'photography'],
        'temperature_f': '78.0',
        'user_id': 'multi_item_test_1'
    }
    
    response1 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    checklist_id1 = extract_checklist_id(response1.text)
    
    # Add one item and submit
    headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload1 = {'action': 'add_item', 'item_name': 'Spanish Dictionary', 'category': 'DOC', 'quantity': 1}
    session.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/", data=json.dumps(add_payload1), headers=headers1)
    
    submit_payload1 = {'user_id': 'multi_item_test_1', 'comments': 'First submission with one item', 'items_removed_count': 0}
    session.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/", data=json.dumps(submit_payload1), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token1})
    
    print("✅ First cycle with single item completed")
    
    # Second cycle with multiple items
    time.sleep(1)
    csrf_token2 = get_csrf_token(session, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic',
        'destination': 'Miami',
        'duration_days': '5',
        'purpose': 'Family',
        'luggage_type': 'Checked',
        'activities': ['beach', 'swimming'],
        'temperature_f': '85.0',
        'user_id': 'multi_item_test_2'
    }
    
    response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    checklist_id2 = extract_checklist_id(response2.text)
    
    # Add MULTIPLE items to second checklist
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    items_to_add = [
        {'action': 'add_item', 'item_name': 'Beach Umbrella', 'category': 'ACT', 'quantity': 1},
        {'action': 'add_item', 'item_name': 'Waterproof Phone Case', 'category': 'ELE', 'quantity': 1},
        {'action': 'add_item', 'item_name': 'Beach Towel Extra', 'category': 'PER', 'quantity': 2}
    ]
    
    for i, item in enumerate(items_to_add, 1):
        print(f"Adding item {i}: {item['item_name']}")
        add_response = session.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/", data=json.dumps(item), headers=headers2)
        if add_response.status_code != 200:
            print(f"❌ Failed to add item {i}: {add_response.status_code}")
            return False
        time.sleep(0.3)  # Small delay between additions
    
    print("✅ Added multiple items to second checklist")
    
    # Submit second checklist with multiple additions
    submit_payload2 = {'user_id': 'multi_item_test_2', 'comments': 'Second submission with multiple items', 'items_removed_count': 0}
    submit_response2 = session.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id2}/", data=json.dumps(submit_payload2), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token2})
    
    print(f"Second submission with multiple items status: {submit_response2.status_code}")
    if submit_response2.status_code == 200:
        try:
            result = submit_response2.json()
            if result.get('success'):
                print(f"✅ Multiple items second submission successful")
                print(f"   Stats: {result.get('stats', {})}")
                return True
            else:
                print(f"❌ Multiple items submission returned failure: {result}")
                return False
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON from multiple items submission: {submit_response2.text}")
            return False
    else:
        print(f"❌ Multiple items second submission failed: {submit_response2.text}")
        return False

def test_different_browsers_simulation():
    """Test with different session cookies to simulate different browsers"""
    print("\n🌐 Testing Different Session Simulation")
    print("=" * 60)
    
    # First session (simulate first browser)
    session1 = requests.Session()
    
    csrf_token1 = get_csrf_token(session1, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data1 = {
        'csrfmiddlewaretoken': csrf_token1,
        'travel_type': 'International',
        'destination': 'Thailand',
        'duration_days': '8',
        'purpose': 'Leisure',
        'luggage_type': 'Checked',
        'activities': ['beach', 'sightseeing'],
        'temperature_f': '88.0',
        'user_id': 'session1_test'
    }
    
    response1 = session1.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data1)
    checklist_id1 = extract_checklist_id(response1.text)
    
    # Add item and submit with first session
    headers1 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token1,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload1 = {'action': 'add_item', 'item_name': 'Thai Phrase Book', 'category': 'DOC', 'quantity': 1}
    session1.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id1}/", data=json.dumps(add_payload1), headers=headers1)
    
    submit_payload1 = {'user_id': 'session1_test', 'comments': 'First browser submission', 'items_removed_count': 0}
    session1.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id1}/", data=json.dumps(submit_payload1), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token1})
    
    print("✅ First session completed")
    
    # Second session (simulate second browser/user)
    session2 = requests.Session()  # Fresh session
    
    csrf_token2 = get_csrf_token(session2, f"{DEPLOYED_URL}/packing_checklist/generate/")
    form_data2 = {
        'csrfmiddlewaretoken': csrf_token2,
        'travel_type': 'Domestic',
        'destination': 'Seattle',
        'duration_days': '4',
        'purpose': 'Business',
        'luggage_type': 'Carry-on',
        'activities': ['meetings'],
        'temperature_f': '55.0',
        'user_id': 'session2_test'
    }
    
    response2 = session2.post(f"{DEPLOYED_URL}/packing_checklist/generate/", data=form_data2)
    checklist_id2 = extract_checklist_id(response2.text)
    
    # Add item and submit with second session
    headers2 = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token2,
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    add_payload2 = {'action': 'add_item', 'item_name': 'Rain Jacket', 'category': 'CLO', 'quantity': 1}
    add_response2 = session2.post(f"{DEPLOYED_URL}/packing_checklist/edit/{checklist_id2}/", data=json.dumps(add_payload2), headers=headers2)
    
    submit_payload2 = {'user_id': 'session2_test', 'comments': 'Second browser submission', 'items_removed_count': 0}
    submit_response2 = session2.post(f"{DEPLOYED_URL}/packing_checklist/submit/{checklist_id2}/", data=json.dumps(submit_payload2), headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token2})
    
    print(f"Second session submission status: {submit_response2.status_code}")
    if submit_response2.status_code == 200:
        print("✅ Different session submission successful")
        return True
    else:
        print(f"❌ Different session submission failed: {submit_response2.text}")
        return False

def main():
    print("🔍 TESTING SPECIFIC SECOND SUBMISSION SCENARIOS")
    print("Looking for edge cases that might cause the issues you mentioned")
    
    results = {
        'rapid': test_rapid_second_submission(),
        'multiple_items': test_multiple_item_additions(),
        'different_sessions': test_different_browsers_simulation()
    }
    
    print(f"\n" + "=" * 60)
    print("📊 SPECIFIC SCENARIO TEST RESULTS:")
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    print(f"\nOverall: {passed_tests}/{total_tests} scenario tests passed")
    
    if passed_tests < total_tests:
        print("\n❌ Some specific scenarios failed - issues identified!")
    else:
        print("\n✅ All specific scenarios passed")
        print("If you're still experiencing issues, please provide more specific details about:")
        print("- What error messages you see")
        print("- At which exact step the problem occurs")
        print("- What browser you're using")
        print("- Any console error messages")

if __name__ == "__main__":
    main()
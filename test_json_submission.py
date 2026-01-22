#!/usr/bin/env python3
"""
Test JSON submission to debug the 500 error
"""
import requests
import json
import re
from bs4 import BeautifulSoup

def test_json_submission():
    session = requests.Session()
    
    # Step 1: Get initial page and CSRF token
    print("Getting initial page...")
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    print(f"CSRF token: {csrf_token[:20]}...")
    
    # Step 2: Generate checklist
    print("Generating checklist...")
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Tokyo',
        'duration_days': 5,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': []
    }
    
    checklist_response = session.post('http://localhost:8081/packing_checklist/generate/', data=form_data)
    print(f"Checklist generation status: {checklist_response.status_code}")
    
    # Step 3: Extract checklist ID with multiple patterns
    content = checklist_response.text
    patterns = [
        r'checklistId["\']?\s*[:=]\s*["\']([\w-]+)["\']',
        r'currentChecklistId["\']?\s*[:=]\s*["\']([\w-]+)["\']',
        r'submit/([\w-]+)/',
        r'checklist_id["\']?\s*[:=]\s*["\']([\w-]+)["\']'
    ]
    
    checklist_id = None
    for pattern in patterns:
        matches = re.findall(pattern, content)
        if matches:
            checklist_id = matches[0]
            print(f"Found checklist ID using pattern '{pattern}': {checklist_id}")
            break
    
    if not checklist_id:
        print("Could not find checklist ID in response")
        # Save the response to examine it
        with open('debug_response.html', 'w') as f:
            f.write(content)
        print("Saved response to debug_response.html for inspection")
        return False
    
    # Step 4: Test JSON submission
    print(f"Testing JSON submission to checklist {checklist_id}")
    
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'selected_items': [
            {
                'item_id': 'CUSTOM-JOURNAL',
                'name': 'Travel Journal',
                'quantity': 1,
                'priority': 1,
                'packed': False,
                'user_added': True,
                'category': 'TRV',
                'reasons': 'Custom travel item'
            },
            {
                'item_id': 'DOC-PASSPORT',
                'name': 'Passport',
                'quantity': 1,
                'priority': 2,
                'packed': False,
                'reasons': 'International travel document'
            }
        ]
    }
    
    # Try JSON submission with proper headers
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'Referer': checklist_response.url
    }
    
    submission_response = session.post(
        f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
        json=submission_data,
        headers=headers
    )
    
    print(f"JSON submission status: {submission_response.status_code}")
    
    if submission_response.status_code == 200:
        print("✅ JSON submission successful!")
        try:
            response_data = submission_response.json()
            print(f"Response: {json.dumps(response_data, indent=2)}")
        except:
            print(f"HTML response: {submission_response.text[:300]}...")
    else:
        print(f"❌ JSON submission failed")
        print(f"Response headers: {dict(submission_response.headers)}")
        print(f"Response: {submission_response.text[:500]}")
    
    return submission_response.status_code == 200

if __name__ == "__main__":
    success = test_json_submission()
    print(f"\nTest result: {'SUCCESS' if success else 'FAILED'}")
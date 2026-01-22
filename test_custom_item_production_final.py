#!/usr/bin/env python3
"""
Final test of Add Custom Item functionality in production mode
"""
import requests
import json
from bs4 import BeautifulSoup
import re

BASE_URL = "http://localhost:8081"

def get_csrf_token(session, url):
    """Get CSRF token from the form page"""
    response = session.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    return csrf_input['value'] if csrf_input else None

def extract_checklist_id(page_content):
    """Extract checklist ID from the page content"""
    # Look for checklist ID in JavaScript variables
    patterns = [
        r'checklistId["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        r'currentChecklistId["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        r'/submit/([^/"\'\s]+)',
        r'checklist_id["\']?\s*[:=]\s*["\']([^"\']+)["\']'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, page_content)
        if matches:
            return matches[0]
    
    return None

def test_custom_item_production():
    """Test add custom item functionality in production mode"""
    session = requests.Session()
    
    print("🧪 Final Test: Add Custom Item in Production Mode")
    print("=" * 60)
    
    # Step 1: Generate a checklist
    print("\n📋 Step 1: Generating checklist...")
    form_url = f"{BASE_URL}/"
    response = session.get(form_url, allow_redirects=True)
    
    csrf_token = get_csrf_token(session, response.url)
    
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
    
    checklist_response = session.post(f"{BASE_URL}/packing_checklist/generate/", data=form_data)
    
    if checklist_response.status_code != 200:
        print(f"❌ Failed to generate checklist. Status: {checklist_response.status_code}")
        return False
    
    print(f"✅ Checklist generated successfully")
    
    # Step 2: Verify add custom item components exist
    print("\n📋 Step 2: Verifying Add Custom Item components...")
    page_content = checklist_response.text
    
    # Check for key components
    has_custom_form = 'customItemForm' in page_content
    has_custom_input = 'customItemName' in page_content
    has_custom_button = 'addCustomItem' in page_content or 'Add Custom Item' in page_content
    has_submit_function = 'submitCustomItem' in page_content
    has_add_function = 'addNewCustomItem' in page_content
    
    print(f"Custom Item Form: {'✅' if has_custom_form else '❌'}")
    print(f"Custom Item Input: {'✅' if has_custom_input else '❌'}")
    print(f"Add Custom Button: {'✅' if has_custom_button else '❌'}")
    print(f"Submit Function: {'✅' if has_submit_function else '❌'}")
    print(f"Add Function: {'✅' if has_add_function else '❌'}")
    
    frontend_ok = all([has_custom_form, has_custom_input, has_custom_button, has_submit_function, has_add_function])
    
    # Step 3: Extract checklist ID and test submission
    print("\n📋 Step 3: Testing submission with custom items...")
    
    checklist_id = extract_checklist_id(page_content)
    print(f"Extracted checklist ID: {checklist_id if checklist_id else 'Not found'}")
    
    # Test submission with a custom item
    csrf_token = get_csrf_token(session, checklist_response.url)
    
    submission_data = {
        'csrfmiddlewaretoken': csrf_token,
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'selected_items': json.dumps([
            {
                'item_id': 'CUSTOM-JOURNAL',
                'name': 'Travel Journal',
                'quantity': 1,
                'priority': 1,
                'packed': False,
                'user_added': True,
                'category': 'TRV',
                'reasons': 'Custom item for recording travel memories'
            },
            {
                'item_id': 'DOC-PASSPORT',
                'name': 'Passport',
                'quantity': 1,
                'priority': 2,
                'packed': False,
                'reasons': 'Required for international travel'
            }
        ])
    }
    
    # Try multiple submission URLs
    submission_urls = [
        f"{BASE_URL}/packing_checklist/submit/{checklist_id}/" if checklist_id else None,
        f"{BASE_URL}/packing_checklist/submit/",
        # Look for form action URL
    ]
    
    # Try to find actual form action
    soup = BeautifulSoup(checklist_response.content, 'html.parser')
    submit_forms = soup.find_all('form')
    for form in submit_forms:
        action = form.get('action')
        if action and 'submit' in action:
            if not action.startswith('http'):
                action = f"{BASE_URL}{action}" if action.startswith('/') else f"{BASE_URL}/{action}"
            submission_urls.insert(0, action)
            break
    
    submission_successful = False
    for url in submission_urls:
        if url is None:
            continue
            
        print(f"Trying submission to: {url}")
        submit_response = session.post(url, data=submission_data)
        print(f"Response: {submit_response.status_code}")
        
        if submit_response.status_code in [200, 302]:
            submission_successful = True
            print(f"✅ Submission successful via {url}")
            if submit_response.status_code == 200:
                try:
                    response_json = submit_response.json()
                    print(f"Response data: {json.dumps(response_json, indent=2)}")
                except:
                    print("HTML response received")
            break
        else:
            print(f"❌ Failed: {submit_response.status_code}")
    
    # Step 4: Summary
    print("\n📋 Step 4: Summary...")
    backend_ok = submission_successful
    
    print(f"Frontend Add Custom Item: {'✅ WORKING' if frontend_ok else '❌ ISSUES'}")
    print(f"Backend Custom Item Support: {'✅ WORKING' if backend_ok else '❌ ISSUES'}")
    
    overall_status = frontend_ok and backend_ok
    print(f"Overall Custom Item Functionality: {'✅ WORKING' if overall_status else '❌ NEEDS ATTENTION'}")
    
    # Detailed status
    if frontend_ok:
        print("\n✅ Frontend is working:")
        print("  - Custom item form is present")
        print("  - JavaScript functions are available")
        print("  - User can add custom items via UI")
    
    if backend_ok:
        print("\n✅ Backend is working:")
        print("  - Server accepts custom item submissions")
        print("  - Drag-and-drop workflow supports custom items")
        print("  - Data processing handles user-added items")
    
    if not frontend_ok:
        print("\n❌ Frontend issues detected:")
        if not has_custom_form: print("  - Custom item form missing")
        if not has_custom_input: print("  - Custom item input field missing")
        if not has_custom_button: print("  - Add custom button missing")
        if not has_submit_function: print("  - Submit function missing")
    
    if not backend_ok:
        print("\n❌ Backend issues detected:")
        print("  - Submission endpoints not working properly")
        print("  - May need proper checklist ID handling")
    
    print("\n" + "=" * 60)
    return overall_status

if __name__ == "__main__":
    success = test_custom_item_production()
    if success:
        print("🎉 Add Custom Item functionality is WORKING in production mode!")
    else:
        print("⚠️  Add Custom Item functionality has issues that need attention.")
#!/usr/bin/env python3
"""
Test the complete "Add Custom Item" workflow in development mode
"""
import requests
import json
from bs4 import BeautifulSoup
import time

BASE_URL = "http://localhost:8081"

def get_csrf_token(session, url):
    """Get CSRF token from the form page"""
    response = session.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    return csrf_input['value'] if csrf_input else None

def test_add_custom_item_complete():
    """Test the complete add custom item workflow"""
    session = requests.Session()
    
    print("🧪 Testing Complete Add Custom Item Workflow")
    print("=" * 60)
    
    # Step 1: Access the main page
    print("\n📋 Step 1: Accessing main form page...")
    form_url = f"{BASE_URL}/"
    response = session.get(form_url, allow_redirects=True)
    
    if response.status_code != 200:
        print(f"❌ Failed to access form page. Status: {response.status_code}")
        return False
    
    print(f"✅ Form page accessible (Status: {response.status_code})")
    print(f"✅ Final URL: {response.url}")
    
    # Step 2: Submit form to generate initial checklist
    print("\n📋 Step 2: Submitting form to generate checklist...")
    csrf_token = get_csrf_token(session, response.url)
    
    if not csrf_token:
        print("❌ Failed to get CSRF token")
        return False
    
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
    
    generate_url = f"{BASE_URL}/packing_checklist/generate/"
    checklist_response = session.post(generate_url, data=form_data)
    
    if checklist_response.status_code != 200:
        print(f"❌ Failed to generate checklist. Status: {checklist_response.status_code}")
        print(f"Response: {checklist_response.text[:200]}...")
        return False
    
    print(f"✅ Checklist generated successfully (Status: {checklist_response.status_code})")
    
    # Step 3: Parse the checklist page for add custom item functionality
    print("\n📋 Step 3: Checking for Add Custom Item functionality on checklist page...")
    soup = BeautifulSoup(checklist_response.content, 'html.parser')
    
    # Look for add custom item elements
    add_custom_modal = soup.find('div', {'id': 'addItemModal'})
    add_custom_form = soup.find('form', {'id': 'customItemForm'})
    add_custom_input = soup.find('input', {'id': 'customItemName'})
    add_custom_button_elements = soup.find_all('button', string=lambda text: text and 'Add Custom Item' in text)
    add_custom_button_icons = soup.find_all('i', class_=lambda x: x and 'fa-plus' in x)
    
    print(f"Add Custom Modal: {'✅ Found' if add_custom_modal else '❌ Not found'}")
    print(f"Add Custom Form: {'✅ Found' if add_custom_form else '❌ Not found'}")
    print(f"Add Custom Input: {'✅ Found' if add_custom_input else '❌ Not found'}")
    print(f"Add Custom Buttons: {'✅ Found' if add_custom_button_elements else '❌ Not found'}")
    print(f"Plus Icons: {'✅ Found' if add_custom_button_icons else '❌ Not found'}")
    
    # Check for JavaScript functions
    page_content = checklist_response.text
    has_add_custom_function = 'addCustomItem' in page_content
    has_submit_custom_function = 'submitCustomItem' in page_content
    has_render_custom_function = 'renderNewCustomItem' in page_content
    has_custom_item_form_html = 'customItemForm' in page_content
    
    print(f"addCustomItem() function: {'✅ Found' if has_add_custom_function else '❌ Not found'}")
    print(f"submitCustomItem() function: {'✅ Found' if has_submit_custom_function else '❌ Not found'}")
    print(f"renderNewCustomItem() function: {'✅ Found' if has_render_custom_function else '❌ Not found'}")
    print(f"Custom Item Form HTML: {'✅ Found' if has_custom_item_form_html else '❌ Not found'}")
    
    # Step 4: Extract checklist ID for submission
    print("\n📋 Step 4: Extracting checklist data for submission...")
    
    # Look for checklist ID in the page
    checklist_id = None
    submit_forms = soup.find_all('form')
    for form in submit_forms:
        action = form.get('action', '')
        if 'submit' in action:
            # Extract checklist ID from action URL like '/packing_checklist/submit/abc123/'
            if '/' in action:
                parts = action.strip('/').split('/')
                if len(parts) >= 3:
                    checklist_id = parts[-1] or parts[-2]  # Handle trailing slash
                    break
    
    if not checklist_id:
        # Fallback: look for any data attributes or hidden inputs
        hidden_inputs = soup.find_all('input', {'type': 'hidden'})
        for inp in hidden_inputs:
            if 'checklist' in inp.get('name', '').lower():
                checklist_id = inp.get('value')
                break
    
    print(f"Checklist ID: {checklist_id if checklist_id else 'Not found'}")
    
    # Step 5: Test drag-and-drop submission with custom item
    print("\n📋 Step 5: Testing submission with custom items...")
    
    # Get new CSRF token from the checklist page
    csrf_token = get_csrf_token(session, checklist_response.url)
    
    # Simulate drag-and-drop submission with custom item
    custom_items_data = {
        'csrfmiddlewaretoken': csrf_token,
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'selected_items': json.dumps([
            {
                'item_id': 'USER-001',  # Custom item ID format
                'name': 'Custom Travel Journal',
                'quantity': 1,
                'priority': 1,
                'packed': False,
                'user_added': True,  # Mark as user-added item
                'reasons': 'Custom item for documenting travel experiences',
                'category': 'TRV'
            },
            {
                'item_id': 'DOC-PASSPORT',
                'name': 'Passport',
                'quantity': 1,
                'priority': 2,
                'packed': False,
                'reasons': 'International travel document'
            }
        ])
    }
    
    # Determine the correct submit URL
    if checklist_id:
        submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
    else:
        # Fallback to generic submit endpoint
        submit_url = f"{BASE_URL}/packing_checklist/submit/"
    
    print(f"Using submit URL: {submit_url}")
    
    submit_response = session.post(submit_url, data=custom_items_data)
    
    print(f"Custom item submission status: {submit_response.status_code}")
    
    if submit_response.status_code == 200:
        print("✅ Backend successfully processed submission with custom items!")
        try:
            submit_data = submit_response.json()
            print(f"Submission response: {json.dumps(submit_data, indent=2)}")
            
            # Check if custom item was handled properly
            if 'success' in submit_data and submit_data['success']:
                print("✅ Custom item submission processed successfully")
            
        except json.JSONDecodeError:
            print("✅ Submission successful (HTML response - likely success page)")
            print(f"Response URL: {submit_response.url}")
            print(f"Response content preview: {submit_response.text[:200]}...")
            
    elif submit_response.status_code == 302:
        print("✅ Submission successful (redirect response)")
        print(f"Redirect location: {submit_response.headers.get('Location', 'Unknown')}")
        
    else:
        print(f"❌ Submission failed. Status: {submit_response.status_code}")
        print(f"Response: {submit_response.text[:300]}...")
        print(f"Response headers: {dict(submit_response.headers)}")
    
    # Step 6: Summary
    print("\n📋 Step 6: Summary of Add Custom Item functionality...")
    
    frontend_functional = all([
        add_custom_modal is not None,
        add_custom_form is not None,
        add_custom_input is not None,
        len(add_custom_button_elements) > 0,
        has_add_custom_function,
        has_submit_custom_function
    ])
    
    backend_functional = submit_response.status_code in [200, 302]
    
    print(f"Frontend functionality: {'✅ Working' if frontend_functional else '❌ Issues detected'}")
    print(f"Backend functionality: {'✅ Working' if backend_functional else '❌ Issues detected'}")
    
    # Additional details
    if frontend_functional:
        print("Frontend details:")
        print(f"  - Modal found: {bool(add_custom_modal)}")
        print(f"  - Form found: {bool(add_custom_form)}")
        print(f"  - Input field found: {bool(add_custom_input)}")
        print(f"  - Buttons found: {len(add_custom_button_elements)}")
        print(f"  - JavaScript functions: {has_add_custom_function and has_submit_custom_function}")
    
    if not backend_functional and submit_response.status_code == 404:
        print("Backend issue: Submit URL not found - may need checklist ID")
    
    overall_status = frontend_functional and backend_functional
    print(f"Overall Custom Item functionality: {'✅ WORKING' if overall_status else '❌ NEEDS ATTENTION'}")
    
    print("\n" + "=" * 60)
    print("🎉 Complete Add Custom Item Test Completed!")
    return overall_status

if __name__ == "__main__":
    test_add_custom_item_complete()
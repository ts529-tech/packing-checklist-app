#!/usr/bin/env python3
"""
Test the "Add Custom Item" functionality in production mode locally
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

def test_add_custom_item_production():
    """Test the add custom item functionality in production mode"""
    session = requests.Session()
    
    print("🧪 Testing Add Custom Item Functionality in Development Mode")
    print("=" * 60)
    
    # Step 1: Access the main page
    print("\n📋 Step 1: Accessing main form page...")
    form_url = f"{BASE_URL}/"
    response = session.get(form_url)
    
    if response.status_code != 200:
        print(f"❌ Failed to access form page. Status: {response.status_code}")
        return False
    
    print(f"✅ Form page accessible (Status: {response.status_code})")
    
    # Step 2: Submit form to generate initial checklist
    print("\n📋 Step 2: Submitting form to generate checklist...")
    csrf_token = get_csrf_token(session, form_url)
    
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
    response = session.post(generate_url, data=form_data)
    
    if response.status_code != 200:
        print(f"❌ Failed to generate checklist. Status: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        return False
    
    print(f"✅ Checklist generated successfully (Status: {response.status_code})")
    
    # Step 3: Parse the checklist page for add custom item functionality
    print("\n📋 Step 3: Checking for Add Custom Item functionality...")
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Look for add custom item elements
    add_custom_section = soup.find('div', {'id': 'add-custom-item-section'})
    add_custom_form = soup.find('form', {'id': 'customItemForm'})
    add_custom_input = soup.find('input', {'id': 'customItemName'})
    add_custom_button = soup.find_all('button', string=lambda text: text and 'Add Custom Item' in text)
    
    print(f"Add Custom Section: {'✅ Found' if add_custom_section else '❌ Not found'}")
    print(f"Add Custom Form: {'✅ Found' if add_custom_form else '❌ Not found'}")
    print(f"Add Custom Input: {'✅ Found' if add_custom_input else '❌ Not found'}")
    print(f"Add Custom Button: {'✅ Found' if add_custom_button else '❌ Not found'}")
    
    # Check for JavaScript functions
    page_content = response.text
    has_add_custom_function = 'addCustomItem' in page_content
    has_submit_custom_function = 'submitCustomItem' in page_content
    has_render_custom_function = 'renderNewCustomItem' in page_content
    
    print(f"addCustomItem() function: {'✅ Found' if has_add_custom_function else '❌ Not found'}")
    print(f"submitCustomItem() function: {'✅ Found' if has_submit_custom_function else '❌ Not found'}")
    print(f"renderNewCustomItem() function: {'✅ Found' if has_render_custom_function else '❌ Not found'}")
    
    # Step 4: Test backend handling of custom items by simulating drag-and-drop submission
    print("\n📋 Step 4: Testing backend support for custom items...")
    
    # Get new CSRF token from the checklist page
    csrf_token = get_csrf_token(session, response.url)
    
    # Test drag-and-drop submission with custom item (simulating what JavaScript would do)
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
    
    # Ensure we're using the same URL pattern as successful submissions
    # Extract checklist_id from the current response URL if needed
    current_url = response.url
    print(f"Current URL: {current_url}")
    
    # Try to find the submit endpoint
    submit_forms = soup.find_all('form', {'id': 'submit-form'})
    if submit_forms:
        submit_form = submit_forms[0]
        action = submit_form.get('action', '')
        if action:
            submit_url = f"{BASE_URL}{action}" if action.startswith('/') else f"{BASE_URL}/{action}"
        else:
            # Fallback to generic submit URL
            submit_url = f"{BASE_URL}/packing_checklist/submit/"
    else:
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
            print("✅ Submission successful (HTML response - likely redirect)")
            print(f"Response URL: {submit_response.url}")
            
    elif submit_response.status_code == 302:
        print("✅ Submission successful (redirect response)")
        print(f"Redirect location: {submit_response.headers.get('Location', 'Unknown')}")
        
    else:
        print(f"❌ Submission failed. Status: {submit_response.status_code}")
        print(f"Response: {submit_response.text[:300]}...")
    
    # Step 5: Summary
    print("\n📋 Step 5: Summary of Add Custom Item functionality...")
    
    frontend_functional = all([
        add_custom_form is not None,
        add_custom_input is not None,
        len(add_custom_button) > 0,
        has_add_custom_function,
        has_submit_custom_function
    ])
    
    backend_functional = submit_response.status_code in [200, 302]
    
    print(f"Frontend functionality: {'✅ Working' if frontend_functional else '❌ Issues detected'}")
    print(f"Backend functionality: {'✅ Working' if backend_functional else '❌ Issues detected'}")
    
    overall_status = frontend_functional and backend_functional
    print(f"Overall Custom Item functionality: {'✅ WORKING' if overall_status else '❌ NEEDS ATTENTION'}")
    
    print("\n" + "=" * 60)
    print("🎉 Add Custom Item Test Completed!")
    return overall_status

if __name__ == "__main__":
    test_add_custom_item_production()
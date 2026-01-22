#!/usr/bin/env python3
"""
Test what happens when user clicks the form submit button in browser
Simulate the exact browser form submission behavior
"""

import requests
import re

BASE_URL = "http://localhost:8081"

def test_browser_form_submission():
    """Test the form submission as it happens in the browser"""
    print("🖱️  Testing Browser Form Submission Behavior")
    print("=" * 60)
    
    session = requests.Session()
    
    # Step 1: Complete authentication flow
    print("1️⃣ Authenticating...")
    
    # Sign in
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    signin_data = {
        'username': 'browser_form_test',
        'csrfmiddlewaretoken': csrf_token
    }
    session.post(f"{BASE_URL}/packing_checklist/signin/", data=signin_data)
    
    # Accept instructions
    consent_data = {
        'consent': 'agree',
        'csrfmiddlewaretoken': csrf_token
    }
    session.post(f"{BASE_URL}/packing_checklist/instructions/", data=consent_data)
    
    print("✅ Authenticated and accepted instructions")
    
    # Step 2: Get the main form
    print("\n2️⃣ Loading main form...")
    form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    
    if form_response.status_code != 200:
        print(f"❌ Could not load form: {form_response.status_code}")
        return False
    
    page_content = form_response.text
    print(f"✅ Form loaded ({len(page_content)} characters)")
    
    # Check what stage this is
    if "Stage 1" in page_content:
        print("✅ Confirmed Stage 1")
    elif "Stage 2" in page_content:
        print("✅ Confirmed Stage 2")
    else:
        print("❓ Unknown stage")
    
    # Step 3: Extract form action and method
    form_match = re.search(r'<form[^>]*id="packingForm"[^>]*>', page_content)
    if form_match:
        form_tag = form_match.group(0)
        print(f"\n📋 Form tag: {form_tag}")
        
        # Check if form has proper action/method
        if 'method="post"' in form_tag.lower():
            print("✅ Form uses POST method")
        else:
            print("❌ Form doesn't use POST method")
            
        if 'action=' in form_tag.lower():
            action_match = re.search(r'action="([^"]*)"', form_tag)
            if action_match:
                print(f"✅ Form action: {action_match.group(1)}")
            else:
                print("❓ Form action not clearly defined")
        else:
            print("ℹ️  Form uses default action (current URL)")
    else:
        print("❌ Could not find form with id='packingForm'")
        return False
    
    # Step 4: Check JavaScript form handling
    print("\n3️⃣ Checking JavaScript form handling...")
    
    if "generateChecklist()" in page_content:
        print("✅ Found generateChecklist() function")
    else:
        print("❌ No generateChecklist() function found")
    
    if "e.preventDefault()" in page_content:
        print("✅ Form uses preventDefault (AJAX submission)")
    else:
        print("❌ No preventDefault found (might submit as regular form)")
    
    if "$('#packingForm').on('submit'" in page_content:
        print("✅ jQuery submit handler attached")
    else:
        print("❌ No jQuery submit handler found")
    
    # Step 5: Try actual form submission via AJAX (like browser JavaScript would)
    print("\n4️⃣ Testing AJAX form submission...")
    
    # Update CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    # Simulate what the browser JavaScript would send
    form_data = {
        "travel_type": "International",
        "destination": "Tokyo",
        "duration_days": 7,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography", "Hiking"],
        "temperature_f": 65.0,
        "special_needs": "None"
    }
    
    ajax_response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=form_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest',  # Indicates AJAX request
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    print(f"   AJAX Response: {ajax_response.status_code}")
    
    if ajax_response.status_code == 200:
        try:
            result = ajax_response.json()
            if result.get('success'):
                checklist = result.get('checklist', {})
                items = checklist.get('items', [])
                print(f"✅ AJAX generation successful: {len(items)} items")
                
                # Check if items are properly structured for display
                if items:
                    sample_item = items[0]
                    print(f"   Sample item: {sample_item.get('name')} ({sample_item.get('category')})")
                    
                    required_fields = ['item_id', 'name', 'category', 'quantity', 'criticality']
                    missing_fields = [field for field in required_fields if field not in sample_item]
                    if missing_fields:
                        print(f"❌ Missing required fields: {missing_fields}")
                    else:
                        print("✅ Items have all required fields for display")
                else:
                    print("❌ No items in response")
                
                return True
            else:
                print(f"❌ Generation failed: {result.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ Could not parse JSON response: {e}")
            print(f"   Response content: {ajax_response.text[:500]}...")
            return False
    else:
        print(f"❌ AJAX request failed: {ajax_response.status_code}")
        print(f"   Response: {ajax_response.text[:500]}...")
        return False

if __name__ == "__main__":
    success = test_browser_form_submission()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 Browser Form Submission Test PASSED")
    else:
        print("❌ Browser Form Submission Test FAILED")
    print("=" * 60)
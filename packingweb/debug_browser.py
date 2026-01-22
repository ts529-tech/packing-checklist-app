#!/usr/bin/env python3
"""
Simple script to test browser behavior 
"""

import requests
import json

BASE_URL = "http://localhost:8081"

def test_browser_page():
    """Test what the browser page returns"""
    print("🌐 Testing browser page content...")
    
    session = requests.Session()
    
    # Sign in first
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    if signin_response.status_code != 200:
        print(f"❌ Could not load signin page: {signin_response.status_code}")
        return
        
    # Extract CSRF
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    # Sign in
    signin_data = {
        'username': 'debug_user',
        'csrfmiddlewaretoken': csrf_token
    }
    
    signin_response = session.post(
        f"{BASE_URL}/packing_checklist/signin/",
        data=signin_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/signin/"}
    )
    
    if signin_response.status_code not in [200, 302]:
        print(f"❌ Signin failed: {signin_response.status_code}")
        return
    
    print("✅ Signed in successfully")
    
    # Get the instructions page
    instructions_response = session.get(f"{BASE_URL}/packing_checklist/instructions/")
    if instructions_response.status_code != 200:
        print(f"❌ Could not load instructions: {instructions_response.status_code}")
        return
    
    # Accept consent 
    consent_data = {
        'consent': 'accept',
        'csrfmiddlewaretoken': csrf_token
    }
    
    consent_response = session.post(
        f"{BASE_URL}/packing_checklist/instructions/",
        data=consent_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/instructions/"}
    )
    
    if consent_response.status_code not in [200, 302]:
        print(f"❌ Consent failed: {consent_response.status_code}")
        return
    
    print("✅ Accepted instructions")
    
    # Get the main form page
    form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    if form_response.status_code != 200:
        print(f"❌ Could not load form page: {form_response.status_code}")
        return
    
    print("✅ Loaded form page successfully")
    
    # Look for saved_form_data in the page content
    page_content = form_response.text
    
    # Find the saved_form_data JavaScript variable
    import re
    saved_data_match = re.search(r'const savedFormData = ({[^;]+});', page_content)
    if saved_data_match:
        saved_data_str = saved_data_match.group(1)
        print(f"\n📋 Found savedFormData in page: {saved_data_str}")
        
        try:
            saved_data = json.loads(saved_data_str)
            print(f"   • Keys in savedFormData: {list(saved_data.keys())}")
            print(f"   • Length: {len(saved_data)}")
            print(f"   • Condition (length > 2): {len(saved_data) > 2}")
        except json.JSONDecodeError as e:
            print(f"   • Could not parse as JSON: {e}")
    else:
        print("\n❌ Could not find savedFormData in page content")
        
        # Look for any form data patterns
        form_data_matches = re.findall(r'saved_form_data[^}]+}', page_content)
        if form_data_matches:
            print(f"   Found form data patterns: {form_data_matches[:2]}")
    
    # Look for random input generation
    if "generateRandomInputs()" in page_content:
        print("\n✅ Found generateRandomInputs() call in page")
    else:
        print("\n❌ No generateRandomInputs() call found in page")
        
        # Check if the function definition exists
        if "function generateRandomInputs()" in page_content:
            print("   ✅ But generateRandomInputs function definition found")
        else:
            print("   ❌ No generateRandomInputs function definition found")
    
    # Look for condition check
    if "hasSavedInputs" in page_content:
        condition_match = re.search(r'const hasSavedInputs = ([^;]+);', page_content)
        if condition_match:
            print(f"\n📊 Found condition: {condition_match.group(1)}")
    else:
        print("\n❌ No hasSavedInputs variable found")
        
    # Look for script errors
    if "<script>" in page_content:
        print(f"\n📜 Found {page_content.count('<script>')} script tags")
        
        # Look for any JavaScript error patterns
        if "SyntaxError" in page_content:
            print("   ⚠️  Found SyntaxError in page")
        if "ReferenceError" in page_content:
            print("   ⚠️  Found ReferenceError in page")
    
    # Look for Django template rendering issues
    if "saved_form_data" in page_content:
        print(f"\n🔧 Found {page_content.count('saved_form_data')} occurrences of saved_form_data")
    
    return True

if __name__ == "__main__":
    test_browser_page()
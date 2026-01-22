#!/usr/bin/env python3
"""
Debug the consent processing issue
"""

import requests

BASE_URL = "http://localhost:8081"

def debug_consent_flow():
    """Debug what's happening with consent processing"""
    print("🔍 Debugging Consent Flow")
    print("=" * 40)
    
    session = requests.Session()
    
    # Sign in
    print("\n1. Signing in...")
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    signin_data = {
        'username': 'debug_consent_user',
        'csrfmiddlewaretoken': csrf_token
    }
    
    signin_response = session.post(
        f"{BASE_URL}/packing_checklist/signin/",
        data=signin_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/signin/"}
    )
    
    print(f"   Signin response: {signin_response.status_code}")
    
    # Check instructions page
    print("\n2. Getting instructions page...")
    instructions_response = session.get(f"{BASE_URL}/packing_checklist/instructions/")
    print(f"   Instructions GET: {instructions_response.status_code}")
    
    # Try consent
    print("\n3. Submitting consent...")
    consent_data = {
        'consent': 'agree',
        'csrfmiddlewaretoken': csrf_token
    }
    
    consent_response = session.post(
        f"{BASE_URL}/packing_checklist/instructions/",
        data=consent_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/instructions/"}
    )
    
    print(f"   Consent POST: {consent_response.status_code}")
    print(f"   Response headers: {dict(consent_response.headers)}")
    
    if consent_response.status_code == 200:
        print("   Response content preview:")
        content = consent_response.text[:500]
        print(f"   {content[:200]}...")
        
        # Check if it contains success/error messages
        if "declined" in content:
            print("   ⚠️  Seems to show decline message")
        elif "agree" in content:
            print("   ⚠️  Still showing consent form")
        else:
            print("   ❓ Unknown page content")
    
    # Try accessing generate page directly
    print("\n4. Trying to access generate page...")
    generate_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    print(f"   Generate page: {generate_response.status_code}")
    
    if generate_response.status_code == 302:
        print(f"   Redirected to: {generate_response.headers.get('Location', 'Unknown')}")
    
    return consent_response.status_code == 302

if __name__ == "__main__":
    debug_consent_flow()
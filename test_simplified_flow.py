#!/usr/bin/env python3
"""
Test the simplified flow: Instructions -> Generate
"""

import requests
import time

BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_simplified_flow():
    """Test the simplified instructions -> generate flow"""
    print("🎯 Testing Simplified Flow (No Signin)")
    print("=" * 45)
    
    session = requests.Session()
    
    # Step 1: Access root URL (should redirect to instructions)
    print("1️⃣ Accessing root URL...")
    root_response = session.get(f"{BASE_URL}/", allow_redirects=True)
    print(f"   Final URL: {root_response.url}")
    print(f"   Status: {root_response.status_code}")
    
    if 'instructions' not in root_response.url:
        print("❌ Root URL should redirect to instructions")
        return False
    
    # Step 2: Get instructions page
    print("2️⃣ Loading instructions page...")
    instructions_response = session.get(f"{BASE_URL}/packing_checklist/instructions/")
    print(f"   Status: {instructions_response.status_code}")
    
    if instructions_response.status_code != 200:
        print("❌ Failed to load instructions")
        return False
    
    # Step 3: Submit consent with CSRF token
    print("3️⃣ Submitting consent...")
    
    # Extract CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    consent_data = {'consent': 'agree'}
    if csrf_token:
        consent_data['csrfmiddlewaretoken'] = csrf_token
        print(f"   Using CSRF token: {csrf_token[:10]}...")
    
    consent_result = session.post(
        f"{BASE_URL}/packing_checklist/instructions/",
        data=consent_data,
        allow_redirects=False
    )
    
    print(f"   POST Status: {consent_result.status_code}")
    
    if consent_result.status_code == 302:
        redirect_url = consent_result.headers.get('Location', '')
        print(f"   Redirect to: {redirect_url}")
        
        if 'generate' in redirect_url:
            print("✅ Consent successful!")
            
            # Step 4: Access generate page
            print("4️⃣ Accessing generate page...")
            generate_response = session.get(f"{BASE_URL}{redirect_url}")
            print(f"   Generate page status: {generate_response.status_code}")
            
            if generate_response.status_code == 200:
                print("✅ Generate page loaded!")
                
                # Step 5: Try instructions again (should redirect to generate)
                print("5️⃣ Trying instructions again (should skip)...")
                instructions_again = session.get(
                    f"{BASE_URL}/packing_checklist/instructions/", 
                    allow_redirects=False
                )
                print(f"   Status: {instructions_again.status_code}")
                
                if instructions_again.status_code == 302:
                    skip_redirect = instructions_again.headers.get('Location', '')
                    print(f"   Skipped to: {skip_redirect}")
                    if 'generate' in skip_redirect:
                        print("✅ Instructions properly skipped after consent!")
                        return True
                    else:
                        print("⚠️ Unexpected redirect after consent")
                        return False
                else:
                    print("⚠️ Instructions not skipped - should redirect")
                    return False
            else:
                print(f"❌ Generate page failed: {generate_response.status_code}")
                return False
        else:
            print(f"⚠️ Unexpected redirect: {redirect_url}")
            return False
    else:
        print(f"❌ Consent submission failed: {consent_result.status_code}")
        return False

if __name__ == "__main__":
    success = test_simplified_flow()
    print("\n" + "=" * 45)
    if success:
        print("🎉 Simplified Flow Test PASSED")
        print("✅ Instructions -> Generate flow works!")
        print("✅ One-time instructions properly implemented!")
    else:
        print("❌ Simplified Flow Test FAILED")
    print("=" * 45)
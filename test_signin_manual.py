#!/usr/bin/env python3
"""
Manual signin test to verify the fix is working
"""

import requests
import time

BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_manual_signin():
    """Test signin with proper CSRF handling"""
    print("🔐 Testing Manual Signin")
    print("=" * 40)
    
    session = requests.Session()
    username = f'manual_test_{int(time.time())}'
    
    # Step 1: Get signin page and CSRF token
    print("1️⃣ Getting signin page...")
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    print(f"   GET Status: {signin_response.status_code}")
    
    if signin_response.status_code != 200:
        print("❌ Failed to load signin page")
        return False
    
    # Extract CSRF token from cookies
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    if not csrf_token:
        print("❌ No CSRF token found")
        return False
    
    print(f"   ✅ CSRF Token: {csrf_token[:10]}...")
    
    # Step 2: Submit signin
    print("2️⃣ Submitting signin...")
    signin_data = {
        'username': username,
        'csrfmiddlewaretoken': csrf_token
    }
    
    signin_result = session.post(
        f"{BASE_URL}/packing_checklist/signin/",
        data=signin_data,
        allow_redirects=False  # Don't follow redirects to see actual status
    )
    
    print(f"   POST Status: {signin_result.status_code}")
    
    if signin_result.status_code == 302:
        redirect_url = signin_result.headers.get('Location', '')
        print(f"   ✅ Redirect to: {redirect_url}")
        
        if 'instructions' in redirect_url or 'generate' in redirect_url:
            print("✅ Signin successful!")
            return True
        else:
            print(f"⚠️ Unexpected redirect: {redirect_url}")
            return False
            
    elif signin_result.status_code == 200:
        print("⚠️ Got 200 instead of redirect - check response")
        content = signin_result.text
        if 'error' in content.lower():
            print("❌ Error message in response")
            return False
        else:
            print("ℹ️ No redirect but no error - signin may have worked")
            return True
    else:
        print(f"❌ Unexpected status: {signin_result.status_code}")
        return False

if __name__ == "__main__":
    success = test_manual_signin()
    print("\n" + "=" * 40)
    if success:
        print("🎉 Manual Signin Test PASSED")
    else:
        print("❌ Manual Signin Test FAILED")
    print("=" * 40)
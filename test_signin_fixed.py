#!/usr/bin/env python3
"""
Test signin after admin dependency fix
"""

import requests
import time

BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_signin_app_engine():
    """Test signin on App Engine after admin fix"""
    print("🔧 Testing Signin After Admin Fix")
    print("=" * 50)
    
    session = requests.Session()
    username = f'admin_fix_test_{int(time.time())}'
    
    # Step 1: Get signin page
    print("1️⃣ Getting signin page...")
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    print(f"   GET Status: {signin_response.status_code}")
    
    if signin_response.status_code != 200:
        print("❌ Failed to load signin page")
        return False
    
    # Extract CSRF token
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
        allow_redirects=False
    )
    
    print(f"   POST Status: {signin_result.status_code}")
    
    if signin_result.status_code == 302:
        redirect_url = signin_result.headers.get('Location', '')
        print(f"   ✅ Redirect to: {redirect_url}")
        
        if 'instructions' in redirect_url or 'generate' in redirect_url:
            print("✅ Signin successful!")
            
            # Test that we can access the redirected page
            follow_response = session.get(f"{BASE_URL}{redirect_url}")
            print(f"   Follow redirect status: {follow_response.status_code}")
            return follow_response.status_code == 200
        else:
            print(f"⚠️ Unexpected redirect: {redirect_url}")
            return False
            
    elif signin_result.status_code == 200:
        # Check if it's the success message from basic HttpResponse
        content = signin_result.text
        if 'SUCCESS:' in content and 'Welcome' in content:
            print("✅ Signin successful (basic response mode)")
            return True
        else:
            print("❌ Got 200 but no success indicator")
            print(f"Response content: {content[:200]}...")
            return False
    else:
        print(f"❌ Unexpected status: {signin_result.status_code}")
        if signin_result.status_code == 500:
            print("💥 500 error - Admin dependency still causing issues")
        return False

if __name__ == "__main__":
    success = test_signin_app_engine()
    print("\n" + "=" * 50)
    if success:
        print("🎉 App Engine Signin Test PASSED")
    else:
        print("❌ App Engine Signin Test FAILED")
    print("=" * 50)
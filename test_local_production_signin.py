#!/usr/bin/env python3
"""
Test signin in local production mode to isolate the issue
"""

import requests
import time

LOCAL_URL = "http://localhost:8081"

def test_local_production_signin():
    """Test signin on local production server"""
    print("🏠 Testing Local Production Signin")
    print("=" * 40)
    
    session = requests.Session()
    username = f'local_prod_test_{int(time.time())}'
    
    # Step 1: Get signin page
    print("1️⃣ Getting signin page...")
    try:
        signin_response = session.get(f"{LOCAL_URL}/packing_checklist/signin/")
        print(f"   GET Status: {signin_response.status_code}")
        
        if signin_response.status_code != 200:
            print("❌ Failed to load signin page")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to local server - is it running?")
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
        f"{LOCAL_URL}/packing_checklist/signin/",
        data=signin_data,
        allow_redirects=False
    )
    
    print(f"   POST Status: {signin_result.status_code}")
    
    if signin_result.status_code == 302:
        redirect_url = signin_result.headers.get('Location', '')
        print(f"   ✅ Redirect to: {redirect_url}")
        print("✅ Local production signin successful!")
        return True
    elif signin_result.status_code == 200:
        content = signin_result.text
        if 'SUCCESS:' in content:
            print("✅ Local production signin successful (basic response)!")
            return True
        else:
            print("❌ Got 200 but signin failed")
            print(f"Response content: {content[:200]}...")
            return False
    else:
        print(f"❌ Unexpected status: {signin_result.status_code}")
        return False

if __name__ == "__main__":
    success = test_local_production_signin()
    print("\n" + "=" * 40)
    if success:
        print("🎉 Local Production Signin Test PASSED")
    else:
        print("❌ Local Production Signin Test FAILED")
    print("=" * 40)
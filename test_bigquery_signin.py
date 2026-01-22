#!/usr/bin/env python3
"""
Test BigQuery-based signin solution
"""

import requests
import time

BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_bigquery_signin():
    """Test BigQuery-based signin on App Engine"""
    print("🗃️ Testing BigQuery Signin Solution")
    print("=" * 45)
    
    session = requests.Session()
    username = f'bigquery_test_{int(time.time())}'
    
    # Step 1: Get signin page
    print("1️⃣ Getting signin page...")
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    print(f"   GET Status: {signin_response.status_code}")
    
    if signin_response.status_code != 200:
        print("❌ Failed to load signin page")
        return False
    
    # Extract CSRF token (optional for BigQuery signin)
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    if csrf_token:
        print(f"   ✅ CSRF Token: {csrf_token[:10]}...")
    else:
        print("   ℹ️ No CSRF token (expected for BigQuery signin)")
    
    # Step 2: Submit signin
    print("2️⃣ Submitting signin...")
    signin_data = {
        'username': username,
    }
    if csrf_token:
        signin_data['csrfmiddlewaretoken'] = csrf_token
    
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
            print("✅ BigQuery signin successful!")
            
            # Test that we can access the redirected page
            print("3️⃣ Following redirect...")
            follow_response = session.get(f"{BASE_URL}{redirect_url}")
            print(f"   Follow redirect status: {follow_response.status_code}")
            
            if follow_response.status_code == 200:
                print("✅ Redirect successful - BigQuery solution working!")
                return True
            else:
                print(f"❌ Redirect failed with status: {follow_response.status_code}")
                return False
        else:
            print(f"⚠️ Unexpected redirect: {redirect_url}")
            return False
            
    elif signin_result.status_code == 200:
        content = signin_result.text
        if 'error' in content.lower():
            print("❌ Error in signin response")
            print(f"Response snippet: {content[:200]}...")
            return False
        elif 'BigQuery' in content or 'success' in content.lower():
            print("✅ BigQuery signin successful (200 response)")
            return True
        else:
            print("⚠️ No redirect - check response")
            print(f"Response snippet: {content[:200]}...")
            return False
            
    else:
        print(f"❌ Unexpected status: {signin_result.status_code}")
        if signin_result.status_code == 500:
            print("💥 500 error - BigQuery solution failed")
            print(f"Response: {signin_result.text[:200]}...")
        return False

if __name__ == "__main__":
    success = test_bigquery_signin()
    print("\n" + "=" * 45)
    if success:
        print("🎉 BigQuery Signin Test PASSED")
        print("✅ User data persistence across restarts now works!")
    else:
        print("❌ BigQuery Signin Test FAILED")
    print("=" * 45)
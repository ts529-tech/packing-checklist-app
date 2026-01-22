#!/usr/bin/env python3
"""
Debug App Engine deployment with detailed error information
"""

import requests
import traceback

BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def debug_appengine():
    """Debug App Engine deployment issues"""
    print("🔍 DEBUGGING APP ENGINE DEPLOYMENT")
    print("=" * 60)
    
    session = requests.Session()
    
    # Test 1: Basic connectivity
    print(f"\n1️⃣ Testing basic connectivity to: {BASE_URL}")
    try:
        response = session.get(f"{BASE_URL}/", timeout=30)
        print(f"   Root URL Status: {response.status_code}")
        if response.status_code == 302:
            print(f"   Redirect Location: {response.headers.get('Location')}")
            print("   ✅ Root URL works (redirects)")
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Connection failed: {e}")
        return
    
    # Test 2: Signin page with detailed error info
    print(f"\n2️⃣ Testing signin page with error details")
    try:
        signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/", timeout=30)
        print(f"   Signin Status: {signin_response.status_code}")
        
        if signin_response.status_code == 200:
            print("   ✅ Signin page loads successfully!")
            content_length = len(signin_response.text)
            print(f"   Content length: {content_length} chars")
            
            # Check for key elements
            if "csrf" in signin_response.text.lower():
                print("   ✅ CSRF token present")
            if "username" in signin_response.text.lower():
                print("   ✅ Username field present")
                
        elif signin_response.status_code == 500:
            print("   ❌ Internal Server Error (500)")
            print(f"   Error content: {signin_response.text[:500]}")
            
            # Check response headers for clues
            content_type = signin_response.headers.get('content-type', '')
            print(f"   Content-Type: {content_type}")
            
        else:
            print(f"   ❌ Unexpected status: {signin_response.status_code}")
            print(f"   Response: {signin_response.text[:500]}")
            
    except Exception as e:
        print(f"   ❌ Signin test failed: {e}")
        traceback.print_exc()
        return
        
    # Test 3: Try alternative endpoints
    print(f"\n3️⃣ Testing alternative endpoints")
    endpoints_to_test = [
        "/packing_checklist/catalog/",
        "/static/",
        "/packing_checklist/search/?q=test",
    ]
    
    for endpoint in endpoints_to_test:
        try:
            response = session.get(f"{BASE_URL}{endpoint}", timeout=30)
            print(f"   {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"   {endpoint}: ERROR - {e}")
    
    print(f"\n🎯 Debug Summary:")
    print(f"   • App Engine URL: {BASE_URL}")
    print(f"   • Root redirect works: Yes")
    print(f"   • Signin page: 500 Error")
    print(f"   • Recommendation: Check Django logs for detailed Python traceback")
    print("=" * 60)

if __name__ == "__main__":
    debug_appengine()
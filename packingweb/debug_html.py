#!/usr/bin/env python3
"""
Save the actual HTML page to examine the JavaScript
"""

import requests

BASE_URL = "http://localhost:8081"

def save_page_html():
    """Save the page HTML to file for examination"""
    print("💾 Saving page HTML for examination...")
    
    session = requests.Session()
    
    # Quick auth process
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    signin_data = {
        'username': 'debug_html_user',
        'csrfmiddlewaretoken': csrf_token
    }
    
    signin_response = session.post(
        f"{BASE_URL}/packing_checklist/signin/",
        data=signin_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/signin/"}
    )
    
    # Accept instructions
    consent_data = {
        'consent': 'agree',
        'csrfmiddlewaretoken': csrf_token
    }
    
    session.post(
        f"{BASE_URL}/packing_checklist/instructions/",
        data=consent_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/instructions/"}
    )
    
    # Get the main form page
    form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    
    if form_response.status_code == 200:
        # Save the HTML to a file
        with open('debug_page.html', 'w', encoding='utf-8') as f:
            f.write(form_response.text)
        
        print("✅ Saved page HTML to debug_page.html")
        print(f"   Page size: {len(form_response.text)} characters")
        
        # Quick checks
        content = form_response.text
        if "savedFormData" in content:
            print("✅ Found savedFormData in HTML")
        else:
            print("❌ No savedFormData found in HTML")
            
        if "generateRandomInputs" in content:
            print("✅ Found generateRandomInputs in HTML")
        else:
            print("❌ No generateRandomInputs found in HTML")
            
        if "<script>" in content:
            print(f"✅ Found {content.count('<script>')} script tags")
        else:
            print("❌ No script tags found")
        
        return True
    else:
        print(f"❌ Failed to get page: {form_response.status_code}")
        return False

if __name__ == "__main__":
    save_page_html()
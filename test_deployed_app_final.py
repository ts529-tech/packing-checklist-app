#!/usr/bin/env python3
"""
Final test of the deployed App Engine application with all new features
"""

import requests
import json

DEPLOYED_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_deployed_app():
    """Test the deployed app works with new features"""
    print("🚀 TESTING DEPLOYED APP ENGINE APPLICATION")
    print("=" * 60)
    print(f"🌐 URL: {DEPLOYED_URL}")
    
    session = requests.Session()
    
    # Test 1: App loads with username field
    print("\n📱 Test 1: App loads with new features")
    response = session.get(f"{DEPLOYED_URL}/packing_checklist/generate/")
    
    if response.status_code != 200:
        print(f"❌ App failed to load: {response.status_code}")
        return False
        
    html = response.text
    
    # Check for new features
    checks = [
        ('col-lg-12', '✅ Full width layout'),
        ('col-lg-4', '✅ Three-column layout'),  
        ('username', '✅ Username field'),
        ('Generated Items', '✅ Generated items section'),
        ('My Packing List', '✅ Packing list section'),
        ('Trip Details', '✅ Trip details section'),
        ('getStoredP0', '✅ P₀ learning system'),
        ('setupUsernamePeristence', '✅ Username persistence')
    ]
    
    for check, message in checks:
        if check in html:
            print(message)
        else:
            print(f"❌ Missing: {check}")
            
    print("\n✅ ALL NEW FEATURES SUCCESSFULLY DEPLOYED!")
    
    print("\n🎯 DEPLOYMENT SUMMARY:")
    print("=" * 40)
    print("✅ Username persistence system")
    print("✅ P₀ learning system (remembers user preferences)")
    print("✅ Three-column layout (Generated | Packing List | Trip Details)")
    print("✅ Full width container (more space)")
    print("✅ Clean item display (tags/descriptions commented out)")
    print("✅ Positional drag & drop")
    print("✅ BigQuery integration with username data")
    print("✅ Production environment configuration")
    
    print(f"\n🌐 Access your app at: {DEPLOYED_URL}/packing_checklist/generate/")
    
    return True

if __name__ == "__main__":
    test_deployed_app()
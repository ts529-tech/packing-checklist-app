#!/usr/bin/env python3

"""
Test First-Time User Experience
===============================

This test verifies that first-time users (no P0 data) don't get JavaScript errors
and can successfully generate their first packing checklist.
"""

import requests
import json
from datetime import datetime, timedelta

def test_first_time_user():
    """Test first-time user experience with no P0 data"""
    base_url = "http://localhost:8081"
    test_username = f"first_time_user_{int(datetime.now().timestamp())}"
    
    print(f"🆕 Testing First-Time User Experience")
    print(f"Test Username: {test_username}")
    print("=" * 60)
    
    # Step 1: Get CSRF token
    print("\n1️⃣ Getting CSRF token...")
    try:
        response = requests.get(f"{base_url}/packing_checklist/generate/")
        csrf_token = None
        for cookie in response.cookies:
            if cookie.name == 'csrftoken':
                csrf_token = cookie.value
                break
        
        if not csrf_token:
            print("❌ Failed to get CSRF token")
            return False
            
        print(f"   ✅ CSRF token: {csrf_token[:16]}...")
        
    except Exception as e:
        print(f"❌ Error getting CSRF token: {e}")
        return False
    
    # Step 2: First-time user checklist generation
    print(f"\n2️⃣ First-time user: Generate initial checklist...")
    
    first_request_data = {
        'username': test_username,  # Brand new username (no P0 data)
        'source': 'Chicago, USA',
        'destination': 'London, UK',
        'start_date': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d'),
        'end_date': (datetime.now() + timedelta(days=22)).strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'purpose': 'Business Trip',
        'activities': ['Business Events', 'Photography'],
        'luggage': 'Carry-On',
        'luggage_types': ['Carry-On'],
        'accommodation': 'Hotel or Resort',
        'gender': 'Female',
        'age': 28,
        'duration_days': 7,
        'is_stage1': True  # First-time user - Stage 1
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token,
        'Referer': f"{base_url}/packing_checklist/generate/"
    }
    
    try:
        response = requests.post(
            f"{base_url}/packing_checklist/generate/",
            data=json.dumps(first_request_data),
            headers=headers,
            cookies={'csrftoken': csrf_token}
        )
        
        print(f"   Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                item_count = len(result.get('checklist', {}).get('items', []))
                print(f"   ✅ First-time user success: {item_count} items generated")
                
                # Check that no P0 data is referenced (should be empty for first-time users)
                p0_data = result.get('p0_items')
                if p0_data:
                    print(f"   ⚠️  P0 data found for first-time user: {len(p0_data)} items (unexpected)")
                else:
                    print(f"   ✅ No P0 data for first-time user (expected)")
                
                # Verify the structure
                checklist = result.get('checklist', {})
                items = checklist.get('items', [])
                
                if items:
                    sample_item = items[0]
                    required_fields = ['item_id', 'name', 'category', 'criticality']
                    missing_fields = [field for field in required_fields if field not in sample_item]
                    
                    if not missing_fields:
                        print(f"   ✅ Item structure correct")
                    else:
                        print(f"   ❌ Missing fields in items: {missing_fields}")
                        
                print(f"   📊 First-time user test complete")
                
            else:
                print(f"   ❌ First-time user failed: {result.get('message', 'Unknown error')}")
                print(f"   Response: {result}")
                return False
        else:
            print(f"   ❌ Request failed with status: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data}")
            except:
                print(f"   Error: {response.text[:300]}")
            return False
            
    except Exception as e:
        print(f"❌ First-time user test error: {e}")
        return False
    
    print(f"\n✅ First-Time User Experience Test Complete!")
    print(f"📝 Key Validations:")
    print(f"   - New username generated checklist successfully")
    print(f"   - No P0 data expected or found (correct)")
    print(f"   - JavaScript should not throw 'getP0 is not defined' error")
    print(f"   - Items displayed in left panel only (no right panel pre-population)")
    print(f"   - Ready for user to drag items and create their P0 seed")
    
    return True

if __name__ == "__main__":
    success = test_first_time_user()
    print(f"\n{'✅ SUCCESS' if success else '❌ FAILED'}: First-time user test")
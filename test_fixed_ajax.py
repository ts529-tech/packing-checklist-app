#!/usr/bin/env python3
"""
Test with fixed AJAX data format
"""
import requests
import json
from bs4 import BeautifulSoup

def test_fixed_ajax():
    session = requests.Session()
    
    # Get CSRF token
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    print("🧪 Testing Fixed AJAX Request")
    print("=" * 40)
    
    # Fixed data format based on serializer requirements
    fixed_data = {
        "username": "test_user",
        "source": "New York",
        "destination": "Tokyo",
        "start_date": "2026-06-01",
        "end_date": "2026-06-05",
        "travel_type": "International",
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "special_needs": "None",  # String instead of array
        "gender": "Male",
        "age": 30,
        "accommodation": "Hotel or Resort",
        "duration_days": 5  # Explicitly provide duration
    }
    
    print("📋 Sending AJAX request...")
    response = session.post(
        'http://localhost:8081/packing_checklist/generate/',
        json=fixed_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest'
        }
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ AJAX request successful!")
        
        try:
            data = response.json()
            print(f"✅ Generated checklist with {len(data.get('checklist', {}).get('items', []))} items")
            checklist_id = data.get('checklist', {}).get('checklist_id')
            print(f"✅ Checklist ID: {checklist_id}")
            
            # Test custom item submission
            print("\n📋 Testing custom item submission...")
            
            custom_submission = {
                'submission_type': 'drag_drop_selection',
                'interface_type': 'drag_and_drop_v2',
                'selected_items': [
                    {
                        'item_id': 'CUSTOM-JOURNAL',
                        'name': 'Travel Journal',
                        'quantity': 1,
                        'priority': 1,
                        'packed': False,
                        'user_added': True,
                        'category': 'TRV',
                        'reasons': 'Custom travel item'
                    }
                ]
            }
            
            submit_response = session.post(
                f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
                json=custom_submission,
                headers={
                    'Content-Type': 'application/json', 
                    'X-CSRFToken': csrf_token
                }
            )
            
            print(f"Submission status: {submit_response.status_code}")
            
            if submit_response.status_code == 200:
                print("✅ Custom item submission successful!")
                
                try:
                    submit_data = submit_response.json()
                    print(f"✅ Response: {submit_data.get('message', 'Success')}")
                    print("🎉 COMPLETE SUCCESS: Add Custom Item functionality is working!")
                    return True
                except:
                    print("✅ Submission successful (HTML response)")
                    return True
            else:
                print(f"❌ Submission failed: {submit_response.status_code}")
                print(f"Response: {submit_response.text[:200]}...")
                
        except json.JSONDecodeError:
            print("❌ Invalid JSON response")
            
    else:
        print(f"❌ AJAX request failed: {response.status_code}")
        print(f"Response: {response.text[:300]}")
    
    return False

if __name__ == "__main__":
    success = test_fixed_ajax()
    if success:
        print("\n🎉 FINAL RESULT: Add Custom Item functionality is WORKING in production mode!")
    else:
        print("\n❌ FINAL RESULT: Still has issues")
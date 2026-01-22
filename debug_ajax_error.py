#!/usr/bin/env python3
"""
Debug the AJAX 400 error
"""
import requests
import json
from bs4 import BeautifulSoup

def debug_ajax_error():
    session = requests.Session()
    
    # Get initial page and CSRF token
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    print(f"CSRF Token: {csrf_token[:20]}...")
    
    # Try different AJAX data formats
    test_cases = [
        {
            "name": "Format 1: Simple data",
            "data": {
                "username": "test_user",
                "travel_type": "International",
                "destination": "Tokyo", 
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "activities": ["Photography"],
                "special_needs": []
            }
        },
        {
            "name": "Format 2: With form fields", 
            "data": {
                "username": "test_user",
                "source": "New York",
                "destination": "Tokyo",
                "start_date": "2026-06-01",
                "end_date": "2026-06-05", 
                "travel_type": "International",
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "activities": ["Photography"],
                "special_needs": [],
                "gender": "Male",
                "age": 30,
                "accommodation": "Hotel or Resort"
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 Testing {test_case['name']}...")
        
        response = session.post(
            'http://localhost:8081/packing_checklist/generate/',
            json=test_case['data'],
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_token,
                'X-Requested-With': 'XMLHttpRequest'
            }
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Error response: {response.text[:500]}")
            try:
                error_data = response.json()
                print(f"Error details: {json.dumps(error_data, indent=2)}")
            except:
                print("Non-JSON error response")
        else:
            print("✅ Success!")
            return True
    
    return False

if __name__ == "__main__":
    debug_ajax_error()
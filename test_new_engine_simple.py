#!/usr/bin/env python3
"""
Simple test for the new AI engine integration
"""

import requests
import json

# Test data
test_data = {
    "travel_type": "International",
    "destination": "Tokyo",
    "duration_days": 7,
    "purpose": "Leisure Trip",
    "luggage_types": ["Carry-On"],
    "activities": ["Photography", "Business Events"],
    "user_id": "test_user"
}

print("🧪 Testing New AI Engine Integration")
print("=" * 50)

try:
    response = requests.post(
        "http://localhost:8081/packing_checklist/generate/",
        json=test_data,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Content: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Success!")
        print(f"Generated {len(result.get('checklist', {}).get('items', []))} items")
    else:
        print("❌ Request failed")
        
except Exception as e:
    print(f"❌ Exception: {e}")
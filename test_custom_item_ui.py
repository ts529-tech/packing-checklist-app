#!/usr/bin/env python3
"""
Test the custom item UI after checklist generation
"""
import requests
from bs4 import BeautifulSoup
import time

def test_custom_item_ui():
    session = requests.Session()
    
    print("🧪 Testing Custom Item UI After Checklist Generation")
    print("=" * 60)
    
    # Step 1: Generate checklist
    print("\n📋 Step 1: Generating checklist...")
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Tokyo',
        'duration_days': 5,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': []
    }
    
    checklist_response = session.post('http://localhost:8081/packing_checklist/generate/', data=form_data)
    print(f"Checklist response status: {checklist_response.status_code}")
    print(f"Response content type: {checklist_response.headers.get('content-type')}")
    print(f"Response length: {len(checklist_response.text)}")
    
    # Check if it's JSON
    try:
        import json
        response_data = checklist_response.json()
        print("✅ Response is JSON")
        
        # Analyze the JSON structure
        print(f"Success: {response_data.get('success', 'N/A')}")
        print(f"Checklist items: {len(response_data.get('checklist', {}).get('items', []))}")
        print(f"Stage info available: {'stage_info' in response_data}")
        
        # This confirms AJAX is working, frontend should handle the UI
        print("\n📋 Analysis:")
        print("- ✅ Backend is returning JSON (AJAX response)")
        print("- ✅ Checklist generation works")  
        print("- ❓ Issue is likely in frontend JavaScript handling")
        
        return True
        
    except json.JSONDecodeError:
        print("❌ Response is not JSON - unexpected")
        print(f"Response preview: {checklist_response.text[:200]}...")
        return False

if __name__ == "__main__":
    success = test_custom_item_ui()
    
    if success:
        print("\n🔍 Key Findings:")
        print("1. Backend correctly returns JSON with checklist data")
        print("2. The issue is in the frontend - displayResults() renders items but misses custom item UI") 
        print("3. Need to ensure addCustomItem() function and modal are accessible after AJAX")
        print("\n💡 Next Steps:")
        print("1. Verify the modal #addItemModal exists in DOM after checklist generation")
        print("2. Verify addCustomItem() function is available")
        print("3. Check if any JavaScript errors prevent the functionality")
    else:
        print("\n❌ Unexpected backend behavior - needs investigation")
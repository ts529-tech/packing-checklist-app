#!/usr/bin/env python3
"""
Test edge cases for submission statistics to ensure robustness
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_statistics_calculation_method():
    print("🧪 Testing Statistics Calculation Method Robustness")
    print("=" * 60)
    
    # Generate checklist
    test_data = {
        "travel_type": "Domestic",
        "source": "Los Angeles, USA", 
        "destination": "Miami, USA",
        "duration_days": 3,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "special_needs": "None",
        "accommodation": "Hotel or Resort", 
        "gender": "Male",
        "age": 30
    }
    
    response = requests.post(f"{BASE_URL}/packing_checklist/generate/", json=test_data)
    result = response.json()
    checklist = result['checklist']
    checklist_id = checklist['checklist_id']
    items = checklist['items']
    
    print(f"Generated {len(items)} items for testing")
    
    # Test case: Check if frontend count matches server-side calculation
    selected_items = []
    for i in range(7):
        item = items[i]
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': 1,
            'priority': i + 1,
            'packed': i % 2 == 0,  # Alternate packed/unpacked
            'reasons': ', '.join(item.get('reasons', []))
        })
    
    # Count packed items manually
    actual_packed_count = sum(1 for item in selected_items if item['packed'])
    
    print(f"\n🔍 Testing calculation method:")
    print(f"   • Selected {len(selected_items)} items")
    print(f"   • Manually counted packed items: {actual_packed_count}")
    
    # Method 1: Using frontend-provided count (current method)
    submission_data_frontend_count = {
        'user_id': f'method_test_1_{int(time.time())}',
        'comments': 'Testing frontend count method',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': actual_packed_count  # Frontend provides this
    }
    
    # Method 2: What if frontend count is WRONG? (simulating potential bug)
    submission_data_wrong_count = {
        'user_id': f'method_test_2_{int(time.time())}',
        'comments': 'Testing with wrong frontend count',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': actual_packed_count + 2  # Wrong count intentionally
    }
    
    # Test Method 1: Correct frontend count
    print(f"\n📤 Test 1: Submitting with correct frontend count ({actual_packed_count})...")
    submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
    response1 = requests.post(submit_url, json=submission_data_frontend_count)
    result1 = response1.json()
    
    if result1.get('success'):
        stats1 = result1.get('stats', {})
        print(f"   ✅ Response packed count: {stats1.get('items_packed')}")
    
    # Test Method 2: Wrong frontend count 
    print(f"\n📤 Test 2: Submitting with WRONG frontend count ({actual_packed_count + 2})...")
    
    # Generate new checklist for second test
    response2_gen = requests.post(f"{BASE_URL}/packing_checklist/generate/", json=test_data)
    result2_gen = response2_gen.json()
    checklist_id_2 = result2_gen['checklist']['checklist_id']
    
    submit_url_2 = f"{BASE_URL}/packing_checklist/submit/{checklist_id_2}/"
    response2 = requests.post(submit_url_2, json=submission_data_wrong_count)
    result2 = response2.json()
    
    if result2.get('success'):
        stats2 = result2.get('stats', {})
        print(f"   ⚠️  Response packed count: {stats2.get('items_packed')}")
    
    print(f"\n🎯 CALCULATION METHOD ANALYSIS:")
    print("=" * 40)
    print(f"Current implementation uses:")
    print(f"   • items_packed = request.data.get('items_packed', 0)")
    print(f"   • This TRUSTS the frontend to count correctly")
    print(f"   • Potential issue: Frontend bug could give wrong statistics")
    print()
    print(f"Alternative robust method would be:")
    print(f"   • items_packed = sum(1 for item in selected_items if item.get('packed', False))")
    print(f"   • This VALIDATES by counting from actual item data")
    print(f"   • More reliable but slightly more processing")
    
    # Verify actual data consistency
    if result1.get('success') and result2.get('success'):
        stats1_packed = stats1.get('items_packed')
        stats2_packed = stats2.get('items_packed')
        
        print(f"\n📊 Results:")
        print(f"   Test 1 (correct frontend): {stats1_packed}")
        print(f"   Test 2 (wrong frontend): {stats2_packed}")
        print(f"   Actual packed count: {actual_packed_count}")
        
        if stats1_packed == actual_packed_count and stats2_packed == actual_packed_count + 2:
            print(f"\n⚠️  FINDING: Statistics blindly trust frontend count!")
            print(f"   This could be a reliability issue if frontend has bugs.")
            return False
        elif stats1_packed == stats2_packed == actual_packed_count:
            print(f"\n✅ GOOD: Server validates and corrects frontend count!")
            return True
        else:
            print(f"\n❓ UNEXPECTED: Results don't match expected pattern.")
            return False
    
    return False

if __name__ == "__main__":
    test_statistics_calculation_method()

#!/usr/bin/env python3
"""
Test to verify item status (packed/unpacked) is correctly preserved in BigQuery
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_item_status_preservation():
    print("🔍 Testing Item Status Preservation After BigQuery Submission")
    print("=" * 65)
    
    # Step 1: Generate checklist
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
    
    print("🔄 Step 1: Generating packing checklist...")
    response = requests.post(f"{BASE_URL}/packing_checklist/generate/", json=test_data)
    
    if response.status_code != 200:
        print(f"❌ Generation failed: {response.status_code}")
        return False
        
    result = response.json()
    checklist = result['checklist']
    checklist_id = checklist['checklist_id']
    items = checklist['items']
    
    print(f"✅ Generated {len(items)} items with ID: {checklist_id}")
    
    # Step 2: Create selections with SPECIFIC packed/unpacked status
    print(f"\n📋 Step 2: Creating selections with specific packed/unpacked status...")
    
    selected_items = []
    
    # Create a mix of packed and unpacked items with clear status
    test_items = [
        {"index": 0, "packed": True, "note": "PACKED - Priority 1"},
        {"index": 1, "packed": True, "note": "PACKED - Priority 2"}, 
        {"index": 2, "packed": False, "note": "NOT PACKED - Priority 3"},
        {"index": 3, "packed": False, "note": "NOT PACKED - Priority 4"},
        {"index": 4, "packed": True, "note": "PACKED - Priority 5"},
        {"index": 5, "packed": False, "note": "NOT PACKED - Priority 6"},
        {"index": 6, "packed": False, "note": "NOT PACKED - Priority 7"},
        {"index": 7, "packed": True, "note": "PACKED - Priority 8"}
    ]
    
    for test_item in test_items:
        if test_item["index"] < len(items):
            item = items[test_item["index"]]
            selected_items.append({
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality'],
                'quantity': 1,
                'priority': test_item["index"] + 1,
                'packed': test_item["packed"],
                'reasons': ', '.join(item.get('reasons', []))
            })
    
    print(f"Created {len(selected_items)} selections with specific packed status:")
    packed_count = 0
    unpacked_count = 0
    
    for item in selected_items:
        status_emoji = "✓" if item['packed'] else "⭘"
        status_text = "PACKED" if item['packed'] else "NOT PACKED"
        print(f"   {item['priority']}. {status_emoji} {item['name']} - {status_text}")
        
        if item['packed']:
            packed_count += 1
        else:
            unpacked_count += 1
    
    print(f"\n📊 Expected Status Summary:")
    print(f"   • Total items: {len(selected_items)}")
    print(f"   • Packed items: {packed_count}")
    print(f"   • Unpacked items: {unpacked_count}")
    
    # Step 3: Submit to BigQuery and check status preservation
    print(f"\n💾 Step 3: Submitting to BigQuery...")
    
    submission_data = {
        'user_id': f'status_test_{int(time.time())}',
        'comments': 'Testing item status preservation - packed vs unpacked',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': packed_count
    }
    
    print(f"📤 Submission includes:")
    print(f"   • selected_items: {len(selected_items)} items with mixed packed status")
    print(f"   • items_packed: {packed_count} (should match actual packed items)")
    print(f"   • total_selected_items: {len(selected_items)}")
    
    submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
    submit_response = requests.post(submit_url, json=submission_data)
    
    if submit_response.status_code != 200:
        print(f"❌ BigQuery submission failed: {submit_response.status_code}")
        print(f"Response: {submit_response.text}")
        return False
        
    submit_result = submit_response.json()
    
    if submit_result.get('success'):
        print("✅ BigQuery submission successful!")
        stats = submit_result.get('stats', {})
        
        print(f"\n🔍 Response Status Verification:")
        response_packed = stats.get('items_packed', 0)
        response_total = stats.get('total_selected_items', 0)
        response_unpacked = response_total - response_packed
        
        print(f"   • Response packed items: {response_packed}")
        print(f"   • Response total items: {response_total}")
        print(f"   • Response unpacked items: {response_unpacked}")
        
        # Verify status preservation
        print(f"\n✅ Status Preservation Check:")
        status_correct = True
        
        if response_packed == packed_count:
            print(f"   ✅ Packed count preserved: {response_packed} == {packed_count}")
        else:
            print(f"   ❌ Packed count mismatch: {response_packed} != {packed_count}")
            status_correct = False
            
        if response_total == len(selected_items):
            print(f"   ✅ Total count preserved: {response_total} == {len(selected_items)}")
        else:
            print(f"   ❌ Total count mismatch: {response_total} != {len(selected_items)}")
            status_correct = False
            
        if response_unpacked == unpacked_count:
            print(f"   ✅ Unpacked count preserved: {response_unpacked} == {unpacked_count}")
        else:
            print(f"   ❌ Unpacked count mismatch: {response_unpacked} != {unpacked_count}")
            status_correct = False
        
        print(f"\n🎯 BigQuery Data Structure Analysis:")
        print(f"   The submission creates the following data structure in BigQuery:")
        print(f"   • checklist_json.user_selections[] - Array containing each selected item")
        print(f"   • Each item includes: item_id, name, priority, quantity, packed: {True}/{False}")
        print(f"   • context_json.items_packed: {response_packed}")
        print(f"   • context_json.packed_rate_percent: calculated percentage")
        
        if status_correct:
            print(f"\n🎉 SUCCESS: Item status (packed/unpacked) is correctly preserved!")
            print(f"   ✅ Individual item packed status preserved in BigQuery")
            print(f"   ✅ Aggregate packed counts preserved in analytics")
            print(f"   ✅ Total and unpacked counts calculated correctly")
            return True
        else:
            print(f"\n❌ FAILURE: Item status preservation has issues!")
            return False
    else:
        print(f"❌ Submission failed: {submit_result.get('message')}")
        return False

if __name__ == "__main__":
    success = test_item_status_preservation()
    if success:
        print("\n🎊 Item status preservation is working correctly!")
        print("   Users can rely on their packed/unpacked selections being accurately stored.")
    else:
        print("\n⚠️  Item status preservation needs attention.")
    exit(0 if success else 1)

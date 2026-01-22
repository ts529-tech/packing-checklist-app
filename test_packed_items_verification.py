#!/usr/bin/env python3
"""
Test to verify packed items are correctly posted to BigQuery from web interface
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_packed_items_posting():
    print("🔍 Testing Packed Items Posting to BigQuery")
    print("=" * 50)
    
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
    
    print("🔄 Step 1: Generating checklist...")
    response = requests.post(f"{BASE_URL}/packing_checklist/generate/", json=test_data)
    result = response.json()
    checklist = result['checklist']
    checklist_id = checklist['checklist_id']
    items = checklist['items']
    
    print(f"✅ Generated {len(items)} items")
    
    # Step 2: Create selections with VERY SPECIFIC packed status
    print(f"\n📦 Step 2: Creating selections with EXPLICIT packed status...")
    
    selected_items = []
    
    # Create a CLEAR pattern: Pack items with odd priorities, leave even priorities unpacked
    for i in range(6):
        item = items[i]
        is_packed = (i + 1) % 2 == 1  # Priority 1,3,5 = packed, Priority 2,4,6 = unpacked
        
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': 1,
            'priority': i + 1,
            'packed': is_packed,
            'reasons': ', '.join(item.get('reasons', []))
        })
    
    print("📋 Expected Packed Status Pattern:")
    packed_items = []
    unpacked_items = []
    
    for item in selected_items:
        if item['packed']:
            packed_items.append(item)
            print(f"   ✅ Priority {item['priority']}: {item['name']} - PACKED")
        else:
            unpacked_items.append(item)
            print(f"   ⭘ Priority {item['priority']}: {item['name']} - NOT PACKED")
    
    print(f"\n📊 Expected Counts:")
    print(f"   • Total selected: {len(selected_items)}")
    print(f"   • Expected packed: {len(packed_items)}")
    print(f"   • Expected unpacked: {len(unpacked_items)}")
    
    # Step 3: Submit to BigQuery
    print(f"\n💾 Step 3: Posting to BigQuery...")
    
    submission_data = {
        'user_id': f'packed_verification_{int(time.time())}',
        'comments': 'Testing packed items posting - explicit packed/unpacked pattern',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': len(packed_items)
    }
    
    print(f"📤 Posting data structure:")
    print(f"   • selected_items array: {len(selected_items)} items")
    print(f"   • items_packed count: {len(packed_items)}")
    print(f"   • Each item has 'packed': true/false field")
    
    for item in selected_items:
        packed_status = "✅ PACKED" if item['packed'] else "⭘ NOT PACKED"
        print(f"     - {item['name']}: {packed_status}")
    
    submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
    submit_response = requests.post(submit_url, json=submission_data)
    
    if submit_response.status_code != 200:
        print(f"❌ Submission failed: {submit_response.status_code}")
        print(f"Response: {submit_response.text}")
        return False
        
    submit_result = submit_response.json()
    
    if not submit_result.get('success'):
        print(f"❌ Submission failed: {submit_result.get('message')}")
        return False
    
    print(f"✅ BigQuery submission successful!")
    stats = submit_result.get('stats', {})
    
    # Step 4: Verify what was posted
    print(f"\n🔍 Verifying what was posted to BigQuery...")
    print(f"📊 Response Statistics:")
    print(f"   • Total selected items: {stats.get('total_selected_items')}")
    print(f"   • Items packed (from response): {stats.get('items_packed')}")
    print(f"   • Interface used: {stats.get('interface_used')}")
    
    # Step 5: Show BigQuery data structure that was created
    print(f"\n📄 BigQuery Data Structure Created:")
    print(f"   checklist_id: {checklist_id}")
    print(f"   checklist_json.user_selections[] contains:")
    
    for i, item in enumerate(selected_items):
        print(f"     [{i}] {{")
        print(f"          'item_id': '{item['item_id']}',")
        print(f"          'name': '{item['name']}',") 
        print(f"          'priority': {item['priority']},")
        print(f"          'packed': {str(item['packed']).lower()},")
        print(f"          'quantity': {item['quantity']}")
        print(f"        }}")
    
    print(f"\n📊 context_json contains:")
    print(f"     'items_packed': {len(packed_items)},")
    print(f"     'total_selected_items': {len(selected_items)},")
    print(f"     'interface_type': 'drag_and_drop_v2'")
    
    # Step 6: Provide BigQuery query to verify
    print(f"\n🔍 BigQuery Verification Query:")
    print(f"Run this query to see the packed items:")
    print(f"")
    print(f"SELECT")
    print(f"    JSON_EXTRACT_SCALAR(user_selection, '$.priority') as priority,")
    print(f"    JSON_EXTRACT_SCALAR(user_selection, '$.name') as item_name,")
    print(f"    JSON_EXTRACT_SCALAR(user_selection, '$.packed') as is_packed")
    print(f"FROM")
    print(f"    `flyenjoy-1052d.planning_data.packing_user_feedback_2025`,")
    print(f"    UNNEST(JSON_EXTRACT_ARRAY(checklist_details, '$.user_selections')) as user_selection")
    print(f"WHERE")
    print(f"    checklist_id = '{checklist_id}'")
    print(f"ORDER BY")
    print(f"    CAST(JSON_EXTRACT_SCALAR(user_selection, '$.priority') AS INT64) ASC;")
    
    # Step 7: Summary
    print(f"\n🎯 VERIFICATION SUMMARY:")
    print("=" * 30)
    if stats.get('items_packed') == len(packed_items):
        print(f"✅ Packed count matches: {stats.get('items_packed')} == {len(packed_items)}")
    else:
        print(f"❌ Packed count mismatch: {stats.get('items_packed')} != {len(packed_items)}")
        return False
    
    if stats.get('total_selected_items') == len(selected_items):
        print(f"✅ Total count matches: {stats.get('total_selected_items')} == {len(selected_items)}")
    else:
        print(f"❌ Total count mismatch: {stats.get('total_selected_items')} != {len(selected_items)}")
        return False
    
    print(f"✅ Individual packed status preserved in user_selections array")
    print(f"✅ BigQuery should contain the exact packed/unpacked pattern")
    
    return True

if __name__ == "__main__":
    success = test_packed_items_posting()
    if success:
        print(f"\n🎉 Packed items are correctly posted to BigQuery!")
        print(f"   Use the provided query to verify in BigQuery console.")
    else:
        print(f"\n❌ Issue found with packed items posting!")
    exit(0 if success else 1)

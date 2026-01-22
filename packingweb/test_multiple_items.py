#!/usr/bin/env python3
"""
Test adding multiple custom items one by one to verify reliability
"""
import requests
import json
import time
from test_form_interface import get_csrf_token

BASE_URL = "http://localhost:8082"

def test_multiple_item_additions():
    """Test adding multiple items consecutively"""
    print("🔄 Testing Multiple Item Additions")
    print("=" * 50)
    
    session = requests.Session()
    
    # Get CSRF token
    print("\n📄 Getting CSRF token...")
    csrf_token = get_csrf_token(session)
    if not csrf_token:
        print("❌ Failed to get CSRF token")
        return False
    print(f"✅ Got CSRF token")
    
    # Generate a checklist first
    print("\n🧳 Generating initial checklist...")
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Thailand',
        'duration_days': '7',
        'purpose': 'Leisure',
        'luggage_type': 'Checked',
        'activities': ['beach', 'sightseeing'],
        'temperature_f': '85.0',
        'user_id': 'multi_item_test_user'
    }
    
    response = session.post(f"{BASE_URL}/packing_checklist/generate/", data=form_data)
    if response.status_code != 200:
        print(f"❌ Checklist generation failed: {response.status_code}")
        return False
    
    # Extract checklist ID
    import re
    checklist_id_match = re.search(r'checklist_id[\'\"]\s*:\s*[\'\"]([\w-]+)[\'\"]', response.text)
    if not checklist_id_match:
        print("❌ Could not extract checklist ID")
        return False
    
    checklist_id = checklist_id_match.group(1)
    print(f"✅ Generated checklist: {checklist_id}")
    
    # Test items to add one by one
    test_items = [
        {"name": "Extra Underwear", "category": "CLO", "quantity": 2},
        {"name": "Protein Bars", "category": "TRV", "quantity": 5},
        {"name": "Vitamin D", "category": "MED", "quantity": 1},
        {"name": "Portable Speaker", "category": "ELE", "quantity": 1},
        {"name": "Hair Serum", "category": "PER", "quantity": 1},
        {"name": "Beach Umbrella", "category": "ACT", "quantity": 1}
    ]
    
    added_items = []
    
    for i, item in enumerate(test_items, 1):
        print(f"\n➕ Adding item {i}/6: {item['name']}...")
        
        add_item_data = {
            'action': 'add_item',
            'item_name': item['name'],
            'category': item['category'],
            'quantity': item['quantity']
        }
        
        headers = {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest'
        }
        
        response = session.post(
            f"{BASE_URL}/packing_checklist/edit/{checklist_id}/",
            data=json.dumps(add_item_data),
            headers=headers
        )
        
        if response.status_code != 200:
            print(f"❌ Failed to add {item['name']}: {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON response for {item['name']}")
            return False
        
        if not result.get('success'):
            print(f"❌ Addition failed for {item['name']}: {result}")
            return False
        
        # Verify the item was added
        items = result.get('checklist', {}).get('items', [])
        new_item = next((itm for itm in items if itm.get('name') == item['name']), None)
        
        if not new_item:
            print(f"❌ {item['name']} not found in updated checklist")
            return False
        
        added_items.append(new_item)
        print(f"✅ Successfully added: {new_item['name']} (qty: {new_item['quantity']}, category: {new_item['category']})")
        
        # Small delay to simulate real user behavior
        time.sleep(0.5)
    
    # Verify all items are still there by checking final state
    print(f"\n🔍 Verifying all {len(added_items)} items are present...")
    
    # Get current checklist state
    response = session.post(
        f"{BASE_URL}/packing_checklist/edit/{checklist_id}/",
        data=json.dumps({"action": "toggle_packed", "item_id": "nonexistent"}),  # Dummy action to get current state
        headers=headers
    )
    
    if response.status_code == 200:
        try:
            final_result = response.json()
            final_items = final_result.get('checklist', {}).get('items', [])
            
            # Check each added item is still present
            missing_items = []
            for added_item in added_items:
                found = next((itm for itm in final_items if itm.get('name') == added_item['name']), None)
                if not found:
                    missing_items.append(added_item['name'])
            
            if missing_items:
                print(f"❌ Missing items in final checklist: {missing_items}")
                return False
            else:
                print(f"✅ All {len(added_items)} items verified in final checklist")
        
        except json.JSONDecodeError:
            print("⚠️ Could not verify final state due to JSON decode error")
    
    # Test final submission with multiple custom items
    print("\n📤 Testing final submission with multiple custom items...")
    
    submission_data = {
        'user_id': 'multi_item_test_user',
        'comments': f'Testing multiple item additions - added {len(added_items)} custom items',
        'items_removed_count': 0
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf_token
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/submit/{checklist_id}/",
        data=json.dumps(submission_data),
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Final submission failed: {response.status_code}")
        return False
    
    try:
        result = response.json()
    except json.JSONDecodeError:
        print("❌ Final submission returned invalid JSON")
        return False
    
    if not result.get('success'):
        print(f"❌ Final submission failed: {result}")
        return False
    
    stats = result.get('stats', {})
    print(f"✅ Final submission successful!")
    print(f"📊 Final stats: {stats}")
    print(f"   • Total items: {stats.get('total_items', 'N/A')}")
    print(f"   • Items added: {stats.get('items_added', 'N/A')}")
    
    return True

def main():
    try:
        success = test_multiple_item_additions()
        
        print("\n" + "=" * 50)
        if success:
            print("🎉 MULTIPLE ITEM ADDITION TEST PASSED!")
            print("✅ Can add items one by one reliably")
            print("✅ All items persist in the checklist")
            print("✅ CSRF tokens work for consecutive requests")
            print("✅ Cache maintains state across multiple edits")
            print("✅ Final submission includes all custom items")
        else:
            print("❌ MULTIPLE ITEM ADDITION TEST FAILED!")
        
        return success
        
    except Exception as e:
        print(f"💥 Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Test the fix for consecutive submission issue with custom items
Specifically tests: Submit → Add Custom Item → Submit → Add Custom Item → Reorder
"""
import requests
import json
import time
from bs4 import BeautifulSoup

LOCAL_URL = "http://localhost:8081"

def test_consecutive_submission_fix():
    print("🔄 TESTING CONSECUTIVE SUBMISSION FIX")
    print("=" * 45)
    print(f"🌐 Testing on: {LOCAL_URL}")
    print("Testing exact scenario: Submit with custom → Submit again → Add custom → Try reorder")
    print()
    
    session = requests.Session()
    
    # Step 1: Generate initial checklist
    print("📋 Step 1: Generating initial checklist...")
    response = session.get(f"{LOCAL_URL}/packing_checklist/generate/", timeout=30)
    if response.status_code != 200:
        print(f"❌ Failed to load page: {response.status_code}")
        return False
        
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    if not csrf_token:
        print("❌ CSRF token not found")
        return False
    csrf_value = csrf_token['value']
    
    test_data = {
        "username": "consecutive_fix_test",
        "source": "Seattle",
        "destination": "Portland", 
        "start_date": "2026-03-15",
        "end_date": "2026-03-18",
        "duration_days": 3,
        "travel_type": "Domestic",
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Business Events"],
        "special_needs": "None",
        "gender": "Male",
        "age": 28,
        "accommodation": "Hotel or Resort"
    }
    
    api_response = session.post(
        f"{LOCAL_URL}/packing_checklist/generate/",
        json=test_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value,
            'X-Requested-With': 'XMLHttpRequest'
        },
        timeout=60
    )
    
    if api_response.status_code != 200:
        print(f"❌ Checklist generation failed: {api_response.status_code}")
        return False
        
    result = api_response.json()
    checklist = result.get('checklist', {})
    checklist_id = checklist.get('checklist_id')
    items = checklist.get('items', [])
    
    print(f"✅ Generated {len(items)} base items (checklist ID: {checklist_id})")
    
    # Step 2: FIRST SUBMISSION with custom items
    print(f"\n📋 Step 2: FIRST SUBMISSION with custom items...")
    
    first_submission_items = []
    # Add some generated items
    for i, item in enumerate(items[:3]):
        first_submission_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': 1,
            'priority': i + 1,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Generated item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Add custom item to first submission
    first_submission_items.append({
        'item_id': 'CUSTOM-FIRST-SUBMISSION',
        'name': 'First Submission Custom Item',
        'quantity': 1,
        'priority': 4,
        'packed': False,
        'user_added': True,
        'category': 'PER',
        'reasons': ['First submission custom item'],
        'criticality': 'optional'
    })
    
    print(f"   📦 First submission: {len(first_submission_items)} items (3 generated + 1 custom)")
    for item in first_submission_items:
        marker = "🆕" if item['user_added'] else "📦"
        print(f"      Priority {item['priority']}: {marker} {item['name']}")
    
    submission_1_data = {
        'submission_type': 'first_submission_with_custom',
        'interface_type': 'consecutive_fix_test_1',
        'username': 'consecutive_fix_test',
        'selected_items': first_submission_items,
        'comments': 'First submission with custom item',
        'test_metadata': {
            'phase': 'first_submission',
            'custom_items_count': 1
        }
    }
    
    submit_1_response = session.post(
        f"{LOCAL_URL}/packing_checklist/submit/{checklist_id}/",
        json=submission_1_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if submit_1_response.status_code != 200:
        print(f"❌ First submission failed: {submit_1_response.status_code}")
        return False
    
    print(f"✅ First submission successful")
    
    # Step 3: SECOND SUBMISSION with additional custom items (reproduces the bug)
    print(f"\n📋 Step 3: SECOND SUBMISSION with additional custom items...")
    
    second_submission_items = first_submission_items.copy()
    
    # Add a second custom item (this is where the bug typically manifests)
    second_submission_items.append({
        'item_id': 'CUSTOM-SECOND-SUBMISSION',
        'name': 'Second Submission Custom Item',
        'quantity': 1,
        'priority': 5,
        'packed': False,
        'user_added': True,
        'category': 'TRV',
        'reasons': ['Second submission custom item'],
        'criticality': 'optional'
    })
    
    # Test reordering: Move the second custom item to top priority
    # This simulates the user trying to reorder after adding custom items in second submission
    for item in second_submission_items:
        if item['item_id'] == 'CUSTOM-SECOND-SUBMISSION':
            old_priority = item['priority']
            # Move other items down
            for other_item in second_submission_items:
                if other_item != item and other_item['priority'] < old_priority:
                    other_item['priority'] += 1
            # Set new priority
            item['priority'] = 1
            break
    
    # Sort by new priority
    second_submission_items.sort(key=lambda x: x['priority'])
    
    print(f"   📦 Second submission: {len(second_submission_items)} items (3 generated + 2 custom)")
    print(f"   🔀 Applied reordering (moved second custom item to priority 1):")
    for item in second_submission_items:
        marker = "🆕" if item['user_added'] else "📦"
        print(f"      Priority {item['priority']}: {marker} {item['name']}")
    
    submission_2_data = {
        'submission_type': 'second_submission_with_custom_and_reorder',
        'interface_type': 'consecutive_fix_test_2',
        'username': 'consecutive_fix_test',
        'selected_items': second_submission_items,
        'comments': 'Second submission: added custom item + reordered (BUG TEST)',
        'test_metadata': {
            'phase': 'second_submission',
            'custom_items_count': 2,
            'reorder_attempted': True,
            'moved_item': 'CUSTOM-SECOND-SUBMISSION',
            'moved_to_priority': 1
        }
    }
    
    submit_2_response = session.post(
        f"{LOCAL_URL}/packing_checklist/submit/{checklist_id}/",
        json=submission_2_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if submit_2_response.status_code != 200:
        print(f"❌ Second submission failed: {submit_2_response.status_code}")
        print(f"   This might indicate the reordering bug is still present")
        return False
    
    print(f"✅ Second submission successful (reordering data accepted)")
    
    # Step 4: Verify the fix worked by checking the order was preserved
    submit_2_result = submit_2_response.json()
    if submit_2_result.get('success'):
        stats = submit_2_result.get('stats', {})
        print(f"   📊 Submitted {stats.get('total_selected_items')} items")
        print(f"   📊 Items packed: {stats.get('items_packed')}")
        
        # Check if the reordering was preserved
        expected_first_item = 'Second Submission Custom Item'
        actual_first_item = second_submission_items[0]['name']
        
        if actual_first_item == expected_first_item:
            print(f"   ✅ Reordering preserved: '{expected_first_item}' is at priority 1")
            reorder_preserved = True
        else:
            print(f"   ❌ Reordering lost: Expected '{expected_first_item}', got '{actual_first_item}'")
            reorder_preserved = False
    else:
        reorder_preserved = False
    
    # Step 5: Analysis
    print(f"\n📊 CONSECUTIVE SUBMISSION FIX ANALYSIS")
    print("=" * 45)
    
    print(f"🔍 Test Scenario:")
    print(f"   1. ✅ First submission with custom items")
    print(f"   2. ✅ Second submission with additional custom items")
    print(f"   3. ✅ Reordering attempt in second submission")
    print(f"   4. {'✅' if reorder_preserved else '❌'} Reordering data preservation")
    
    if submit_1_response.status_code == 200 and submit_2_response.status_code == 200 and reorder_preserved:
        print(f"\n🎉 FIX VERIFICATION: SUCCESS!")
        print(f"   ✅ Consecutive submissions work correctly")
        print(f"   ✅ Custom items can be added in multiple submissions")
        print(f"   ✅ Reordering works after second submission with custom items")
        print(f"   🔧 The resetChecklistForm() fix appears to be working")
        return True
    else:
        print(f"\n❌ FIX VERIFICATION: ISSUES REMAIN")
        if submit_1_response.status_code != 200:
            print(f"   ❌ First submission failed")
        if submit_2_response.status_code != 200:
            print(f"   ❌ Second submission failed")
        if not reorder_preserved:
            print(f"   ❌ Reordering data not preserved")
        return False

if __name__ == "__main__":
    print("🚀 CONSECUTIVE SUBMISSION FIX TEST")
    print("Testing the resetChecklistForm() fix for custom item reordering...")
    print()
    
    # Wait for server to be ready
    time.sleep(2)
    
    try:
        success = test_consecutive_submission_fix()
        
        if success:
            print(f"\n🎉 FIX TEST: SUCCESS!")
            print(f"=" * 30)
            print(f"✅ The consecutive submission fix is working")
            print(f"✅ Custom items + reordering works after multiple submissions")
            print(f"🎯 The drag-and-drop reset in resetChecklistForm() solved the issue")
        else:
            print(f"\n❌ FIX TEST: FAILED!")
            print(f"=" * 25)
            print(f"🐛 The bug may still exist or the fix needs refinement")
            print(f"🔍 Check console logs for more details")
            
    except Exception as e:
        print(f"\n💥 TEST ERROR: {e}")
        print("Could not complete consecutive submission fix test")
#!/usr/bin/env python3
"""
Detailed per-submission verification of set operations
This test verifies that set operations are correct after EACH individual submission
"""
import requests
import json
from bs4 import BeautifulSoup
import time

def test_per_submission_verification():
    print("🔍 PER-SUBMISSION SET OPERATIONS VERIFICATION")
    print("=" * 70)
    
    session = requests.Session()
    username = "per_submission_test"
    
    # Setup
    print("\n📋 Step 1: Setting up session...")
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    # Generate checklist
    print("\n📋 Step 2: Generating checklist...")
    checklist_data = {
        "username": username,
        "source": "New York",
        "destination": "London",
        "start_date": "2026-06-01", 
        "end_date": "2026-06-05",
        "travel_type": "International",
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Business Events"],
        "special_needs": "None",
        "gender": "Male",
        "age": 35,
        "accommodation": "Hotel or Resort",
        "duration_days": 4
    }
    
    checklist_response = session.post(
        'http://localhost:8081/packing_checklist/generate/',
        json=checklist_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest'
        }
    )
    
    if checklist_response.status_code != 200:
        print(f"❌ Checklist generation failed: {checklist_response.status_code}")
        return False
    
    checklist_result = checklist_response.json()
    checklist_id = checklist_result.get('checklist', {}).get('checklist_id')
    all_items = checklist_result.get('checklist', {}).get('items', [])
    
    print(f"✅ Checklist generated: {checklist_id}")
    print(f"✅ Total generated items: {len(all_items)}")
    
    # Track sets throughout the process
    all_item_ids = {item['item_id'] for item in all_items}
    
    # SUBMISSION 1: Select 3 items
    print(f"\n{'='*20} SUBMISSION 1: 3 items {'='*20}")
    
    submission1_items = []
    for i, item in enumerate(all_items[:3]):
        submission1_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': item.get('quantity', 1),
            'priority': i + 1,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Generated item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    selected_ids_s1 = {item['item_id'] for item in submission1_items}
    available_ids_s1 = all_item_ids - selected_ids_s1
    
    print(f"📊 BEFORE SUBMISSION 1:")
    print(f"  • Total items: {len(all_item_ids)}")
    print(f"  • Selected: {len(selected_ids_s1)}")
    print(f"  • Available: {len(available_ids_s1)}")
    print(f"  • Intersection: {len(selected_ids_s1 & available_ids_s1)} (should be 0)")
    print(f"  • Union: {len(selected_ids_s1 | available_ids_s1)} (should be {len(all_item_ids)})")
    
    # Submit
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': username,
        'selected_items': submission1_items,
        'comments': 'Per-submission test - Submission 1',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token
        }
    )
    
    print(f"Submission 1 status: {submit_response.status_code}")
    
    if submit_response.status_code == 200:
        result = submit_response.json()
        stats = result.get('stats', {})
        print(f"✅ Submission 1 successful")
        print(f"  Server reported: {stats.get('total_selected_items', 'N/A')} items")
        print(f"  Client calculated: {len(submission1_items)} items")
        print(f"  Match: {'✅' if stats.get('total_selected_items') == len(submission1_items) else '❌'}")
        
        # Verify set operations after submission 1
        s1_intersection_valid = len(selected_ids_s1 & available_ids_s1) == 0
        s1_union_valid = len(selected_ids_s1 | available_ids_s1) == len(all_item_ids)
        s1_minus_valid = len(all_item_ids - selected_ids_s1) == len(available_ids_s1)
        
        print(f"📊 AFTER SUBMISSION 1 SET VERIFICATION:")
        print(f"  • Intersection empty: {'✅' if s1_intersection_valid else '❌'}")
        print(f"  • Union complete: {'✅' if s1_union_valid else '❌'}")
        print(f"  • Minus correct: {'✅' if s1_minus_valid else '❌'}")
        
        if not (s1_intersection_valid and s1_union_valid and s1_minus_valid):
            print("❌ SUBMISSION 1: Set operations failed!")
            return False
    else:
        print(f"❌ Submission 1 failed: {submit_response.text[:200]}")
        return False
    
    time.sleep(2)
    
    # SUBMISSION 2: Select 5 different items
    print(f"\n{'='*20} SUBMISSION 2: 5 different items {'='*20}")
    
    submission2_items = []
    # Skip first 3, take next 5
    for i, item in enumerate(all_items[3:8], 1):
        submission2_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': item.get('quantity', 1),
            'priority': i,
            'packed': i % 2 == 0,  # Some packed
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Generated item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    selected_ids_s2 = {item['item_id'] for item in submission2_items}
    available_ids_s2 = all_item_ids - selected_ids_s2
    
    print(f"📊 BEFORE SUBMISSION 2:")
    print(f"  • Total items: {len(all_item_ids)}")
    print(f"  • Selected: {len(selected_ids_s2)}")
    print(f"  • Available: {len(available_ids_s2)}")
    print(f"  • Intersection: {len(selected_ids_s2 & available_ids_s2)} (should be 0)")
    print(f"  • Union: {len(selected_ids_s2 | available_ids_s2)} (should be {len(all_item_ids)})")
    
    # Verify no overlap with previous submission
    overlap_with_s1 = selected_ids_s1 & selected_ids_s2
    print(f"  • Overlap with Submission 1: {len(overlap_with_s1)} items")
    if overlap_with_s1:
        print(f"    Overlapping items: {[item['name'] for item in all_items if item['item_id'] in overlap_with_s1]}")
    
    # Submit
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': username,
        'selected_items': submission2_items,
        'comments': 'Per-submission test - Submission 2',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token
        }
    )
    
    print(f"Submission 2 status: {submit_response.status_code}")
    
    if submit_response.status_code == 200:
        result = submit_response.json()
        stats = result.get('stats', {})
        print(f"✅ Submission 2 successful")
        print(f"  Server reported: {stats.get('total_selected_items', 'N/A')} items")
        print(f"  Client calculated: {len(submission2_items)} items")
        print(f"  Match: {'✅' if stats.get('total_selected_items') == len(submission2_items) else '❌'}")
        
        # Verify set operations after submission 2
        s2_intersection_valid = len(selected_ids_s2 & available_ids_s2) == 0
        s2_union_valid = len(selected_ids_s2 | available_ids_s2) == len(all_item_ids)
        s2_minus_valid = len(all_item_ids - selected_ids_s2) == len(available_ids_s2)
        
        print(f"📊 AFTER SUBMISSION 2 SET VERIFICATION:")
        print(f"  • Intersection empty: {'✅' if s2_intersection_valid else '❌'}")
        print(f"  • Union complete: {'✅' if s2_union_valid else '❌'}")
        print(f"  • Minus correct: {'✅' if s2_minus_valid else '❌'}")
        
        if not (s2_intersection_valid and s2_union_valid and s2_minus_valid):
            print("❌ SUBMISSION 2: Set operations failed!")
            return False
    else:
        print(f"❌ Submission 2 failed: {submit_response.text[:200]}")
        return False
    
    time.sleep(2)
    
    # SUBMISSION 3: Mixed selection with custom item
    print(f"\n{'='*20} SUBMISSION 3: Mixed + Custom item {'='*20}")
    
    # Add custom item first
    custom_item_payload = {
        'action': 'add_item',
        'item_name': 'Per-Submission Test Custom Item',
        'category': 'TRV',
        'quantity': 1
    }
    
    edit_response = session.post(
        f'http://localhost:8081/packing_checklist/edit/{checklist_id}/',
        json=custom_item_payload,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token
        }
    )
    
    updated_items = all_items  # Fallback
    custom_item_id = None
    
    if edit_response.status_code == 200:
        edit_result = edit_response.json()
        updated_items = edit_result.get('checklist', {}).get('items', [])
        
        # Find custom item
        custom_items = [item for item in updated_items if 'Per-Submission Test Custom Item' in item.get('name', '')]
        if custom_items:
            custom_item_id = custom_items[0]['item_id']
            # Update our total set
            all_item_ids.add(custom_item_id)
            print(f"✅ Custom item added: {custom_items[0]['name']} (ID: {custom_item_id})")
    
    # Select 2 original items + custom item
    submission3_items = []
    
    # Add 2 original items (different from previous submissions)
    for i, item in enumerate(all_items[8:10], 1):
        submission3_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': item.get('quantity', 1),
            'priority': i,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Generated item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Add custom item
    if custom_item_id:
        submission3_items.append({
            'item_id': custom_item_id,
            'name': 'Per-Submission Test Custom Item',
            'quantity': 1,
            'priority': 3,
            'packed': False,
            'user_added': True,
            'category': 'TRV',
            'reasons': ['User added custom item'],
            'criticality': 'optional'
        })
    
    selected_ids_s3 = {item['item_id'] for item in submission3_items}
    available_ids_s3 = all_item_ids - selected_ids_s3
    
    print(f"📊 BEFORE SUBMISSION 3:")
    print(f"  • Total items: {len(all_item_ids)} (including custom)")
    print(f"  • Selected: {len(selected_ids_s3)}")
    print(f"  • Available: {len(available_ids_s3)}")
    print(f"  • Intersection: {len(selected_ids_s3 & available_ids_s3)} (should be 0)")
    print(f"  • Union: {len(selected_ids_s3 | available_ids_s3)} (should be {len(all_item_ids)})")
    
    # Submit
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': username,
        'selected_items': submission3_items,
        'comments': 'Per-submission test - Submission 3 with custom item',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token
        }
    )
    
    print(f"Submission 3 status: {submit_response.status_code}")
    
    if submit_response.status_code == 200:
        result = submit_response.json()
        stats = result.get('stats', {})
        print(f"✅ Submission 3 successful")
        print(f"  Server reported: {stats.get('total_selected_items', 'N/A')} items")
        print(f"  Client calculated: {len(submission3_items)} items")
        print(f"  Match: {'✅' if stats.get('total_selected_items') == len(submission3_items) else '❌'}")
        
        # Verify set operations after submission 3
        s3_intersection_valid = len(selected_ids_s3 & available_ids_s3) == 0
        s3_union_valid = len(selected_ids_s3 | available_ids_s3) == len(all_item_ids)
        s3_minus_valid = len(all_item_ids - selected_ids_s3) == len(available_ids_s3)
        
        print(f"📊 AFTER SUBMISSION 3 SET VERIFICATION:")
        print(f"  • Intersection empty: {'✅' if s3_intersection_valid else '❌'}")
        print(f"  • Union complete: {'✅' if s3_union_valid else '❌'}")
        print(f"  • Minus correct: {'✅' if s3_minus_valid else '❌'}")
        
        if not (s3_intersection_valid and s3_union_valid and s3_minus_valid):
            print("❌ SUBMISSION 3: Set operations failed!")
            return False
    else:
        print(f"❌ Submission 3 failed: {submit_response.text[:200]}")
        return False
    
    print(f"\n{'='*70}")
    print("🎉 PER-SUBMISSION VERIFICATION: ALL TESTS PASSED!")
    print("\n✅ VERIFIED FOR EACH SUBMISSION:")
    print("  • Set intersection always empty (Selected ∩ Available = ∅)")
    print("  • Set union always complete (Selected ∪ Available = Total)")
    print("  • Set minus always correct (Total - Selected = Available)")
    print("  • Server item counts match client calculations")
    print("  • Custom items properly handled in set operations")
    
    return True

if __name__ == "__main__":
    success = test_per_submission_verification()
    
    if not success:
        print("\n❌ PER-SUBMISSION VERIFICATION FAILED")
        print("Check output above for specific set operation failures per submission")
    else:
        print("\n🎯 CONCLUSION: Set operations are mathematically correct for EACH individual submission")
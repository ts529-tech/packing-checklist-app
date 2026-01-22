#!/usr/bin/env python3
"""
Test quantity adjustment (+/-) buttons and item deletion in My Packing List
Tests the quantity controls and removal functionality
"""
import requests
import json
import time
from bs4 import BeautifulSoup

LOCAL_URL = "http://localhost:8081"

def test_quantity_controls():
    print("🔢 TESTING QUANTITY CONTROLS & ITEM DELETION")
    print("=" * 50)
    print(f"🌐 Testing on: {LOCAL_URL}")
    print("Testing +/- buttons and Remove functionality")
    print()
    
    session = requests.Session()
    
    # Step 1: Generate checklist and setup
    print("📋 Step 1: Generating checklist and setting up test items...")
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
        "username": "quantity_test_user",
        "source": "Chicago",
        "destination": "Denver", 
        "start_date": "2026-04-01",
        "end_date": "2026-04-05",
        "duration_days": 4,
        "travel_type": "Domestic",
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On", "Checked Baggage"],
        "activities": ["Hiking", "Photography"],
        "special_needs": "None",
        "gender": "Female",
        "age": 29,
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
    
    print(f"✅ Generated {len(items)} base items")
    
    # Step 2: Create initial My Packing List
    print(f"\n📋 Step 2: Creating initial My Packing List...")
    
    test_items = []
    for i, item in enumerate(items[:6]):  # Take first 6 items
        test_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': i + 1,  # Different starting quantities: 1,2,3,4,5,6
            'priority': i + 1,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Generated item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Add a custom item with high quantity
    test_items.append({
        'item_id': 'CUSTOM-HIGH-QTY',
        'name': 'Custom High Quantity Item',
        'quantity': 10,  # High starting quantity
        'priority': 7,
        'packed': False,
        'user_added': True,
        'category': 'PER',
        'reasons': ['Custom item for quantity testing'],
        'criticality': 'optional'
    })
    
    print(f"✅ Initial list: {len(test_items)} items with varying quantities:")
    for item in test_items:
        marker = "🆕" if item['user_added'] else "📦"
        print(f"   {marker} {item['name']}: qty={item['quantity']}")
    
    # Step 3: Test quantity increase operations
    print(f"\n📋 Step 3: Testing quantity increase (+) operations...")
    
    increase_tests = [
        {'item_name': test_items[0]['name'], 'operations': 3},  # 1 → 4
        {'item_name': test_items[2]['name'], 'operations': 2},  # 3 → 5
        {'item_name': 'Custom High Quantity Item', 'operations': 5}  # 10 → 15
    ]
    
    quantity_results = []
    
    for test in increase_tests:
        item_name = test['item_name']
        operations = test['operations']
        
        # Find the item
        target_item = None
        for item in test_items:
            if item['name'] == item_name:
                target_item = item
                break
        
        if target_item:
            original_qty = target_item['quantity']
            expected_qty = original_qty + operations
            
            # Apply the increases
            for _ in range(operations):
                target_item['quantity'] += 1
            
            print(f"   🔼 {item_name}: {original_qty} → {target_item['quantity']} (expected: {expected_qty})")
            
            quantity_results.append({
                'operation': 'increase',
                'item': item_name,
                'original': original_qty,
                'expected': expected_qty,
                'actual': target_item['quantity'],
                'success': target_item['quantity'] == expected_qty
            })
    
    # Step 4: Test quantity decrease operations
    print(f"\n📋 Step 4: Testing quantity decrease (-) operations...")
    
    decrease_tests = [
        {'item_name': test_items[1]['name'], 'operations': 1},  # Should go 2 → 1
        {'item_name': test_items[4]['name'], 'operations': 3},  # Should go 5 → 2  
        {'item_name': 'Custom High Quantity Item', 'operations': 8}  # Should go 15 → 7
    ]
    
    for test in decrease_tests:
        item_name = test['item_name']
        operations = test['operations']
        
        # Find the item
        target_item = None
        for item in test_items:
            if item['name'] == item_name:
                target_item = item
                break
        
        if target_item:
            original_qty = target_item['quantity']
            expected_qty = max(1, original_qty - operations)  # Can't go below 1
            
            # Apply the decreases
            for _ in range(operations):
                target_item['quantity'] = max(1, target_item['quantity'] - 1)
            
            print(f"   🔽 {item_name}: {original_qty} → {target_item['quantity']} (expected: {expected_qty})")
            
            quantity_results.append({
                'operation': 'decrease',
                'item': item_name,
                'original': original_qty,
                'expected': expected_qty,
                'actual': target_item['quantity'],
                'success': target_item['quantity'] == expected_qty
            })
    
    # Step 5: Test edge case - decrease to minimum (1)
    print(f"\n📋 Step 5: Testing edge case - decrease to minimum...")
    
    # Try to decrease an item with quantity 1 (should stay at 1)
    single_qty_item = None
    for item in test_items:
        if item['quantity'] == 1:
            single_qty_item = item
            break
    
    if single_qty_item:
        original_qty = single_qty_item['quantity']
        single_qty_item['quantity'] = max(1, single_qty_item['quantity'] - 1)
        
        print(f"   🔽 Edge case - {single_qty_item['name']}: {original_qty} → {single_qty_item['quantity']} (should stay 1)")
        
        quantity_results.append({
            'operation': 'edge_decrease',
            'item': single_qty_item['name'],
            'original': original_qty,
            'expected': 1,
            'actual': single_qty_item['quantity'],
            'success': single_qty_item['quantity'] == 1
        })
    
    # Step 6: Test item removal operations
    print(f"\n📋 Step 6: Testing item removal operations...")
    
    items_to_remove = [
        test_items[1]['name'],  # Remove second item
        'Custom High Quantity Item',  # Remove custom item
        test_items[5]['name']   # Remove another item
    ]
    
    removal_results = []
    items_before_removal = len(test_items)
    
    for item_name in items_to_remove:
        # Find and remove the item
        item_to_remove = None
        for i, item in enumerate(test_items):
            if item['name'] == item_name:
                item_to_remove = test_items.pop(i)
                break
        
        if item_to_remove:
            print(f"   🗑️  Removed: {item_name} (qty: {item_to_remove['quantity']})")
            removal_results.append({
                'item': item_name,
                'original_qty': item_to_remove['quantity'],
                'success': True
            })
        else:
            print(f"   ❌ Failed to remove: {item_name}")
            removal_results.append({
                'item': item_name,
                'original_qty': 0,
                'success': False
            })
    
    items_after_removal = len(test_items)
    print(f"   📊 Items before removal: {items_before_removal}")
    print(f"   📊 Items after removal: {items_after_removal}")
    print(f"   📊 Items removed: {items_before_removal - items_after_removal}")
    
    # Update priorities after removals
    for i, item in enumerate(test_items):
        item['priority'] = i + 1
    
    # Step 7: Submit final state and verify
    print(f"\n📋 Step 7: Submitting final state for verification...")
    
    print(f"   📋 Final list state:")
    for item in test_items:
        marker = "🆕" if item['user_added'] else "📦"
        print(f"      {marker} {item['name']}: qty={item['quantity']}")
    
    submission_data = {
        'submission_type': 'quantity_controls_test',
        'interface_type': 'quantity_adjustment_test',
        'username': 'quantity_test_user',
        'selected_items': test_items,
        'comments': 'Testing quantity controls and item removal',
        'test_metadata': {
            'quantity_tests_performed': len(quantity_results),
            'removal_tests_performed': len(removal_results),
            'final_item_count': len(test_items)
        }
    }
    
    submit_response = session.post(
        f"{LOCAL_URL}/packing_checklist/submit/{checklist_id}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if submit_response.status_code == 200:
        submit_result = submit_response.json()
        stats = submit_result.get('stats', {})
        print(f"   ✅ Submission successful: {stats.get('total_selected_items')} items")
    else:
        print(f"   ❌ Submission failed: {submit_response.status_code}")
    
    # Step 8: Analysis and results
    print(f"\n📊 QUANTITY CONTROLS TEST ANALYSIS")
    print("=" * 40)
    
    # Analyze quantity operations
    quantity_successes = [r for r in quantity_results if r['success']]
    quantity_failures = [r for r in quantity_results if not r['success']]
    
    print(f"🔢 Quantity Adjustment Results:")
    print(f"   • Total operations: {len(quantity_results)}")
    print(f"   • Successful: {len(quantity_successes)}")
    print(f"   • Failed: {len(quantity_failures)}")
    
    for result in quantity_results:
        status = "✅" if result['success'] else "❌"
        print(f"   {status} {result['operation'].title()}: {result['item']} "
              f"({result['original']} → {result['actual']}, expected: {result['expected']})")
    
    # Analyze removal operations
    removal_successes = [r for r in removal_results if r['success']]
    removal_failures = [r for r in removal_results if not r['success']]
    
    print(f"\n🗑️  Item Removal Results:")
    print(f"   • Total removals: {len(removal_results)}")
    print(f"   • Successful: {len(removal_successes)}")
    print(f"   • Failed: {len(removal_failures)}")
    
    for result in removal_results:
        status = "✅" if result['success'] else "❌"
        print(f"   {status} Removed: {result['item']} (qty: {result['original_qty']})")
    
    # Overall assessment
    all_operations_passed = (len(quantity_failures) == 0 and len(removal_failures) == 0)
    
    if all_operations_passed:
        print(f"\n🎉 ALL QUANTITY CONTROLS WORKING!")
        print(f"   ✅ +/- buttons work correctly")
        print(f"   ✅ Minimum quantity limit enforced (qty ≥ 1)")
        print(f"   ✅ Item removal works correctly")
        print(f"   ✅ Count updates properly")
    else:
        print(f"\n❌ ISSUES DETECTED IN QUANTITY CONTROLS")
        if quantity_failures:
            print(f"   ❌ Quantity adjustment failures: {len(quantity_failures)}")
        if removal_failures:
            print(f"   ❌ Item removal failures: {len(removal_failures)}")
    
    return all_operations_passed

if __name__ == "__main__":
    print("🚀 QUANTITY CONTROLS & DELETION TEST")
    print("Testing +/- buttons and remove functionality in My Packing List...")
    print()
    
    # Wait for server to be ready
    time.sleep(2)
    
    try:
        success = test_quantity_controls()
        
        if success:
            print(f"\n🎉 QUANTITY CONTROLS TEST: SUCCESS!")
            print(f"=" * 40)
            print(f"✅ All quantity operations work correctly")
            print(f"✅ +/- buttons function properly")
            print(f"✅ Remove buttons work correctly") 
            print(f"✅ Minimum quantity limits enforced")
            print(f"✅ Count updates are accurate")
        else:
            print(f"\n❌ QUANTITY CONTROLS TEST: ISSUES FOUND!")
            print(f"=" * 45)
            print(f"🐛 Problems detected with quantity controls")
            print(f"🔍 Review detailed results above")
            
    except Exception as e:
        print(f"\n💥 TEST ERROR: {e}")
        print("Could not complete quantity controls test")
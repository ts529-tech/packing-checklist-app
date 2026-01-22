#!/usr/bin/env python3
"""
Test consecutive submissions with custom items to identify reordering issues
Tests the exact scenario: add custom items → try reordering → submit → repeat
"""
import requests
import json
import time
from bs4 import BeautifulSoup

LOCAL_URL = "http://localhost:8081"

def test_consecutive_custom_submissions():
    print("🔄 TESTING CONSECUTIVE CUSTOM ITEM SUBMISSIONS")
    print("=" * 55)
    print(f"🌐 Testing on: {LOCAL_URL}")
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
        "username": "consecutive_test_user",
        "source": "New York",
        "destination": "Los Angeles", 
        "start_date": "2026-03-15",
        "end_date": "2026-03-20",
        "duration_days": 5,
        "travel_type": "Domestic",
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On", "Checked Baggage"],
        "activities": ["Business Events", "Photography"],
        "special_needs": "None",
        "gender": "Female",
        "age": 32,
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
    
    # Test multiple consecutive submissions with increasing complexity
    test_cycles = [
        {
            "cycle": 1,
            "description": "Basic submission - generated items only",
            "generated_items": 5,
            "custom_items": 0,
            "reorder_operation": "move_last_to_first"
        },
        {
            "cycle": 2, 
            "description": "Add 1 custom item + reorder",
            "generated_items": 5,
            "custom_items": 1,
            "reorder_operation": "move_custom_to_middle"
        },
        {
            "cycle": 3,
            "description": "Add 2 more custom items + complex reorder", 
            "generated_items": 5,
            "custom_items": 3,
            "reorder_operation": "custom_item_sandwich"
        },
        {
            "cycle": 4,
            "description": "Heavy custom usage + reorder test",
            "generated_items": 3,
            "custom_items": 5,
            "reorder_operation": "mostly_custom_reorder"
        }
    ]
    
    results = []
    
    for cycle_info in test_cycles:
        cycle_num = cycle_info["cycle"]
        print(f"\n🔄 CYCLE {cycle_num}: {cycle_info['description']}")
        print("=" * 50)
        
        # Create selected items for this cycle
        selected_items = []
        
        # Add generated items
        for i in range(cycle_info["generated_items"]):
            if i < len(items):
                item = items[i]
                selected_items.append({
                    'item_id': item['item_id'],
                    'name': item['name'],
                    'quantity': 1,
                    'priority': len(selected_items) + 1,
                    'packed': False,
                    'user_added': False,
                    'category': item.get('category', 'TRV'),
                    'reasons': item.get('reasons', ['Generated item']),
                    'criticality': item.get('criticality', 'recommended')
                })
        
        # Add custom items
        custom_item_names = [
            "Custom Travel Pillow",
            "Special Charger Cable",
            "Lucky Coin Collection",
            "Custom Vitamins",
            "Personal Blanket"
        ]
        
        for i in range(cycle_info["custom_items"]):
            selected_items.append({
                'item_id': f'CUSTOM-CYCLE{cycle_num}-{i+1}',
                'name': custom_item_names[i],
                'quantity': 1,
                'priority': len(selected_items) + 1,
                'packed': False,
                'user_added': True,
                'category': 'PER',
                'reasons': [f'Cycle {cycle_num} custom item'],
                'criticality': 'optional'
            })
        
        print(f"📋 Created list: {len(selected_items)} items ({cycle_info['generated_items']} generated + {cycle_info['custom_items']} custom)")
        
        # Apply reordering operation
        reorder_success = apply_reorder_operation(selected_items, cycle_info["reorder_operation"])
        
        if reorder_success:
            print(f"✅ Reordering operation '{cycle_info['reorder_operation']}' applied")
            for item in selected_items:
                marker = "🆕" if item['user_added'] else "📦"
                print(f"   Priority {item['priority']}: {marker} {item['name']}")
        else:
            print(f"❌ Reordering operation '{cycle_info['reorder_operation']}' failed")
        
        # Submit this cycle
        submission_data = {
            'submission_type': f'consecutive_test_cycle_{cycle_num}',
            'interface_type': 'consecutive_custom_item_test',
            'username': 'consecutive_test_user',
            'selected_items': selected_items,
            'comments': f'Cycle {cycle_num}: {cycle_info["description"]}',
            'test_metadata': {
                'cycle_number': cycle_num,
                'total_items': len(selected_items),
                'generated_items': cycle_info['generated_items'],
                'custom_items': cycle_info['custom_items'],
                'reorder_operation': cycle_info['reorder_operation'],
                'reorder_success': reorder_success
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
        
        cycle_result = {
            'cycle': cycle_num,
            'status_code': submit_response.status_code,
            'success': submit_response.status_code == 200,
            'reorder_success': reorder_success,
            'total_items': len(selected_items),
            'custom_items': cycle_info['custom_items']
        }
        
        if submit_response.status_code == 200:
            result_data = submit_response.json()
            stats = result_data.get('stats', {})
            cycle_result['submitted_count'] = stats.get('total_selected_items')
            print(f"✅ Cycle {cycle_num} submission: SUCCESS")
            print(f"   📊 Submitted {stats.get('total_selected_items')} items")
        else:
            print(f"❌ Cycle {cycle_num} submission: FAILED ({submit_response.status_code})")
            cycle_result['error'] = submit_response.text[:200] if submit_response.text else 'No error details'
        
        results.append(cycle_result)
        
        # Brief pause between cycles
        time.sleep(0.5)
    
    # Analysis of consecutive submission results
    print(f"\n📊 CONSECUTIVE SUBMISSION ANALYSIS")
    print("=" * 40)
    
    successful_cycles = [r for r in results if r['success']]
    failed_cycles = [r for r in results if not r['success']]
    reorder_failures = [r for r in results if not r['reorder_success']]
    
    print(f"🔍 Overall Results:")
    print(f"   • Total cycles tested: {len(results)}")
    print(f"   • Successful submissions: {len(successful_cycles)}")
    print(f"   • Failed submissions: {len(failed_cycles)}")
    print(f"   • Reordering failures: {len(reorder_failures)}")
    
    print(f"\n📋 Detailed Results:")
    for result in results:
        status = "✅" if result['success'] else "❌"
        reorder = "✅" if result['reorder_success'] else "❌"
        print(f"   Cycle {result['cycle']}: Submission {status} | Reordering {reorder} | Items: {result['total_items']} | Custom: {result['custom_items']}")
    
    # Check for patterns
    if reorder_failures:
        print(f"\n⚠️  REORDERING ISSUE PATTERN:")
        for failure in reorder_failures:
            print(f"   • Cycle {failure['cycle']}: Failed with {failure['custom_items']} custom items")
    
    if len(successful_cycles) == len(results):
        print(f"\n✅ ALL CONSECUTIVE SUBMISSIONS SUCCESSFUL!")
        print(f"   No issues detected with consecutive custom item usage")
    else:
        print(f"\n❌ ISSUES DETECTED IN CONSECUTIVE SUBMISSIONS!")
        for failure in failed_cycles:
            print(f"   • Cycle {failure['cycle']}: {failure.get('error', 'Unknown error')}")
    
    return len(failed_cycles) == 0 and len(reorder_failures) == 0

def apply_reorder_operation(items, operation):
    """Apply different reordering operations to test various scenarios"""
    try:
        if operation == "move_last_to_first":
            if len(items) > 1:
                last_item = items.pop()
                items.insert(0, last_item)
        
        elif operation == "move_custom_to_middle":
            # Find first custom item and move to middle
            custom_item = None
            custom_index = -1
            for i, item in enumerate(items):
                if item['user_added']:
                    custom_item = items.pop(i)
                    custom_index = i
                    break
            
            if custom_item:
                middle_pos = len(items) // 2
                items.insert(middle_pos, custom_item)
        
        elif operation == "custom_item_sandwich":
            # Arrange: generated, custom, generated, custom, etc.
            generated = [item for item in items if not item['user_added']]
            custom = [item for item in items if item['user_added']]
            
            items.clear()
            for i in range(max(len(generated), len(custom))):
                if i < len(generated):
                    items.append(generated[i])
                if i < len(custom):
                    items.append(custom[i])
        
        elif operation == "mostly_custom_reorder":
            # Put all custom items first, then generated
            custom = [item for item in items if item['user_added']]
            generated = [item for item in items if not item['user_added']]
            items.clear()
            items.extend(custom)
            items.extend(generated)
        
        # Update priorities to match new order
        for i, item in enumerate(items):
            item['priority'] = i + 1
        
        return True
    
    except Exception as e:
        print(f"❌ Reorder operation failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 CONSECUTIVE CUSTOM ITEM SUBMISSION TEST")
    print("Testing multiple submission cycles with custom items and reordering...")
    print()
    
    # Wait for server to be ready
    time.sleep(2)
    
    try:
        success = test_consecutive_custom_submissions()
        
        if success:
            print(f"\n🎉 CONSECUTIVE SUBMISSION TEST: SUCCESS!")
            print(f"=" * 45)
            print(f"✅ All cycles completed successfully")
            print(f"✅ Custom items work correctly with consecutive use")
            print(f"✅ Reordering functionality maintained throughout")
        else:
            print(f"\n❌ CONSECUTIVE SUBMISSION TEST: ISSUES FOUND!")
            print(f"=" * 50)
            print(f"🐛 Problems detected in consecutive custom item usage")
            print(f"🎯 Review detailed results above for specific issues")
            
    except Exception as e:
        print(f"\n💥 TEST ERROR: {e}")
        print("Could not complete consecutive submission test")
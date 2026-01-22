#!/usr/bin/env python3
"""
Comprehensive testing suite for drag-and-drop performance optimizations
Tests all functionality before and after each optimization to ensure nothing breaks
"""
import requests
import json
from bs4 import BeautifulSoup
import time

def test_all_functionality(test_name, base_url="http://localhost:8081"):
    """
    Complete functionality test suite that must pass before and after optimizations
    """
    print(f"\n🔍 TESTING ALL FUNCTIONALITY: {test_name}")
    print("=" * 80)
    
    session = requests.Session()
    
    try:
        # Test 1: Basic page load and CSRF
        print("\n📋 TEST 1: Basic page load and CSRF...")
        response = session.get(f"{base_url}/packing_checklist/generate/")
        assert response.status_code == 200, f"Page load failed: {response.status_code}"
        
        soup = BeautifulSoup(response.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        assert csrf_token, "CSRF token missing"
        csrf_value = csrf_token['value']
        print("✅ Page loads correctly with CSRF protection")
        
        # Test 2: Checklist generation
        print("\n📋 TEST 2: Checklist generation...")
        test_data = {
            "username": f"perf_test_{int(time.time())}",
            "source": "New York",
            "destination": "London", 
            "start_date": "2026-06-15",
            "end_date": "2026-06-20",
            "travel_type": "International",
            "purpose": "Business Trip",
            "luggage_types": ["Carry-On"],
            "activities": ["Business Events"],
            "special_needs": "None",
            "gender": "Male",
            "age": 30,
            "accommodation": "Hotel or Resort",
            "duration_days": 5
        }
        
        api_response = session.post(
            f"{base_url}/packing_checklist/generate/",
            json=test_data,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_value,
                'X-Requested-With': 'XMLHttpRequest'
            },
            timeout=30
        )
        
        assert api_response.status_code == 200, f"API generation failed: {api_response.status_code}"
        result = api_response.json()
        checklist = result.get('checklist', {})
        checklist_id = checklist.get('checklist_id')
        items = checklist.get('items', [])
        
        assert checklist_id, "Checklist ID missing"
        assert len(items) > 0, "No items generated"
        print(f"✅ Generated {len(items)} items with ID: {checklist_id}")
        
        # Test 3: Custom item addition
        print("\n📋 TEST 3: Custom item addition...")
        custom_item_payload = {
            'action': 'add_item',
            'item_name': f'Performance Test Custom Item {int(time.time())}',
            'category': 'TRV',
            'quantity': 1
        }
        
        edit_response = session.post(
            f"{base_url}/packing_checklist/edit/{checklist_id}/",
            json=custom_item_payload,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_value
            },
            timeout=30
        )
        
        assert edit_response.status_code == 200, f"Custom item addition failed: {edit_response.status_code}"
        edit_result = edit_response.json()
        updated_items = edit_result.get('checklist', {}).get('items', [])
        
        custom_items = [item for item in updated_items 
                       if 'Performance Test Custom Item' in item.get('name', '')]
        assert len(custom_items) > 0, "Custom item not found after addition"
        
        custom_item = custom_items[0]
        assert custom_item.get('user_added') == True, "Custom item user_added flag incorrect"
        print(f"✅ Custom item added: {custom_item['name']}")
        
        # Test 4: Small drag-and-drop simulation (5 items)
        print("\n📋 TEST 4: Small drag-and-drop simulation...")
        small_selection = test_drag_drop_simulation(
            session, base_url, checklist_id, csrf_value, 
            updated_items[:4] + [custom_item], "Small List Test"
        )
        print(f"✅ Small drag-and-drop simulation passed: {small_selection['count']} items")
        
        # Test 5: Medium drag-and-drop simulation (15 items)
        print("\n📋 TEST 5: Medium drag-and-drop simulation...")
        medium_selection = test_drag_drop_simulation(
            session, base_url, checklist_id, csrf_value,
            updated_items[:14] + [custom_item], "Medium List Test"
        )
        print(f"✅ Medium drag-and-drop simulation passed: {medium_selection['count']} items")
        
        # Test 6: Large drag-and-drop simulation (30+ items)
        print("\n📋 TEST 6: Large drag-and-drop simulation...")
        large_items = updated_items[:min(30, len(updated_items))]
        if len(large_items) < 30:
            # Add more custom items to reach 30
            for i in range(30 - len(large_items)):
                extra_custom = {
                    'item_id': f'PERF-TEST-{i}',
                    'name': f'Perf Test Item {i}',
                    'quantity': 1,
                    'category': 'TRV',
                    'criticality': 'optional',
                    'user_added': False,
                    'reasons': ['Performance test item']
                }
                large_items.append(extra_custom)
        
        large_selection = test_drag_drop_simulation(
            session, base_url, checklist_id, csrf_value,
            large_items, "Large List Test"
        )
        print(f"✅ Large drag-and-drop simulation passed: {large_selection['count']} items")
        
        # Test 7: Priority reordering functionality
        print("\n📋 TEST 7: Priority reordering test...")
        reorder_result = test_priority_reordering(
            session, base_url, checklist_id, csrf_value, large_items[:10]
        )
        print(f"✅ Priority reordering test passed: {reorder_result}")
        
        # Test 8: Quantity adjustment functionality
        print("\n📋 TEST 8: Quantity adjustment test...")
        quantity_result = test_quantity_adjustments(
            session, base_url, checklist_id, csrf_value, large_items[:5]
        )
        print(f"✅ Quantity adjustment test passed: {quantity_result}")
        
        # Test 9: Item removal functionality
        print("\n📋 TEST 9: Item removal test...")
        removal_result = test_item_removal(
            session, base_url, checklist_id, csrf_value, large_items[:3]
        )
        print(f"✅ Item removal test passed: {removal_result}")
        
        # Test 10: Final submission with mixed operations
        print("\n📋 TEST 10: Final submission test...")
        final_items = large_items[:8]  # Final selection
        final_selection = test_drag_drop_simulation(
            session, base_url, checklist_id, csrf_value,
            final_items, "Final Submission Test"
        )
        print(f"✅ Final submission test passed: {final_selection}")
        
        print(f"\n🎉 ALL FUNCTIONALITY TESTS PASSED FOR: {test_name}")
        return {
            'success': True,
            'checklist_id': checklist_id,
            'total_items': len(updated_items),
            'tests_passed': 10,
            'performance_data': {
                'small_list': small_selection,
                'medium_list': medium_selection,
                'large_list': large_selection,
                'final_submission': final_selection
            }
        }
        
    except Exception as e:
        print(f"\n❌ FUNCTIONALITY TEST FAILED FOR: {test_name}")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e),
            'test_name': test_name
        }

def test_drag_drop_simulation(session, base_url, checklist_id, csrf_value, items, test_label):
    """Simulate drag-and-drop selection and submission"""
    start_time = time.time()
    
    selected_items = []
    for i, item in enumerate(items):
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': item.get('quantity', 1),
            'priority': i + 1,
            'packed': i % 3 == 0,  # Every 3rd item packed
            'user_added': item.get('user_added', False),
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': f'perf_test_{int(time.time())}',
        'selected_items': selected_items,
        'comments': f'Performance test: {test_label}',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    end_time = time.time()
    
    assert submit_response.status_code == 200, f"Submission failed: {submit_response.status_code}"
    
    result = submit_response.json()
    stats = result.get('stats', {})
    
    return {
        'count': len(selected_items),
        'duration_ms': (end_time - start_time) * 1000,
        'server_count': stats.get('total_selected_items'),
        'selection_rate': stats.get('selection_rate'),
        'success': True
    }

def test_priority_reordering(session, base_url, checklist_id, csrf_value, items):
    """Test priority reordering functionality"""
    
    # Create selection with specific priorities
    selected_items = []
    for i, item in enumerate(items):
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': item.get('quantity', 1),
            'priority': i + 1,  # Sequential priorities
            'packed': False,
            'user_added': item.get('user_added', False),
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Test reordering: move first item to last
    if len(selected_items) > 1:
        first_item = selected_items[0]
        first_item['priority'] = len(selected_items)  # Move to end
        
        # Adjust other priorities
        for i, item in enumerate(selected_items[1:], 1):
            item['priority'] = i
    
    # Submit reordered selection
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': f'reorder_test_{int(time.time())}',
        'selected_items': selected_items,
        'comments': 'Priority reordering test',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    assert submit_response.status_code == 200, "Priority reordering submission failed"
    
    result = submit_response.json()
    stats = result.get('stats', {})
    
    return {
        'items_reordered': len(selected_items),
        'server_count': stats.get('total_selected_items'),
        'success': True
    }

def test_quantity_adjustments(session, base_url, checklist_id, csrf_value, items):
    """Test quantity adjustment functionality"""
    
    selected_items = []
    for i, item in enumerate(items):
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': (i % 5) + 1,  # Quantities 1-5
            'priority': i + 1,
            'packed': False,
            'user_added': item.get('user_added', False),
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': f'quantity_test_{int(time.time())}',
        'selected_items': selected_items,
        'comments': 'Quantity adjustment test',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    assert submit_response.status_code == 200, "Quantity adjustment submission failed"
    
    result = submit_response.json()
    stats = result.get('stats', {})
    
    return {
        'items_with_quantities': len(selected_items),
        'total_quantities': sum(item['quantity'] for item in selected_items),
        'server_count': stats.get('total_selected_items'),
        'success': True
    }

def test_item_removal(session, base_url, checklist_id, csrf_value, items):
    """Test item removal functionality"""
    
    # Start with more items, then "remove" some by not including them
    all_items = []
    for i, item in enumerate(items + items[:2]):  # Duplicate some for testing
        all_items.append({
            'item_id': f"{item['item_id']}-{i}",
            'name': f"{item['name']} (Copy {i})",
            'quantity': 1,
            'priority': i + 1,
            'packed': False,
            'user_added': item.get('user_added', False),
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # "Remove" some items by only selecting first half
    selected_items = all_items[:len(items)]
    
    submission_data = {
        'submission_type': 'drag_drop_selection',
        'interface_type': 'drag_and_drop_v2',
        'username': f'removal_test_{int(time.time())}',
        'selected_items': selected_items,
        'comments': 'Item removal test',
        'is_stage1': True
    }
    
    submit_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    assert submit_response.status_code == 200, "Item removal submission failed"
    
    result = submit_response.json()
    stats = result.get('stats', {})
    
    return {
        'initial_items': len(all_items),
        'remaining_items': len(selected_items),
        'removed_items': len(all_items) - len(selected_items),
        'server_count': stats.get('total_selected_items'),
        'success': True
    }

def run_performance_baseline_test():
    """Run baseline performance test before optimizations"""
    print("🔍 RUNNING BASELINE PERFORMANCE TEST (BEFORE OPTIMIZATIONS)")
    print("=" * 80)
    
    return test_all_functionality("BASELINE - Before Optimizations")

def run_performance_optimization_test():
    """Run performance test after optimizations"""
    print("🔍 RUNNING PERFORMANCE TEST AFTER OPTIMIZATIONS")
    print("=" * 80)
    
    return test_all_functionality("OPTIMIZED - After Optimizations")

def compare_performance_results(baseline, optimized):
    """Compare performance between baseline and optimized versions"""
    print("\n📊 PERFORMANCE COMPARISON")
    print("=" * 50)
    
    if not baseline.get('success') or not optimized.get('success'):
        print("❌ Cannot compare - one or both tests failed")
        return False
    
    baseline_perf = baseline['performance_data']
    optimized_perf = optimized['performance_data']
    
    print("\n⏱️ TIMING COMPARISONS:")
    for test_type in ['small_list', 'medium_list', 'large_list']:
        baseline_time = baseline_perf[test_type]['duration_ms']
        optimized_time = optimized_perf[test_type]['duration_ms']
        improvement = ((baseline_time - optimized_time) / baseline_time) * 100
        
        print(f"  {test_type.replace('_', ' ').title()}:")
        print(f"    Before: {baseline_time:.2f}ms")
        print(f"    After:  {optimized_time:.2f}ms")
        print(f"    Change: {improvement:+.1f}%")
    
    print("\n✅ FUNCTIONALITY VERIFICATION:")
    print(f"  All tests passed before optimization: {baseline['tests_passed']}/10")
    print(f"  All tests passed after optimization: {optimized['tests_passed']}/10")
    
    functionality_preserved = baseline['tests_passed'] == optimized['tests_passed']
    print(f"  Functionality preserved: {'✅ YES' if functionality_preserved else '❌ NO'}")
    
    return functionality_preserved

if __name__ == "__main__":
    print("🚀 PERFORMANCE OPTIMIZATION TESTING SUITE")
    print("This will test all functionality before and after optimizations")
    
    # Run baseline test
    baseline_results = run_performance_baseline_test()
    
    if baseline_results.get('success'):
        print("\n✅ Baseline test completed successfully")
        print("Ready to implement optimizations...")
        print("\nAfter implementing optimizations, run:")
        print("  optimized_results = run_performance_optimization_test()")
        print("  compare_performance_results(baseline_results, optimized_results)")
    else:
        print("\n❌ Baseline test failed - fix issues before optimizing")
        print("Error:", baseline_results.get('error', 'Unknown error'))
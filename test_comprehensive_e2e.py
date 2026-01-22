#!/usr/bin/env python3
"""
Comprehensive End-to-End Test Suite
Tests: Form generation → Drag-and-drop selection → BigQuery submission → Production mode
"""

import requests
import json
import time
import random
from datetime import datetime

BASE_URL = "http://localhost:8081"

def test_form_generation():
    """Test checklist generation with valid inputs"""
    print("🔄 Testing Checklist Generation...")
    
    test_data = {
        "travel_type": "International",
        "destination": "Tokyo",
        "duration_days": 7,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography", "Wildlife & Nature"],  # Valid activities
        "gender": "Female",
        "age": 28,
        "accommodation": "Hotel or Resort",
        "user_id": "e2e_test_user"
    }
    
    response = requests.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=test_data,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    if response.status_code != 200:
        print(f"❌ Generation failed: {response.status_code}")
        print(f"Response: {response.text}")
        return None
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ Generation unsuccessful: {result.get('message')}")
        return None
    
    checklist = result.get('checklist', {})
    items = checklist.get('items', [])
    tasks = checklist.get('tasks', [])
    
    print(f"✅ Generated {len(items)} items and {len(tasks)} tasks")
    
    # Group items by criticality
    criticality_groups = {'mandatory': [], 'important': [], 'recommended': [], 'optional': []}
    for item in items:
        criticality = item.get('criticality', 'recommended')
        if criticality in criticality_groups:
            criticality_groups[criticality].append(item)
    
    print(f"   🔴 Mandatory: {len(criticality_groups['mandatory'])}")
    print(f"   🟡 Important: {len(criticality_groups['important'])}")  
    print(f"   🔵 Recommended: {len(criticality_groups['recommended'])}")
    print(f"   ⚪ Optional: {len(criticality_groups['optional'])}")
    
    return {
        'checklist_id': checklist.get('checklist_id'),
        'items': items,
        'tasks': tasks,
        'criticality_groups': criticality_groups
    }

def test_drag_drop_simulation(checklist_data):
    """Simulate drag-and-drop item selection"""
    print("\n🖱️  Testing Drag-and-Drop Simulation...")
    
    if not checklist_data:
        print("❌ No checklist data to test with")
        return None
    
    items = checklist_data['items']
    criticality_groups = checklist_data['criticality_groups']
    
    # Simulate user selections - all mandatory, some recommended
    selected_items = []
    priority = 1
    
    # Add all mandatory items (highest priority)
    for item in criticality_groups['mandatory']:
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': item['quantity'],
            'priority': priority,
            'packed': False,
            'reasons': ', '.join(item.get('reasons', []))
        })
        priority += 1
    
    # Add all important items
    for item in criticality_groups['important']:
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': item['quantity'],
            'priority': priority,
            'packed': False,
            'reasons': ', '.join(item.get('reasons', []))
        })
        priority += 1
        
    # Add some recommended items (simulate user choice)
    recommended_sample = random.sample(
        criticality_groups['recommended'], 
        min(15, len(criticality_groups['recommended']))
    )
    for item in recommended_sample:
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': item['quantity'],
            'priority': priority,
            'packed': False,
            'reasons': ', '.join(item.get('reasons', []))
        })
        priority += 1
    
    # Mark some items as packed (simulate user interaction)
    packed_count = min(10, len(selected_items))
    for i in range(packed_count):
        selected_items[i]['packed'] = True
        
    print(f"✅ Simulated selection of {len(selected_items)} items")
    print(f"📝 Marked {packed_count} items as packed")
    
    return selected_items

def test_submission_with_bigquery(checklist_id, selected_items):
    """Test submission to BigQuery"""
    print("\n💾 Testing Submission with BigQuery Integration...")
    
    submission_data = {
        'user_id': 'e2e_test_comprehensive',
        'comments': 'End-to-end test submission via drag-and-drop interface',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': sum(1 for item in selected_items if item['packed']),
        'overall_rating': 9,
        'completeness_rating': 8,
        'relevance_rating': 9,
        'practicality_rating': 8
    }
    
    submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
    response = requests.post(
        submit_url,
        json=submission_data,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    if response.status_code != 200:
        print(f"❌ Submission failed: {response.status_code}")
        print(f"Response: {response.text}")
        return False
    
    result = response.json()
    
    if result.get('success'):
        stats = result.get('stats', {})
        print("✅ Submission successful!")
        print(f"📊 Submission statistics:")
        print(f"   • Generated items: {stats.get('total_generated_items', 0)}")
        print(f"   • Selected items: {stats.get('total_selected_items', 0)}")
        print(f"   • Selection rate: {stats.get('selection_rate', 0)}%")
        print(f"   • Items packed: {stats.get('items_packed', 0)}")
        print(f"   • Interface: {stats.get('interface_used', 'unknown')}")
        
        return True
    else:
        print(f"❌ Submission failed: {result.get('message')}")
        return False

def test_ui_components():
    """Test UI component accessibility"""
    print("\n🌐 Testing UI Components...")
    
    try:
        response = requests.get(f"{BASE_URL}/packing_checklist/generate/", timeout=10)
        response.raise_for_status()
        
        html_content = response.text
        
        # Check for key UI components
        checks = [
            ('Drag-and-drop container', 'my-packing-list-card' in html_content),
            ('Drag handle icons', 'fa-grip-vertical' in html_content),
            ('Selected items list', 'selectedItemsList' in html_content),
            ('Drag initialization', 'initializeDragAndDrop' in html_content),
            ('Submit button', 'Submit My Packing List' in html_content),
            ('Auto-select functionality', 'selectAllRecommended' in html_content),
            ('Priority ordering', 'data-priority' in html_content)
        ]
        
        print("🔍 UI Component checks:")
        all_passed = True
        for check_name, passed in checks:
            status = "✅" if passed else "❌"
            print(f"   {status} {check_name}")
            if not passed:
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"❌ UI test failed: {e}")
        return False

def test_catalog_info():
    """Test catalog information endpoint"""
    print("\n📚 Testing Catalog Information...")
    
    try:
        response = requests.get(f"{BASE_URL}/packing_checklist/catalog/", timeout=10)
        response.raise_for_status()
        
        catalog_info = response.json()
        
        print(f"✅ Catalog Info Retrieved:")
        print(f"   • Total items: {catalog_info.get('total_items', 0)}")
        print(f"   • Categories: {len(catalog_info.get('categories', []))}")
        print(f"   • Seems valid: {catalog_info.get('total_items', 0) > 300}")  # Should be 378 with new engine
        
        return catalog_info.get('total_items', 0) > 300
        
    except Exception as e:
        print(f"❌ Catalog test failed: {e}")
        return False

def run_comprehensive_e2e_test():
    """Run the complete end-to-end test suite"""
    print("🎯 Comprehensive End-to-End Test Suite")
    print("=" * 70)
    print(f"🕒 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    test_results = {
        'ui_components': False,
        'catalog_info': False,
        'form_generation': False,
        'drag_drop_simulation': False,
        'bigquery_submission': False
    }
    
    # Test 1: UI Components
    test_results['ui_components'] = test_ui_components()
    
    # Test 2: Catalog Info
    test_results['catalog_info'] = test_catalog_info()
    
    # Test 3: Form Generation
    checklist_data = test_form_generation()
    test_results['form_generation'] = checklist_data is not None
    
    if checklist_data:
        # Test 4: Drag-and-Drop Simulation
        selected_items = test_drag_drop_simulation(checklist_data)
        test_results['drag_drop_simulation'] = selected_items is not None
        
        if selected_items:
            # Test 5: BigQuery Submission
            test_results['bigquery_submission'] = test_submission_with_bigquery(
                checklist_data['checklist_id'], selected_items
            )
    
    # Summary
    print(f"\n🎉 End-to-End Test Results:")
    print("=" * 70)
    
    total_tests = len(test_results)
    passed_tests = sum(1 for result in test_results.values() if result)
    
    for test_name, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall Result: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎊 ALL TESTS PASSED! System is working correctly with new AI engine.")
    else:
        print(f"⚠️  {total_tests - passed_tests} test(s) failed. Please review the output above.")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    print("⏳ Waiting for server to be ready...")
    time.sleep(3)
    
    success = run_comprehensive_e2e_test()
    exit(0 if success else 1)
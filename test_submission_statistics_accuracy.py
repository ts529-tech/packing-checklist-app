#!/usr/bin/env python3
"""
Test to verify submission response statistics are accurate
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_submission_statistics_accuracy():
    print("🔍 Testing Submission Response Statistics Accuracy")
    print("=" * 60)
    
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
    
    print(f"✅ Generated {len(items)} total items")
    
    # Step 2: Create test selections with known statistics
    print(f"\n📋 Step 2: Creating controlled test selections...")
    
    # Create selections with very specific, easy-to-verify statistics
    selected_items = []
    
    # Select first 10 items with specific pattern
    for i in range(10):
        item = items[i]
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': 1,
            'priority': i + 1,
            'packed': i < 4,  # First 4 items are packed
            'reasons': ', '.join(item.get('reasons', []))
        })
    
    # Calculate what the statistics SHOULD be
    total_generated = len(items)
    total_selected = len(selected_items)  # Should be 10
    items_packed_count = sum(1 for item in selected_items if item['packed'])  # Should be 4
    expected_selection_rate = round((total_selected / total_generated) * 100, 2)
    
    # Calculate criticality breakdown manually
    expected_criticality = {'mandatory': 0, 'important': 0, 'recommended': 0, 'optional': 0}
    for item in selected_items:
        criticality = item.get('criticality', 'recommended')
        if criticality in expected_criticality:
            expected_criticality[criticality] += 1
    
    print(f"📊 EXPECTED Statistics:")
    print(f"   • Total generated items: {total_generated}")
    print(f"   • Total selected items: {total_selected}")
    print(f"   • Items packed: {items_packed_count}")
    print(f"   • Selection rate: {expected_selection_rate}%")
    print(f"   • Criticality breakdown: {expected_criticality}")
    
    print(f"\n📦 Selected items breakdown:")
    for item in selected_items:
        packed_symbol = "✓" if item['packed'] else "⭘"
        print(f"   Priority {item['priority']}: {packed_symbol} {item['name']} ({item['criticality']})")
    
    # Step 3: Submit and check response statistics
    print(f"\n💾 Step 3: Submitting and checking response statistics...")
    
    submission_data = {
        'user_id': f'stats_test_{int(time.time())}',
        'comments': 'Testing submission response statistics accuracy',
        'selected_items': selected_items,
        'total_selected_items': total_selected,
        'items_packed': items_packed_count
    }
    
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
    
    # Step 4: Verify response statistics
    print(f"\n✅ Submission successful!")
    stats = submit_result.get('stats', {})
    
    print(f"\n🔍 ACTUAL Response Statistics:")
    actual_total_generated = stats.get('total_generated_items')
    actual_total_selected = stats.get('total_selected_items') 
    actual_items_packed = stats.get('items_packed')
    actual_selection_rate = stats.get('selection_rate')
    actual_criticality = stats.get('criticality_breakdown', {})
    
    print(f"   • Total generated items: {actual_total_generated}")
    print(f"   • Total selected items: {actual_total_selected}")
    print(f"   • Items packed: {actual_items_packed}")
    print(f"   • Selection rate: {actual_selection_rate}%")
    print(f"   • Criticality breakdown: {actual_criticality}")
    print(f"   • Interface used: {stats.get('interface_used')}")
    
    # Step 5: Accuracy verification
    print(f"\n🎯 ACCURACY VERIFICATION:")
    print("=" * 40)
    
    accuracy_checks = []
    
    # Check each statistic
    checks = [
        ("Total generated items", total_generated, actual_total_generated),
        ("Total selected items", total_selected, actual_total_selected),
        ("Items packed", items_packed_count, actual_items_packed),
        ("Selection rate", expected_selection_rate, actual_selection_rate)
    ]
    
    for name, expected, actual in checks:
        matches = expected == actual
        status = "✅" if matches else "❌"
        accuracy_checks.append(matches)
        print(f"{status} {name}: Expected {expected}, Got {actual}")
    
    # Check criticality breakdown
    criticality_matches = True
    for criticality, expected_count in expected_criticality.items():
        actual_count = actual_criticality.get(criticality, 0)
        if expected_count != actual_count:
            criticality_matches = False
            print(f"❌ {criticality} count: Expected {expected_count}, Got {actual_count}")
        else:
            print(f"✅ {criticality} count: {expected_count}")
    
    accuracy_checks.append(criticality_matches)
    
    # Final assessment
    all_accurate = all(accuracy_checks)
    
    print(f"\n📈 STATISTICS SOURCE ANALYSIS:")
    print("=" * 30)
    print(f"The response statistics come from:")
    print(f"   • total_generated_items: len(checklist_data['items']) = {actual_total_generated}")
    print(f"   • total_selected_items: request.data.get('total_selected_items') = {actual_total_selected}")
    print(f"   • items_packed: request.data.get('items_packed') = {actual_items_packed}")
    print(f"   • selection_rate: calculated as (selected/generated)*100 = {actual_selection_rate}%")
    print(f"   • criticality_breakdown: counted from selected_items array")
    
    if all_accurate:
        print(f"\n🎉 SUCCESS: All submission statistics are ACCURATE!")
        print(f"   ✅ Response statistics match expected calculations")
        print(f"   ✅ No discrepancies detected")
        print(f"   ✅ Users see correct statistics after submission")
        return True
    else:
        print(f"\n❌ ACCURACY ISSUES DETECTED!")
        print(f"   Some response statistics don't match expected values")
        return False

if __name__ == "__main__":
    success = test_submission_statistics_accuracy()
    if success:
        print("\n🎊 Submission response statistics are accurate and reliable!")
    else:
        print("\n⚠️  Submission response statistics have accuracy issues!")
    exit(0 if success else 1)

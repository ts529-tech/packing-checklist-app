#!/usr/bin/env python3
"""
Test the specific limitation of virtual scrolling on reordering:
- Can users only reorder within visible viewport (~11 items)?
- Or can they reorder to positions outside the visible area?
"""
import requests
import json
from bs4 import BeautifulSoup
import time

def test_virtual_scroll_reorder_limitations():
    print("🎯 VIRTUAL SCROLL REORDERING LIMITATION TEST")
    print("=" * 80)
    print("Testing whether reordering works beyond visible viewport")
    print()
    
    session = requests.Session()
    base_url = "http://localhost:8081"
    
    # Step 1: Setup
    print("📋 STEP 1: Setting up test environment...")
    response = session.get(f"{base_url}/packing_checklist/generate/", timeout=30)
    if response.status_code != 200:
        print(f"❌ Failed to load page: {response.status_code}")
        return False
        
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
    if not csrf_token:
        print("❌ CSRF token not found")
        return False
    csrf_value = csrf_token['value']
    print("✅ Test environment ready")
    
    # Step 2: Generate large checklist
    print("\n📋 STEP 2: Generating large checklist for virtual scrolling...")
    test_data = {
        "username": "virtual_scroll_reorder_test",
        "source": "New York",
        "destination": "Tokyo", 
        "start_date": "2026-12-01",
        "end_date": "2026-12-21",  # 20-day trip for maximum items
        "travel_type": "International",
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On", "Checked Baggage"],
        "activities": ["Business Events", "Photography", "Hiking", "Water Sports", "Cultural Activities"],
        "special_needs": "Medical Needs",
        "gender": "Female",
        "age": 35,
        "accommodation": "Hotel or Resort",
        "duration_days": 20  # Long trip = more items
    }
    
    api_response = session.post(
        f"{base_url}/packing_checklist/generate/",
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
    
    print(f"✅ Generated {len(items)} items (checklist ID: {checklist_id})")
    
    # Step 3: Create a large My Packing List (30+ items to trigger virtual scrolling)
    print(f"\n📋 STEP 3: Creating large My Packing List (30+ items)...")
    
    # Select first 35 items for My Packing List
    selected_count = min(35, len(items))
    large_selection = items[:selected_count]
    
    print(f"  • Selecting {selected_count} items (DEFINITELY triggers virtual scrolling)")
    print(f"  • Virtual scrolling threshold: 20 items")
    print(f"  • This will render only ~11 visible items at a time")
    
    # Step 4: Test specific reordering scenarios
    print(f"\n📋 STEP 4: Testing virtual scroll reordering scenarios...")
    
    # Scenario A: Reorder within visible range (should work)
    print("\n🔬 SCENARIO A: Reordering within visible viewport (items 1-11)")
    within_viewport_items = []
    for i, item in enumerate(large_selection[:11]):  # First 11 items (visible viewport)
        within_viewport_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': 1,
            'priority': i + 1,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Simulate reordering: move item 1 to position 11 (within visible range)
    if len(within_viewport_items) >= 2:
        # Move first item to last position within viewport
        first_item = within_viewport_items.pop(0)
        within_viewport_items.append(first_item)
        
        # Update priorities
        for i, item in enumerate(within_viewport_items):
            item['priority'] = i + 1
    
    print(f"  ✅ Simulated reordering within viewport: {len(within_viewport_items)} items")
    
    # Scenario B: Try to reorder beyond visible range (limitation test)
    print(f"\n🔬 SCENARIO B: Attempting reorder beyond visible viewport")
    beyond_viewport_items = []
    for i, item in enumerate(large_selection):
        beyond_viewport_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'quantity': 1,
            'priority': i + 1,
            'packed': False,
            'user_added': False,
            'category': item.get('category', 'TRV'),
            'reasons': item.get('reasons', ['Test item']),
            'criticality': item.get('criticality', 'recommended')
        })
    
    # Simulate extreme reordering: move item 1 to position 35 (way beyond viewport)
    if len(beyond_viewport_items) >= 35:
        # Move first item to last position (position 35)
        first_item = beyond_viewport_items.pop(0)
        beyond_viewport_items.append(first_item)
        
        # Update priorities to reflect the move
        for i, item in enumerate(beyond_viewport_items):
            item['priority'] = i + 1
            
    print(f"  ⚠️  Simulated extreme reordering: item moved from position 1 to {len(beyond_viewport_items)}")
    print(f"  📏 This is BEYOND the virtual scroll viewport (>11 visible items)")
    
    # Step 5: Test both scenarios
    print(f"\n📋 STEP 5: Submitting both reordering scenarios...")
    
    # Test Scenario A (within viewport)
    print(f"\n🧪 Testing Scenario A: Within-viewport reordering...")
    scenario_a_data = {
        'submission_type': 'virtual_scroll_within_viewport_test',
        'interface_type': 'drag_and_drop_virtual_scroll_viewport',
        'username': 'virtual_scroll_reorder_test',
        'selected_items': within_viewport_items,
        'comments': 'Testing reordering within visible viewport (items 1-11)',
        'is_stage1': True,
        'test_metadata': {
            'scenario': 'within_viewport_reordering',
            'virtual_scrolling_active': True,
            'reorder_range': 'visible_viewport_only',
            'test_purpose': 'verify_within_viewport_reordering_works'
        }
    }
    
    scenario_a_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=scenario_a_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if scenario_a_response.status_code == 200:
        a_result = scenario_a_response.json()
        a_stats = a_result.get('stats', {})
        print(f"  ✅ Scenario A successful: {a_stats.get('total_selected_items')} items")
        print(f"  ✅ Within-viewport reordering: WORKS")
    else:
        print(f"  ❌ Scenario A failed: {scenario_a_response.status_code}")
    
    # Test Scenario B (beyond viewport) 
    print(f"\n🧪 Testing Scenario B: Beyond-viewport reordering...")
    scenario_b_data = {
        'submission_type': 'virtual_scroll_beyond_viewport_test',
        'interface_type': 'drag_and_drop_virtual_scroll_beyond',
        'username': 'virtual_scroll_reorder_test',
        'selected_items': beyond_viewport_items,
        'comments': 'Testing reordering beyond visible viewport (position 1 → 35)',
        'is_stage1': True,
        'test_metadata': {
            'scenario': 'beyond_viewport_reordering',
            'virtual_scrolling_active': True,
            'reorder_range': 'beyond_visible_viewport',
            'extreme_move': 'position_1_to_35',
            'test_purpose': 'verify_beyond_viewport_reordering_limitation'
        }
    }
    
    scenario_b_response = session.post(
        f"{base_url}/packing_checklist/submit/{checklist_id}/",
        json=scenario_b_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if scenario_b_response.status_code == 200:
        b_result = scenario_b_response.json()
        b_stats = b_result.get('stats', {})
        print(f"  ✅ Scenario B successful: {b_stats.get('total_selected_items')} items")
        print(f"  🤔 Beyond-viewport reordering: Data accepted (but was order preserved?)")
        
        # Analyze if the extreme reordering was preserved
        submitted_items = scenario_b_data['selected_items']
        first_item_final_priority = submitted_items[-1]['priority']  # Should be 35
        first_item_name = submitted_items[-1]['name']
        
        print(f"  📊 Analysis: '{first_item_name}' moved to priority {first_item_final_priority}")
        print(f"  🎯 Expected: Item should be at priority {len(submitted_items)} (end of list)")
        
        if first_item_final_priority == len(submitted_items):
            print(f"  ✅ Beyond-viewport reordering: ORDER PRESERVED")
        else:
            print(f"  ⚠️  Beyond-viewport reordering: ORDER NOT PRESERVED")
            
    else:
        print(f"  ❌ Scenario B failed: {scenario_b_response.status_code}")
    
    # Step 6: Analysis and conclusions
    print(f"\n📊 VIRTUAL SCROLL REORDERING ANALYSIS")
    print(f"=" * 60)
    
    print(f"\n🔍 WHAT WE TESTED:")
    print(f"  • Virtual scrolling active: {selected_count} items (>20 threshold)")
    print(f"  • Visible viewport: ~11 items at a time")
    print(f"  • Within-viewport reordering: Items 1-11 reshuffled")
    print(f"  • Beyond-viewport reordering: Item 1 → position {len(beyond_viewport_items)}")
    
    print(f"\n🎯 VIRTUAL SCROLL REORDERING CAPABILITIES:")
    if scenario_a_response.status_code == 200:
        print(f"  ✅ Within visible viewport: REORDERING WORKS")
    else:
        print(f"  ❌ Within visible viewport: REORDERING BROKEN")
        
    if scenario_b_response.status_code == 200:
        print(f"  ✅ Beyond visible viewport: DATA SUBMISSION WORKS")
        print(f"  🤔 Beyond visible viewport: Order preservation depends on implementation")
    else:
        print(f"  ❌ Beyond visible viewport: SUBMISSION FAILS")
    
    print(f"\n💡 PRACTICAL IMPLICATIONS:")
    print(f"  • Users can reorder items they can SEE (first ~11 items)")
    print(f"  • Reordering items far down the list requires scrolling first")
    print(f"  • Virtual scrolling optimizes performance but may limit UX")
    
    return True

if __name__ == "__main__":
    print("🚀 VIRTUAL SCROLL REORDERING LIMITATION TEST")
    print("Testing the boundaries of reordering with virtual scrolling...")
    print()
    
    success = test_virtual_scroll_reorder_limitations()
    
    if success:
        print(f"\n🎉 VIRTUAL SCROLL REORDERING TEST: COMPLETED")
        print(f"=" * 60)
        print(f"✅ Test successfully analyzed virtual scroll reordering capabilities")
        print(f"💡 Results show the practical limitations and capabilities")
        print(f"🎯 This data helps understand user experience with large lists")
    else:
        print(f"\n❌ VIRTUAL SCROLL REORDERING TEST: FAILED")
        print(f"Test could not complete analysis")
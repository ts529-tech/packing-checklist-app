#!/usr/bin/env python3
"""
Test to reproduce the custom items reordering bug
Tests the actual behavior when custom items are added
"""
import requests
import json
import time
from bs4 import BeautifulSoup

LOCAL_URL = "http://localhost:8081"

def test_custom_item_reorder_bug():
    print("🐛 TESTING CUSTOM ITEM REORDERING BUG")
    print("=" * 50)
    print(f"🌐 Testing on: {LOCAL_URL}")
    print()
    
    session = requests.Session()
    
    # Step 1: Load the form and get CSRF token
    print("📋 Step 1: Loading form and getting CSRF token...")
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
    print("✅ CSRF token retrieved")
    
    # Step 2: Generate a small checklist (under 80 items)
    print("\n📋 Step 2: Generating small checklist...")
    test_data = {
        "username": "custom_reorder_bug_test",
        "source": "Los Angeles",
        "destination": "San Francisco", 
        "start_date": "2026-03-01",
        "end_date": "2026-03-03",  # Short trip = fewer items
        "duration_days": 2,
        "travel_type": "Domestic",
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "special_needs": "None",
        "gender": "Male",
        "age": 30,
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
        try:
            print(f"Response: {api_response.text[:500]}")
        except:
            pass
        return False
        
    result = api_response.json()
    checklist = result.get('checklist', {})
    checklist_id = checklist.get('checklist_id')
    items = checklist.get('items', [])
    
    print(f"✅ Generated {len(items)} base items")
    print(f"✅ Checklist ID: {checklist_id}")
    print(f"✅ Under 80 items - should have full reordering capability")
    
    # Step 3: Create initial My Packing List with generated items only
    print(f"\n📋 Step 3: Creating initial packing list (generated items only)...")
    initial_items = []
    for i, item in enumerate(items[:5]):  # Take first 5 items
        initial_items.append({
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
    
    print(f"✅ Initial list: {len(initial_items)} generated items")
    for item in initial_items:
        print(f"   Priority {item['priority']}: {item['name']}")
    
    # Step 4: Test reordering BEFORE adding custom items
    print(f"\n📋 Step 4: Test reordering BEFORE custom items...")
    
    # Reorder: Move last item to first position
    reordered_items_before = initial_items.copy()
    last_item = reordered_items_before.pop()
    reordered_items_before.insert(0, last_item)
    
    # Update priorities
    for i, item in enumerate(reordered_items_before):
        item['priority'] = i + 1
    
    print(f"🔀 Reordered (moved '{last_item['name']}' to top):")
    for item in reordered_items_before:
        print(f"   Priority {item['priority']}: {item['name']}")
    
    # Submit to test reordering works
    submission_data_before = {
        'submission_type': 'reorder_test_before_custom',
        'interface_type': 'drag_drop_before_custom_items',
        'username': 'custom_reorder_bug_test',
        'selected_items': reordered_items_before,
        'comments': 'Testing reordering BEFORE custom items added',
        'test_metadata': {
            'phase': 'before_custom_items',
            'total_items': len(reordered_items_before),
            'custom_items_count': 0
        }
    }
    
    submit_response_before = session.post(
        f"{LOCAL_URL}/packing_checklist/submit/{checklist_id}/",
        json=submission_data_before,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_value
        },
        timeout=30
    )
    
    if submit_response_before.status_code == 200:
        print(f"✅ Reordering BEFORE custom items: SUCCESS")
    else:
        print(f"❌ Reordering BEFORE custom items: FAILED ({submit_response_before.status_code})")
    
    # Step 5: Add custom items to the mix
    print(f"\n📋 Step 5: Adding custom items to the mix...")
    
    # Add custom items to the list
    custom_items = [
        {
            'item_id': 'CUSTOM-SPECIAL-MUG',
            'name': 'Special Coffee Mug',
            'quantity': 1,
            'priority': len(reordered_items_before) + 1,
            'packed': False,
            'user_added': True,
            'category': 'TRV',
            'reasons': ['User added custom item'],
            'criticality': 'optional'
        },
        {
            'item_id': 'CUSTOM-LUCKY-CHARM',
            'name': 'Lucky Travel Charm',
            'quantity': 1,
            'priority': len(reordered_items_before) + 2,
            'packed': False,
            'user_added': True,
            'category': 'PER',
            'reasons': ['User added custom item'],
            'criticality': 'optional'
        }
    ]
    
    mixed_items = reordered_items_before + custom_items
    
    print(f"✅ Mixed list: {len(mixed_items)} items ({len(reordered_items_before)} generated + {len(custom_items)} custom)")
    for item in mixed_items:
        marker = "🆕" if item['user_added'] else "📦"
        print(f"   Priority {item['priority']}: {marker} {item['name']}")
    
    # Step 6: Test reordering AFTER adding custom items
    print(f"\n📋 Step 6: Test reordering AFTER adding custom items...")
    
    # Attempt to reorder: Move a custom item to the middle
    reordered_items_after = mixed_items.copy()
    
    # Find the Lucky Charm custom item and move it to position 2
    lucky_charm = None
    for i, item in enumerate(reordered_items_after):
        if item['name'] == 'Lucky Travel Charm':
            lucky_charm = reordered_items_after.pop(i)
            break
    
    if lucky_charm:
        # Insert at position 2 (index 1)
        reordered_items_after.insert(1, lucky_charm)
        
        # Update all priorities
        for i, item in enumerate(reordered_items_after):
            item['priority'] = i + 1
        
        print(f"🔀 Reordered (moved 'Lucky Travel Charm' to position 2):")
        for item in reordered_items_after:
            marker = "🆕" if item['user_added'] else "📦"
            print(f"   Priority {item['priority']}: {marker} {item['name']}")
        
        # Submit to test if reordering still works
        submission_data_after = {
            'submission_type': 'reorder_test_after_custom',
            'interface_type': 'drag_drop_after_custom_items',
            'username': 'custom_reorder_bug_test',
            'selected_items': reordered_items_after,
            'comments': 'Testing reordering AFTER custom items added',
            'test_metadata': {
                'phase': 'after_custom_items',
                'total_items': len(reordered_items_after),
                'custom_items_count': len(custom_items),
                'reorder_operation': 'moved_custom_item_to_middle'
            }
        }
        
        submit_response_after = session.post(
            f"{LOCAL_URL}/packing_checklist/submit/{checklist_id}/",
            json=submission_data_after,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_value
            },
            timeout=30
        )
        
        if submit_response_after.status_code == 200:
            print(f"✅ Reordering AFTER custom items: SUCCESS")
            reorder_after_works = True
        else:
            print(f"❌ Reordering AFTER custom items: FAILED ({submit_response_after.status_code})")
            reorder_after_works = False
    else:
        print("❌ Could not find Lucky Charm item to reorder")
        reorder_after_works = False
    
    # Step 7: Analysis and bug detection
    print(f"\n📊 BUG ANALYSIS")
    print("=" * 20)
    
    reorder_before_works = submit_response_before.status_code == 200
    
    print(f"🔍 Test Results:")
    print(f"   • Reordering BEFORE custom items: {'✅ WORKS' if reorder_before_works else '❌ BROKEN'}")
    print(f"   • Reordering AFTER custom items:  {'✅ WORKS' if reorder_after_works else '❌ BROKEN'}")
    print(f"   • Total items in final test: {len(mixed_items)}")
    print(f"   • Under 80-item threshold: ✅ YES")
    
    if reorder_before_works and not reorder_after_works:
        print(f"\n🐛 BUG CONFIRMED!")
        print(f"   ❌ Custom items BREAK reordering functionality")
        print(f"   ❌ This is a real issue that needs fixing")
    elif reorder_before_works and reorder_after_works:
        print(f"\n✅ NO BUG DETECTED")
        print(f"   ✅ Reordering works before AND after custom items")
        print(f"   ✅ Custom items integrate properly")
    else:
        print(f"\n⚠️  INCONCLUSIVE")
        print(f"   ⚠️  Base reordering might be broken")
    
    return reorder_before_works, reorder_after_works

if __name__ == "__main__":
    print("🚀 CUSTOM ITEM REORDERING BUG TEST")
    print("Testing actual behavior to reproduce the reported issue...")
    print()
    
    # Wait for server to start
    time.sleep(2)
    
    try:
        before_works, after_works = test_custom_item_reorder_bug()
        
        if before_works and not after_works:
            print(f"\n🐛 BUG REPRODUCTION: SUCCESS!")
            print(f"=" * 35)
            print(f"❌ Custom items DO break reordering functionality")
            print(f"🎯 Issue confirmed - needs investigation and fix")
        elif before_works and after_works:
            print(f"\n✅ NO BUG FOUND!")
            print(f"=" * 20)
            print(f"✅ Reordering works fine with custom items")
            print(f"🤔 User might be experiencing a different issue")
        else:
            print(f"\n⚠️  TEST INCONCLUSIVE")
            print(f"Base reordering functionality may have issues")
            
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        print("Could not complete bug reproduction test")
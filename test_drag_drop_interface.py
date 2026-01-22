#!/usr/bin/env python3
"""
Test script for the new drag-and-drop packing interface
"""

import requests
import json
import time
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8081"
PACKING_URL = f"{BASE_URL}/packing_checklist/generate/"

def test_drag_drop_interface():
    """Test the drag-and-drop packing interface"""
    print("🧪 Testing Drag-and-Drop Packing Interface")
    print("=" * 50)
    
    # Test data for packing checklist generation
    test_data = {
        "travel_type": "International",
        "source": "New York, USA",
        "destination": "Tokyo, Japan", 
        "duration_days": 7,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On", "Checked Baggage"],
        "activities": ["Photography", "Sightseeing", "Business Events"],
        "special_needs": "None",
        "accommodation": "Hotel or Resort",
        "gender": "Female",
        "age": 28,
        "user_id": None
    }
    
    print(f"📊 Test scenario:")
    print(f"   Travel: {test_data['source']} → {test_data['destination']}")
    print(f"   Duration: {test_data['duration_days']} days")
    print(f"   Purpose: {test_data['purpose']}")
    print(f"   Activities: {', '.join(test_data['activities'])}")
    print()
    
    # Step 1: Generate packing checklist
    print("🔄 Step 1: Generating packing checklist...")
    try:
        response = requests.post(
            PACKING_URL,
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        
        if not result.get('success'):
            print(f"❌ Generation failed: {result.get('message')}")
            return False
            
        checklist = result.get('checklist', {})
        items = checklist.get('items', [])
        checklist_id = checklist.get('checklist_id')
        
        print(f"✅ Generated checklist ID: {checklist_id}")
        print(f"📦 Total items generated: {len(items)}")
        
        # Group items by criticality for analysis
        criticality_groups = {'mandatory': [], 'important': [], 'recommended': [], 'optional': []}
        for item in items:
            criticality = item.get('criticality', 'recommended')
            if criticality in criticality_groups:
                criticality_groups[criticality].append(item)
        
        print(f"   🔴 Mandatory: {len(criticality_groups['mandatory'])}")
        print(f"   🟡 Important: {len(criticality_groups['important'])}")  
        print(f"   🔵 Recommended: {len(criticality_groups['recommended'])}")
        print(f"   ⚪ Optional: {len(criticality_groups['optional'])}")
        print()
        
        # Step 2: Simulate user drag-and-drop selections
        print("🖱️  Step 2: Simulating drag-and-drop selections...")
        
        # Select all mandatory and important items, plus some recommended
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
            
        # Add first 10 recommended items
        for item in criticality_groups['recommended'][:10]:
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
        
        # Mark some items as packed
        for i in range(min(5, len(selected_items))):
            selected_items[i]['packed'] = True
            
        print(f"✅ Selected {len(selected_items)} items for packing list")
        print(f"📝 Marked {sum(1 for item in selected_items if item['packed'])} items as packed")
        print()
        
        # Step 3: Submit the selections
        print("💾 Step 3: Submitting drag-and-drop selections...")
        
        submission_data = {
            'user_id': 'test_user_drag_drop',
            'comments': 'Test submission via drag-and-drop interface',
            'selected_items': selected_items,
            'total_selected_items': len(selected_items),
            'items_packed': sum(1 for item in selected_items if item['packed'])
        }
        
        submit_url = f"{BASE_URL}/packing_checklist/submit/{checklist_id}/"
        submit_response = requests.post(
            submit_url,
            json=submission_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        submit_response.raise_for_status()
        submit_result = submit_response.json()
        
        if submit_result.get('success'):
            stats = submit_result.get('stats', {})
            print("✅ Submission successful!")
            print(f"📊 Submission statistics:")
            print(f"   • Generated items: {stats.get('total_generated_items', 0)}")
            print(f"   • Selected items: {stats.get('total_selected_items', 0)}")
            print(f"   • Selection rate: {stats.get('selection_rate', 0)}%")
            print(f"   • Items packed: {stats.get('items_packed', 0)}")
            print(f"   • Interface: {stats.get('interface_used', 'unknown')}")
            print()
            
            # Show criticality breakdown
            criticality_breakdown = stats.get('criticality_breakdown', {})
            if criticality_breakdown:
                print("📈 Selection by criticality:")
                for criticality, count in criticality_breakdown.items():
                    print(f"   • {criticality.title()}: {count}")
                print()
                
            return True
        else:
            print(f"❌ Submission failed: {submit_result.get('message')}")
            return False
            
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_ui_functionality():
    """Test that the UI is accessible"""
    print("🌐 Testing UI accessibility...")
    
    try:
        response = requests.get(f"{BASE_URL}/packing_checklist/generate/", timeout=10)
        response.raise_for_status()
        
        html_content = response.text
        
        # Check for key drag-and-drop UI elements
        checks = [
            ('My Packing List container', 'my-packing-list-card' in html_content),
            ('Drag handle icons', 'fa-grip-vertical' in html_content),
            ('Selected items container', 'selectedItemsList' in html_content),
            ('Drag and drop JavaScript', 'initializeDragAndDrop' in html_content),
            ('Submit button', 'Submit My Packing List' in html_content),
            ('Auto-select function', 'selectAllRecommended' in html_content)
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

if __name__ == "__main__":
    print("🎯 Drag-and-Drop Packing Interface Test Suite")
    print("=" * 60)
    print()
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(3)
    
    # Test UI accessibility
    ui_test_passed = test_ui_functionality()
    print()
    
    # Test full functionality
    if ui_test_passed:
        api_test_passed = test_drag_drop_interface()
        
        print("🎉 Test Summary:")
        print(f"   UI Components: {'✅ PASS' if ui_test_passed else '❌ FAIL'}")
        print(f"   API Functionality: {'✅ PASS' if api_test_passed else '❌ FAIL'}")
        print()
        
        if ui_test_passed and api_test_passed:
            print("🎊 All tests passed! The drag-and-drop interface is working correctly.")
            print()
            print("🚀 How to use the interface:")
            print("   1. Generate a packing checklist using the form")
            print("   2. Drag items from 'Generated Items' to 'My Packing List'")
            print("   3. Reorder items in your packing list by dragging them up/down")
            print("   4. Use quantity controls and checkboxes as needed")
            print("   5. Click 'Submit My Packing List' to save your selections")
        else:
            print("❌ Some tests failed. Please check the implementation.")
    else:
        print("❌ UI test failed - skipping API test")
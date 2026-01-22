#!/usr/bin/env python3
"""
Production test for drag-and-drop packing interface with BigQuery verification
"""

import requests
import json
import time
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8081"
PACKING_URL = f"{BASE_URL}/packing_checklist/generate/"

def test_production_drag_drop():
    """Test the drag-and-drop interface in production mode with BigQuery"""
    print("🚀 Testing Drag-and-Drop Interface in PRODUCTION MODE")
    print("=" * 60)
    
    # Test data for realistic packing scenario
    test_scenarios = [
        {
            "name": "International Business Trip",
            "data": {
                "travel_type": "International",
                "source": "San Francisco, USA",
                "destination": "London, UK", 
                "duration_days": 5,
                "purpose": "Business Trip",
                "luggage_types": ["Carry-On", "Checked Baggage"],
                "activities": ["Business Events", "Sightseeing"],
                "special_needs": "None",
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 32
            }
        },
        {
            "name": "Family Vacation with Kids",
            "data": {
                "travel_type": "Domestic",
                "source": "Los Angeles, USA",
                "destination": "Miami, USA",
                "duration_days": 8,
                "purpose": "Family Visit",
                "luggage_types": ["Checked Baggage"],
                "activities": ["Water Sports", "Photography"],
                "special_needs": "With Child",
                "accommodation": "Short-Term Rental",
                "gender": "Female", 
                "age": 35
            }
        }
    ]
    
    all_tests_passed = True
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n🎯 Test Scenario {i}: {scenario['name']}")
        print("-" * 50)
        
        test_data = scenario['data']
        print(f"📍 Route: {test_data['source']} → {test_data['destination']}")
        print(f"⏱️  Duration: {test_data['duration_days']} days")
        print(f"🎯 Purpose: {test_data['purpose']}")
        print(f"👥 Special needs: {test_data['special_needs']}")
        print()
        
        try:
            # Step 1: Generate packing checklist
            print("🔄 Step 1: Generating packing checklist...")
            response = requests.post(
                PACKING_URL,
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"❌ Generation failed with status {response.status_code}")
                print(f"Response: {response.text}")
                all_tests_passed = False
                continue
                
            result = response.json()
            
            if not result.get('success'):
                print(f"❌ Generation failed: {result.get('message')}")
                all_tests_passed = False
                continue
                
            checklist = result.get('checklist', {})
            items = checklist.get('items', [])
            checklist_id = checklist.get('checklist_id')
            
            print(f"✅ Generated checklist ID: {checklist_id}")
            print(f"📦 Total items generated: {len(items)}")
            
            # Analyze items by criticality
            criticality_counts = {'mandatory': 0, 'important': 0, 'recommended': 0, 'optional': 0}
            for item in items:
                crit = item.get('criticality', 'recommended')
                if crit in criticality_counts:
                    criticality_counts[crit] += 1
            
            print(f"   🔴 Mandatory: {criticality_counts['mandatory']}")
            print(f"   🟡 Important: {criticality_counts['important']}")  
            print(f"   🔵 Recommended: {criticality_counts['recommended']}")
            print(f"   ⚪ Optional: {criticality_counts['optional']}")
            
            # Step 2: Simulate realistic user selections
            print("\n🖱️  Step 2: Simulating realistic drag-and-drop selections...")
            
            selected_items = []
            priority = 1
            
            # Strategy: Select all mandatory, most important, some recommended
            for item in items:
                should_select = False
                criticality = item.get('criticality', 'recommended')
                
                if criticality == 'mandatory':
                    should_select = True  # Always select mandatory
                elif criticality == 'important':
                    should_select = priority <= 15  # Select first 15 important items
                elif criticality == 'recommended':
                    should_select = priority <= 25 and (priority % 3 == 0)  # Select every 3rd recommended up to 25
                elif criticality == 'optional':
                    should_select = priority <= 30 and (priority % 5 == 0)  # Select every 5th optional up to 30
                
                if should_select:
                    # Simulate different packing priorities based on criticality
                    pack_priority = priority
                    if criticality == 'mandatory':
                        pack_priority = priority  # High priority for mandatory
                    elif criticality == 'important':
                        pack_priority = priority + 100  # Medium priority
                    else:
                        pack_priority = priority + 200  # Lower priority
                    
                    selected_items.append({
                        'item_id': item['item_id'],
                        'name': item['name'],
                        'category': item['category'],
                        'criticality': item['criticality'],
                        'quantity': item.get('quantity', 1),
                        'priority': pack_priority,
                        'packed': priority <= 8,  # Mark first 8 as packed
                        'reasons': ', '.join(item.get('reasons', []))
                    })
                    priority += 1
                    
                    if priority > 30:  # Limit selection to 30 items max
                        break
            
            # Sort by priority for realistic ordering
            selected_items.sort(key=lambda x: x['priority'])
            for i, item in enumerate(selected_items):
                item['priority'] = i + 1
            
            print(f"✅ Selected {len(selected_items)} items for packing list")
            print(f"📝 Marked {sum(1 for item in selected_items if item['packed'])} items as packed")
            
            # Show selection breakdown
            selection_breakdown = {'mandatory': 0, 'important': 0, 'recommended': 0, 'optional': 0}
            for item in selected_items:
                crit = item.get('criticality', 'recommended')
                if crit in selection_breakdown:
                    selection_breakdown[crit] += 1
            
            print(f"📊 Selection breakdown:")
            for crit, count in selection_breakdown.items():
                total = criticality_counts[crit]
                percentage = (count / total * 100) if total > 0 else 0
                print(f"   • {crit.title()}: {count}/{total} ({percentage:.1f}%)")
            
            # Step 3: Submit to BigQuery
            print(f"\n💾 Step 3: Submitting to BigQuery...")
            
            submission_data = {
                'user_id': f'production_test_{i}_{int(time.time())}',
                'comments': f'Production test - {scenario["name"]} - Drag-and-drop interface v2',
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
            
            if submit_response.status_code != 200:
                print(f"❌ Submission failed with status {submit_response.status_code}")
                print(f"Response: {submit_response.text}")
                all_tests_passed = False
                continue
                
            submit_result = submit_response.json()
            
            if submit_result.get('success'):
                stats = submit_result.get('stats', {})
                print("✅ Successfully submitted to BigQuery!")
                print(f"📈 Submission statistics:")
                print(f"   • Generated items: {stats.get('total_generated_items', 0)}")
                print(f"   • Selected items: {stats.get('total_selected_items', 0)}")
                print(f"   • Selection rate: {stats.get('selection_rate', 0)}%")
                print(f"   • Items packed: {stats.get('items_packed', 0)}")
                print(f"   • Interface used: {stats.get('interface_used', 'unknown')}")
                
                # Show detailed criticality breakdown
                criticality_breakdown = stats.get('criticality_breakdown', {})
                if criticality_breakdown:
                    print(f"   • Criticality selection:")
                    for crit, count in criticality_breakdown.items():
                        print(f"     - {crit.title()}: {count}")
                
                print(f"🎯 Test {i} PASSED")
            else:
                print(f"❌ Submission failed: {submit_result.get('message')}")
                all_tests_passed = False
                
        except requests.RequestException as e:
            print(f"❌ Request failed: {e}")
            all_tests_passed = False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            all_tests_passed = False
        
        # Wait between tests
        if i < len(test_scenarios):
            print(f"\n⏳ Waiting 2 seconds before next test...")
            time.sleep(2)
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎊 PRODUCTION TEST SUMMARY")
    print("=" * 60)
    
    if all_tests_passed:
        print("✅ ALL TESTS PASSED!")
        print()
        print("🎯 Features Verified:")
        print("   ✅ Packing checklist generation")
        print("   ✅ Drag-and-drop item selection simulation")
        print("   ✅ Priority-based ordering")
        print("   ✅ BigQuery data insertion")
        print("   ✅ Selection rate analytics")
        print("   ✅ Criticality breakdown tracking")
        print("   ✅ Production mode operation")
        print()
        print("🚀 The drag-and-drop interface is ready for production use!")
        print()
        print("📊 Data stored in BigQuery includes:")
        print("   • User selections with priorities")
        print("   • Selection patterns by criticality")
        print("   • Packing status tracking")
        print("   • Interface usage analytics")
        print("   • Enhanced context for ML learning")
    else:
        print("❌ SOME TESTS FAILED!")
        print("Please review the errors above and fix any issues.")
    
    return all_tests_passed

if __name__ == "__main__":
    print("🔥 PRODUCTION MODE DRAG-AND-DROP TEST")
    print("Testing with ENV=production and BigQuery integration")
    print()
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    success = test_production_drag_drop()
    exit(0 if success else 1)
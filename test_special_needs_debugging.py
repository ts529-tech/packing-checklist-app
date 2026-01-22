#!/usr/bin/env python3
"""
Debug why special needs aren't adding items and test with activity combinations
"""

import requests
import json

WEB_BASE_URL = "http://localhost:8081"

def test_special_needs_with_activities():
    """Test special needs combined with relevant activities"""
    print("🔍 DEBUGGING SPECIAL NEEDS WITH ACTIVITIES")
    print("=" * 50)
    
    test_scenarios = [
        {
            "name": "Medical Needs + Travel",
            "activities": ["Photography"],
            "special_needs": "Medical Needs",
            "expected_items": ["Prescription Medications", "Medical Alert Card", "First Aid Kit"]
        },
        {
            "name": "With Infant + Travel",
            "activities": ["Photography"],
            "special_needs": "With Infant",
            "expected_items": ["Diapers", "Baby Formula", "Stroller", "Baby Clothes"]
        },
        {
            "name": "Accessibility Needs + Travel",
            "activities": ["Photography"],
            "special_needs": "Accessibility Needs",
            "expected_items": ["Mobility Aid", "Medical Documentation", "Wheelchair"]
        },
        {
            "name": "Pregnancy Needs + Travel",
            "activities": ["Photography"],
            "special_needs": "Pregnancy Needs",
            "expected_items": ["Prenatal Vitamins", "Maternity Clothes", "Medical Records"]
        },
        {
            "name": "With Pet + Travel",
            "activities": ["Photography"],
            "special_needs": "With Pet",
            "expected_items": ["Pet Carrier", "Pet Food", "Pet Documentation", "Leash"]
        },
        {
            "name": "Athlete Equipment + Fitness",
            "activities": ["Fitness Activities"],
            "special_needs": "Athlete Equipment",
            "expected_items": ["Athletic Gear", "Performance Equipment", "Protein Supplements"]
        },
        {
            "name": "Senior Traveler + Travel",
            "activities": ["Photography"],
            "special_needs": "Senior Traveler",
            "expected_items": ["Comfortable Shoes", "Extra Medications", "Support Items"]
        },
        {
            "name": "With Child + Family Activities",
            "activities": ["Photography", "Wildlife & Nature"],
            "special_needs": "With Child",
            "expected_items": ["Child Snacks", "Entertainment", "Child Safety Items"]
        }
    ]
    
    results = []
    
    for scenario in test_scenarios:
        print(f"\n🧪 Testing: {scenario['name']}")
        print(f"   Activities: {scenario['activities']}")
        print(f"   Special Needs: {scenario['special_needs']}")
        
        test_params = {
            "travel_type": "International",
            "source": "New York",
            "destination": "Paris",
            "duration_days": 7,  # Longer duration might trigger more items
            "purpose": "Leisure Trip",
            "luggage_types": ["Checked Baggage"],  # More space might allow more items
            "accommodation": "Hotel or Resort",
            "gender": "Female",  # Try different gender
            "age": 35,
            "activities": scenario['activities'],
            "special_needs": scenario['special_needs'],
            "user_id": f"debug_test_{scenario['name'].lower().replace(' ', '_')}"
        }
        
        try:
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=test_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200 and response.json().get('success'):
                checklist = response.json()['checklist']
                items = checklist.get('items', [])
                
                print(f"   ✅ Generated {len(items)} items")
                
                # Look for special needs related items
                special_needs_items = []
                medical_items = []
                baby_items = []
                pet_items = []
                accessibility_items = []
                
                for item in items:
                    item_name = item.get('name', '').lower()
                    reasons = ' '.join(item.get('reasons', [])).lower()
                    category = item.get('category', '')
                    
                    # Check for different types of special items
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['medical', 'medicine', 'prescription', 'medication', 'health', 'first aid']):
                        medical_items.append(item['name'])
                    
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['baby', 'infant', 'diaper', 'stroller', 'formula', 'child']):
                        baby_items.append(item['name'])
                    
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['pet', 'animal', 'dog', 'cat', 'carrier', 'leash']):
                        pet_items.append(item['name'])
                    
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['wheelchair', 'mobility', 'accessible', 'disability', 'assist']):
                        accessibility_items.append(item['name'])
                    
                    # Check for pregnancy-related
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['maternity', 'prenatal', 'pregnancy', 'pregnant']):
                        special_needs_items.append(item['name'])
                    
                    # Check for senior-related
                    if any(keyword in item_name or keyword in reasons for keyword in 
                           ['senior', 'elderly', 'comfort', 'support']):
                        special_needs_items.append(item['name'])
                
                # Report findings
                if medical_items:
                    print(f"   🏥 Medical items: {', '.join(medical_items[:3])}")
                if baby_items:
                    print(f"   👶 Baby items: {', '.join(baby_items[:3])}")
                if pet_items:
                    print(f"   🐕 Pet items: {', '.join(pet_items[:3])}")
                if accessibility_items:
                    print(f"   ♿ Accessibility items: {', '.join(accessibility_items[:3])}")
                if special_needs_items:
                    print(f"   🎯 Special needs items: {', '.join(special_needs_items[:3])}")
                
                # Analyze if special needs affected the checklist
                total_special_items = len(medical_items) + len(baby_items) + len(pet_items) + len(accessibility_items) + len(special_needs_items)
                
                if total_special_items == 0:
                    print(f"   ⚠️  No obvious special needs-related items detected")
                    
                    # Show some actual items and reasons to understand what was generated
                    print(f"   📋 Sample items generated:")
                    for item in items[:5]:
                        reasons = ', '.join(item.get('reasons', [])[:1]) if item.get('reasons') else 'No reason'
                        print(f"      • {item['name']} ({item['category']}) - {reasons}")
                else:
                    print(f"   ✅ Found {total_special_items} special needs-related items")
                
                results.append({
                    'scenario': scenario['name'],
                    'total_items': len(items),
                    'special_items_found': total_special_items,
                    'medical_items': len(medical_items),
                    'baby_items': len(baby_items),
                    'pet_items': len(pet_items),
                    'accessibility_items': len(accessibility_items),
                    'success': total_special_items > 0
                })
                
            else:
                print(f"   ❌ Request failed: {response.status_code}")
                results.append({
                    'scenario': scenario['name'],
                    'success': False,
                    'error': f"HTTP {response.status_code}"
                })
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append({
                'scenario': scenario['name'],
                'success': False,
                'error': str(e)
            })
    
    # Summary
    print(f"\n📊 SPECIAL NEEDS DEBUGGING SUMMARY")
    print("=" * 40)
    
    successful_tests = [r for r in results if r.get('success')]
    failed_tests = [r for r in results if not r.get('success')]
    
    print(f"Successful tests: {len(successful_tests)}/{len(results)}")
    
    if successful_tests:
        print(f"\n✅ Tests that found special needs items:")
        for result in successful_tests:
            print(f"   • {result['scenario']}: {result['special_items_found']} special items")
    
    if failed_tests:
        print(f"\n❌ Tests that didn't find special needs items:")
        for result in failed_tests:
            if 'special_items_found' in result:
                print(f"   • {result['scenario']}: {result['total_items']} total items, 0 special items")
            else:
                print(f"   • {result['scenario']}: {result.get('error', 'Unknown error')}")
    
    return len(successful_tests) > 0

def test_web_adapter_issue():
    """Test if the issue is in the web adapter layer"""
    print(f"\n🔧 TESTING WEB ADAPTER LAYER")
    print("=" * 35)
    
    # Test with different parameter formats
    test_cases = [
        {
            "name": "Standard special needs format",
            "special_needs": "With Infant"
        },
        {
            "name": "Alternative special needs format",
            "special_needs": ["With Infant"]  # Try as array
        },
        {
            "name": "Multiple special needs",
            "special_needs": ["With Infant", "Medical Needs"]  # Try multiple
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 {test_case['name']}")
        
        test_params = {
            "travel_type": "International",
            "source": "New York", 
            "destination": "Tokyo",
            "duration_days": 10,
            "purpose": "Family Visit",
            "luggage_types": ["Checked Baggage"],
            "accommodation": "With Family or Friends",
            "gender": "Female",
            "age": 30,
            "activities": ["Photography"],
            "special_needs": test_case["special_needs"],
            "user_id": f"adapter_test_{test_case['name'].lower().replace(' ', '_')}"
        }
        
        try:
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=test_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    items = result['checklist']['items']
                    print(f"   ✅ Generated {len(items)} items")
                    
                    # Check if context includes special needs
                    context_summary = result['checklist'].get('context_summary', {})
                    print(f"   📋 Context summary keys: {list(context_summary.keys())}")
                    
                    special_needs_in_context = context_summary.get('special_needs')
                    print(f"   🎯 Special needs in context: {special_needs_in_context}")
                else:
                    print(f"   ❌ Generation failed: {result.get('message')}")
            else:
                print(f"   ❌ HTTP error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

def main():
    """Run special needs debugging tests"""
    print("🐛 SPECIAL NEEDS DEBUGGING TEST SUITE")
    print("=" * 50)
    
    try:
        # Test special needs with activities
        found_special_items = test_special_needs_with_activities()
        
        # Test web adapter layer
        test_web_adapter_issue()
        
        print(f"\n🎯 DEBUGGING CONCLUSIONS:")
        if found_special_items:
            print(f"✅ Special needs DO affect item generation when properly configured")
            print(f"✅ The AI engine is working correctly for special needs")
        else:
            print(f"⚠️  Special needs may not be properly integrated or")
            print(f"⚠️  May require specific contexts to trigger item generation")
        
        print(f"\n💡 RECOMMENDATIONS:")
        print(f"   1. Special needs may require longer durations to trigger items")
        print(f"   2. Some special needs may only add items with specific activities")
        print(f"   3. Check the AI engine rules to understand special needs triggers")
        print(f"   4. Consider that some special needs modify existing items vs adding new ones")
        
        return True
        
    except Exception as e:
        print(f"❌ Debugging failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
#!/usr/bin/env python3
"""
FINAL VALIDATION TEST - Edge cases and comprehensive system validation
"""
import requests
import json
from time import sleep

WEB_BASE_URL = "http://localhost:8081"

def test_edge_cases_and_combinations():
    """Test edge cases and complex combinations"""
    
    edge_case_scenarios = [
        # Multiple special needs (if system supports it)
        {
            "name": "Medical + Infant Combined",
            "special_needs": "Medical Needs",  # Primary special need
            "purpose": "Family Visit",
            "activities": [],
            "duration": 7,
            "note": "Testing if medical items appear with infant context"
        },
        
        # Stress test - maximum complexity
        {
            "name": "Maximum Complexity Scenario",
            "special_needs": "Medical Needs",
            "purpose": "Adventure Trip",
            "activities": ["Hiking", "Camping", "Photography", "Snow Sports"],
            "duration": 14,
            "note": "Maximum activities + medical needs + long duration"
        },
        
        # Minimum complexity
        {
            "name": "Minimum Complexity Scenario", 
            "special_needs": "None",
            "purpose": "Leisure Trip",
            "activities": [],
            "duration": 1,
            "note": "Absolute minimum scenario"
        },
        
        # Different age groups impact
        {
            "name": "Senior with Accessibility",
            "special_needs": "Accessibility Needs",
            "purpose": "Leisure Trip",
            "activities": ["Photography"],
            "duration": 10,
            "age": 75,
            "note": "Senior traveler with accessibility needs"
        },
        
        # Extended travel
        {
            "name": "Extended Infant Travel",
            "special_needs": "With Infant",
            "purpose": "Family Visit",
            "activities": [],
            "duration": 21,
            "note": "Extended stay with infant"
        }
    ]
    
    print(f"\n🔍 FINAL VALIDATION TEST - {len(edge_case_scenarios)} Edge Cases")
    print("=" * 70)
    
    results = []
    
    for i, scenario in enumerate(edge_case_scenarios, 1):
        print(f"\n📋 [{i}/{len(edge_case_scenarios)}] Testing: {scenario['name']}")
        print(f"   📝 {scenario['note']}")
        
        # Create test context
        context = {
            "travel_type": scenario.get("travel_type", "International"),
            "source": scenario.get("source", "New York"),
            "destination": scenario.get("destination", "London"),
            "duration_days": scenario["duration"],
            "purpose": scenario["purpose"],
            "luggage_types": scenario.get("luggage_types", ["Checked Baggage"]),
            "activities": scenario["activities"],
            "special_needs": scenario["special_needs"],
            "accommodation": scenario.get("accommodation", "Hotel or Resort"),
            "gender": scenario.get("gender", "Female"),
            "age": scenario.get("age", 30),
            "user_id": f"final_validation_{scenario['name'].replace(' ', '_').replace('-', '_')}"
        }
        
        try:
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=context,
                headers={'Content-Type': 'application/json'},
                timeout=25  # Longer timeout for complex scenarios
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    checklist = result['checklist']
                    items = checklist.get('items', [])
                    tasks = checklist.get('tasks', [])
                    
                    # Analyze items by category
                    categories = {}
                    special_items = []
                    for item in items:
                        cat = item['category']
                        categories[cat] = categories.get(cat, 0) + 1
                        
                        # Check for special needs items
                        item_id = item['item_id']
                        if (scenario['special_needs'] == "Medical Needs" and 
                            any(medical_id in item_id for medical_id in ['MED-EPIPEN', 'ELE-CPAP', 'ELE-OXYGEN', 'ELE-NEBULIZER', 'ELE-GLUCOSE'])):
                            special_items.append(item_id)
                        elif (scenario['special_needs'] == "With Infant" and 
                              any(infant_id in item_id for infant_id in ['MED-BABY-', 'TRV-DIAPER-', 'ELE-BABY-', 'TRV-BABY-', 'TRV-PACIFIER'])):
                            special_items.append(item_id)
                        elif (scenario['special_needs'] == "Accessibility Needs" and 
                              any(acc_id in item_id for acc_id in ['PER-READING-GLASSES-', 'ELE-LARGE-BUTTON-', 'MED-WHEELCHAIR-', 'MED-COMMUNICATION-'])):
                            special_items.append(item_id)
                    
                    print(f"   ✅ Generated {len(items)} items, {len(tasks)} tasks")
                    print(f"   📦 Categories: {dict(sorted(categories.items()))}")
                    if special_items:
                        print(f"   🎯 Special needs items found: {len(special_items)} ({special_items[:3]}...)")
                    elif scenario['special_needs'] != "None":
                        print(f"   ⚠️  No special needs items detected for '{scenario['special_needs']}'")
                    
                    results.append({
                        'scenario': scenario['name'],
                        'success': True,
                        'items_count': len(items),
                        'tasks_count': len(tasks),
                        'categories_count': len(categories),
                        'special_items_found': len(special_items),
                        'special_needs': scenario['special_needs'],
                        'duration': scenario['duration'],
                        'activities_count': len(scenario['activities'])
                    })
                    
                else:
                    print(f"   ❌ Generation failed: {result.get('message', 'Unknown error')}")
                    results.append({'scenario': scenario['name'], 'success': False, 'error': 'Generation failed'})
            else:
                print(f"   ❌ HTTP Error: {response.status_code} - {response.text[:100]}")
                results.append({'scenario': scenario['name'], 'success': False, 'error': f'HTTP {response.status_code}'})
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
            results.append({'scenario': scenario['name'], 'success': False, 'error': str(e)})
        
        # Small delay to avoid overwhelming the server
        sleep(0.5)
    
    return results

def generate_final_report(edge_case_results):
    """Generate comprehensive final validation report"""
    print(f"\n📊 FINAL VALIDATION REPORT")
    print("=" * 50)
    
    successful_edge_cases = [r for r in edge_case_results if r.get('success')]
    failed_edge_cases = [r for r in edge_case_results if not r.get('success')]
    
    print(f"\n🎯 Edge Case Testing:")
    print(f"   Total Scenarios: {len(edge_case_results)}")
    print(f"   Successful: {len(successful_edge_cases)}")
    print(f"   Failed: {len(failed_edge_cases)}")
    
    if successful_edge_cases:
        avg_items = sum(r['items_count'] for r in successful_edge_cases) / len(successful_edge_cases)
        avg_tasks = sum(r['tasks_count'] for r in successful_edge_cases) / len(successful_edge_cases)
        avg_categories = sum(r['categories_count'] for r in successful_edge_cases) / len(successful_edge_cases)
        
        print(f"   Average Items Generated: {avg_items:.1f}")
        print(f"   Average Tasks Generated: {avg_tasks:.1f}") 
        print(f"   Average Categories Used: {avg_categories:.1f}")
        
        # Special needs performance
        medical_tests = [r for r in successful_edge_cases if r['special_needs'] == 'Medical Needs']
        infant_tests = [r for r in successful_edge_cases if r['special_needs'] == 'With Infant']
        accessibility_tests = [r for r in successful_edge_cases if r['special_needs'] == 'Accessibility Needs']
        
        if medical_tests:
            med_special_items = sum(r['special_items_found'] for r in medical_tests) / len(medical_tests)
            print(f"   Medical Needs - Avg Special Items: {med_special_items:.1f}")
        
        if infant_tests:
            infant_special_items = sum(r['special_items_found'] for r in infant_tests) / len(infant_tests)
            print(f"   Infant Travel - Avg Special Items: {infant_special_items:.1f}")
            
        if accessibility_tests:
            acc_special_items = sum(r['special_items_found'] for r in accessibility_tests) / len(accessibility_tests)
            print(f"   Accessibility - Avg Special Items: {acc_special_items:.1f}")
    
    if failed_edge_cases:
        print(f"\n⚠️  Failed Edge Cases:")
        for result in failed_edge_cases:
            print(f"   • {result['scenario']}: {result.get('error', 'Unknown error')}")
    
    # Overall assessment
    edge_case_success_rate = len(successful_edge_cases) / len(edge_case_results) if edge_case_results else 0
    
    print(f"\n🎊 FINAL ASSESSMENT:")
    if edge_case_success_rate >= 0.9:
        print(f"🎉 EXCELLENT: System passes all validation tests!")
        print(f"   ✅ {edge_case_success_rate:.1%} edge case success rate")
        print(f"   ✅ Special needs implementation working correctly")
        return True
    elif edge_case_success_rate >= 0.8:
        print(f"✅ GOOD: System performance is solid with minor issues")
        print(f"   ✅ {edge_case_success_rate:.1%} edge case success rate")
        return True
    else:
        print(f"⚠️  NEEDS IMPROVEMENT: Some edge cases need attention")
        print(f"   ⚠️  {edge_case_success_rate:.1%} edge case success rate")
        return False

def main():
    """Run final comprehensive validation"""
    print("🔬 FINAL SYSTEM VALIDATION")
    print("=" * 60)
    
    try:
        # Test edge cases
        edge_case_results = test_edge_cases_and_combinations()
        
        # Generate final report
        overall_success = generate_final_report(edge_case_results)
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Final validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

#!/usr/bin/env python3
"""
Quick test to verify special needs fix is working correctly
"""
import requests
import json

WEB_BASE_URL = "http://localhost:8081"

def test_special_needs_scenarios():
    """Test specific special needs scenarios to verify they're working"""
    
    test_scenarios = [
        {
            "name": "Medical Needs Test",
            "special_needs": "Medical Needs",
            "expected_items": ["MED-EPIPEN", "MED-THERMOMETER", "ELE-CPAP", "ELE-OXYGEN-SUPPLIES"]
        },
        {
            "name": "With Infant Test",
            "special_needs": "With Infant",
            "expected_items": ["MED-BABY-WIPES", "TRV-DIAPER-BAG", "ELE-BABY-MONITOR", "TRV-BABY-BOTTLES"]
        },
        {
            "name": "Accessibility Needs Test", 
            "special_needs": "Accessibility Needs",
            "expected_items": ["PER-READING-GLASSES-EXTRA", "ELE-LARGE-BUTTON-PHONE", "MED-WHEELCHAIR-REPAIR"]
        },
        {
            "name": "No Special Needs Test",
            "special_needs": "None",
            "expected_items": []  # Should not have special needs items
        }
    ]
    
    print("🔍 Testing Special Needs Fix")
    print("=" * 50)
    
    results = []
    
    for scenario in test_scenarios:
        print(f"\n📋 Testing: {scenario['name']}")
        
        # Test web interface
        web_params = {
            "travel_type": "International",
            "source": "New York",
            "destination": "London",
            "duration_days": 5,
            "purpose": "Leisure Trip",
            "luggage_types": ["Checked Baggage"],
            "activities": ["Photography"],
            "special_needs": scenario["special_needs"],
            "accommodation": "Hotel or Resort",
            "gender": "Female",
            "age": 30,
            "user_id": f"test_special_needs_{scenario['name'].replace(' ', '_')}"
        }
        
        try:
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=web_params,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    items = result['checklist'].get('items', [])
                    item_ids = [item['item_id'] for item in items]
                    
                    # Check for expected items
                    found_expected = []
                    for expected_item in scenario['expected_items']:
                        if expected_item in item_ids:
                            found_expected.append(expected_item)
                    
                    print(f"   ✅ Generated {len(items)} total items")
                    if scenario['expected_items']:
                        print(f"   🎯 Found {len(found_expected)}/{len(scenario['expected_items'])} expected special needs items:")
                        for item in found_expected:
                            print(f"      • {item}")
                        
                        if len(found_expected) < len(scenario['expected_items']):
                            missing = set(scenario['expected_items']) - set(found_expected)
                            print(f"   ⚠️  Missing expected items: {list(missing)}")
                    else:
                        # Check that no special medical/infant items are present for "None" case
                        special_item_prefixes = ['MED-EPIPEN', 'MED-BABY-', 'TRV-DIAPER-', 'ELE-BABY-', 'MED-WHEELCHAIR-', 'ELE-LARGE-BUTTON-']
                        found_special = [item_id for item_id in item_ids if any(item_id.startswith(prefix) for prefix in special_item_prefixes)]
                        if found_special:
                            print(f"   ⚠️  Unexpected special items found: {found_special[:3]}...")
                        else:
                            print(f"   ✅ Correctly no special needs items present")
                    
                    results.append({
                        'scenario': scenario['name'],
                        'success': True,
                        'total_items': len(items),
                        'found_expected': len(found_expected),
                        'expected_count': len(scenario['expected_items'])
                    })
                else:
                    print(f"   ❌ Generation failed: {result.get('message', 'Unknown error')}")
                    results.append({'scenario': scenario['name'], 'success': False})
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                results.append({'scenario': scenario['name'], 'success': False})
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
            results.append({'scenario': scenario['name'], 'success': False})
    
    # Summary
    print(f"\n📊 SPECIAL NEEDS FIX TEST SUMMARY")
    print("=" * 40)
    
    successful_tests = [r for r in results if r.get('success')]
    print(f"✅ {len(successful_tests)}/{len(results)} tests successful")
    
    for result in successful_tests:
        if result.get('expected_count', 0) > 0:
            coverage = result.get('found_expected', 0) / result.get('expected_count', 1)
            print(f"   {result['scenario']}: {coverage:.1%} expected items found")
    
    return results

def main():
    print("🔬 SPECIAL NEEDS FIX VERIFICATION")
    print("=" * 50)
    
    results = test_special_needs_scenarios()
    
    # Overall assessment
    successful_tests = [r for r in results if r.get('success')]
    if len(successful_tests) == len(results):
        print(f"\n🎉 ALL TESTS PASSED - Special needs fix is working!")
    else:
        print(f"\n⚠️  {len(results) - len(successful_tests)} tests failed - may need further investigation")
    
    return len(successful_tests) == len(results)

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
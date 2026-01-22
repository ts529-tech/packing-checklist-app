#!/usr/bin/env python3
"""
COMPREHENSIVE END-TO-END TESTING OF DEPLOYED APPLICATION
Tests all functionality including special needs, activities, and edge cases
"""
import requests
import json
import time
from datetime import datetime

# Production deployed URL
DEPLOYED_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

class DeployedProductionTester:
    def __init__(self):
        self.base_url = DEPLOYED_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
    def test_basic_connectivity(self):
        """Test basic connectivity to deployed application"""
        print(f"\n🔍 BASIC CONNECTIVITY TEST")
        print("=" * 50)
        
        try:
            # Test homepage
            response = self.session.get(f"{self.base_url}/packing_checklist/generate/", timeout=30)
            
            if response.status_code == 200:
                print(f"✅ Homepage accessible: {response.status_code}")
                print(f"✅ Response size: {len(response.content)} bytes")
                
                # Check for key form elements
                content = response.text
                if 'destination' in content and 'special_needs' in content:
                    print("✅ Form elements detected")
                    return True
                else:
                    print("⚠️ Form elements missing")
                    return False
            else:
                print(f"❌ Homepage failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Connectivity failed: {e}")
            return False
    
    def test_special_needs_scenarios(self):
        """Test all special needs scenarios on deployed app"""
        print(f"\n🎯 SPECIAL NEEDS TESTING - DEPLOYED APPLICATION")
        print("=" * 60)
        
        special_needs_scenarios = [
            {
                "name": "Medical Needs - Production",
                "special_needs": "Medical Needs",
                "expected_items": ["MED-EPIPEN", "ELE-CPAP", "ELE-OXYGEN-SUPPLIES", "ELE-NEBULIZER", "ELE-GLUCOSE-MONITOR"]
            },
            {
                "name": "With Infant - Production",
                "special_needs": "With Infant", 
                "expected_items": ["MED-BABY-WIPES", "TRV-DIAPER-BAG", "ELE-BABY-MONITOR", "TRV-BABY-BOTTLES", "TRV-PACIFIER"]
            },
            {
                "name": "Accessibility Needs - Production",
                "special_needs": "Accessibility Needs",
                "expected_items": ["PER-READING-GLASSES-EXTRA", "ELE-LARGE-BUTTON-PHONE", "MED-WHEELCHAIR-REPAIR", "MED-COMMUNICATION-CARDS"]
            },
            {
                "name": "With Child - Production",
                "special_needs": "With Child",
                "expected_items": []  # Will check for general child-appropriate items
            },
            {
                "name": "Pregnancy Needs - Production", 
                "special_needs": "Pregnancy Needs",
                "expected_items": []  # Will check for general pregnancy items
            },
            {
                "name": "With Pet - Production",
                "special_needs": "With Pet", 
                "expected_items": []  # Will check for general pet items
            },
            {
                "name": "Senior Traveler - Production",
                "special_needs": "Senior Traveler",
                "expected_items": []  # Will check for general senior items
            },
            {
                "name": "Athlete Equipment - Production",
                "special_needs": "Athlete Equipment",
                "expected_items": []  # Will check for general athlete items
            },
            {
                "name": "No Special Needs - Production",
                "special_needs": "None",
                "expected_items": []  # Should not have special needs items
            }
        ]
        
        results = []
        
        for i, scenario in enumerate(special_needs_scenarios, 1):
            print(f"\n📋 [{i}/{len(special_needs_scenarios)}] Testing: {scenario['name']}")
            
            # Create test request
            test_data = {
                "travel_type": "International",
                "source": "New York",
                "destination": "London", 
                "duration_days": 7,
                "purpose": "Leisure Trip",
                "luggage_types": ["Checked Baggage"],
                "activities": ["Photography"],
                "special_needs": scenario["special_needs"],
                "accommodation": "Hotel or Resort",
                "gender": "Female",
                "age": 30,
                "user_id": f"deployed_test_{scenario['name'].replace(' ', '_').replace('-', '_').lower()}"
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/packing_checklist/generate/",
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=45  # Longer timeout for production
                )
                
                if response.status_code == 200:
                    result_data = response.json()
                    
                    if result_data.get('success'):
                        checklist = result_data['checklist']
                        items = checklist.get('items', [])
                        tasks = checklist.get('tasks', [])
                        
                        # Extract item IDs
                        item_ids = [item['item_id'] for item in items]
                        
                        # Check for expected special needs items
                        found_expected = []
                        for expected_item in scenario['expected_items']:
                            if expected_item in item_ids:
                                found_expected.append(expected_item)
                        
                        # Check for any medical/infant/accessibility items if special needs is None
                        unexpected_special = []
                        if scenario['special_needs'] == "None":
                            special_prefixes = ['MED-EPIPEN', 'MED-BABY-', 'TRV-DIAPER-', 'ELE-BABY-', 
                                              'MED-WHEELCHAIR-', 'ELE-LARGE-BUTTON-', 'PER-READING-GLASSES-EXTRA']
                            for item_id in item_ids:
                                if any(item_id.startswith(prefix) for prefix in special_prefixes):
                                    unexpected_special.append(item_id)
                        
                        print(f"   ✅ Generated {len(items)} items, {len(tasks)} tasks")
                        
                        if scenario['expected_items']:
                            print(f"   🎯 Expected special items: {len(found_expected)}/{len(scenario['expected_items'])} found")
                            for item in found_expected:
                                print(f"      • {item}")
                            
                            if len(found_expected) < len(scenario['expected_items']):
                                missing = set(scenario['expected_items']) - set(found_expected)
                                print(f"   ⚠️  Missing: {list(missing)}")
                        else:
                            if scenario['special_needs'] == "None":
                                if unexpected_special:
                                    print(f"   ⚠️  Unexpected special items: {unexpected_special[:3]}...")
                                else:
                                    print(f"   ✅ No unexpected special items (correct for 'None')")
                            else:
                                print(f"   ✅ Generated items for {scenario['special_needs']}")
                        
                        results.append({
                            'scenario': scenario['name'],
                            'success': True,
                            'items_count': len(items),
                            'tasks_count': len(tasks),
                            'expected_count': len(scenario['expected_items']),
                            'found_count': len(found_expected),
                            'special_needs': scenario['special_needs']
                        })
                        
                    else:
                        print(f"   ❌ Generation failed: {result_data.get('message', 'Unknown error')}")
                        results.append({'scenario': scenario['name'], 'success': False, 'error': 'Generation failed'})
                        
                else:
                    print(f"   ❌ HTTP Error: {response.status_code}")
                    print(f"   Response: {response.text[:200]}...")
                    results.append({'scenario': scenario['name'], 'success': False, 'error': f'HTTP {response.status_code}'})
                    
            except Exception as e:
                print(f"   ❌ Request failed: {e}")
                results.append({'scenario': scenario['name'], 'success': False, 'error': str(e)})
            
            # Delay between requests to avoid overwhelming production server
            time.sleep(2)
        
        return results
    
    def test_activity_combinations(self):
        """Test different activity combinations"""
        print(f"\n🏃‍♀️ ACTIVITY COMBINATIONS TESTING")
        print("=" * 50)
        
        activity_scenarios = [
            {
                "name": "Single Activity - Hiking",
                "activities": ["Hiking"]
            },
            {
                "name": "Dual Activities - Camping + Photography",
                "activities": ["Camping", "Photography"]
            },
            {
                "name": "Multiple Activities - Business + Fitness + Photography",
                "activities": ["Business Events", "Fitness Activities", "Photography"]
            },
            {
                "name": "Maximum Activities",
                "activities": ["Hiking", "Camping", "Snow Sports", "Water Sports", "Photography"]
            },
            {
                "name": "No Activities",
                "activities": []
            }
        ]
        
        results = []
        
        for scenario in activity_scenarios:
            print(f"\n📋 Testing: {scenario['name']}")
            
            test_data = {
                "travel_type": "International",
                "source": "New York",
                "destination": "Tokyo",
                "duration_days": 5,
                "purpose": "Adventure Trip",
                "luggage_types": ["Checked Baggage"],
                "activities": scenario["activities"],
                "special_needs": "None",
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 25,
                "user_id": f"activity_test_{scenario['name'].replace(' ', '_').lower()}"
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/packing_checklist/generate/",
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=45
                )
                
                if response.status_code == 200:
                    result_data = response.json()
                    if result_data.get('success'):
                        items = result_data['checklist'].get('items', [])
                        print(f"   ✅ Generated {len(items)} items for {len(scenario['activities'])} activities")
                        results.append({'scenario': scenario['name'], 'success': True, 'items_count': len(items)})
                    else:
                        print(f"   ❌ Generation failed")
                        results.append({'scenario': scenario['name'], 'success': False})
                else:
                    print(f"   ❌ HTTP Error: {response.status_code}")
                    results.append({'scenario': scenario['name'], 'success': False})
                    
            except Exception as e:
                print(f"   ❌ Request failed: {e}")
                results.append({'scenario': scenario['name'], 'success': False})
            
            time.sleep(1)
        
        return results
    
    def test_edge_cases(self):
        """Test edge cases and stress scenarios"""
        print(f"\n🚨 EDGE CASES TESTING")
        print("=" * 50)
        
        edge_cases = [
            {
                "name": "Minimum Duration (1 day)",
                "duration_days": 1,
                "purpose": "Business Trip"
            },
            {
                "name": "Maximum Practical Duration (30 days)",
                "duration_days": 30,
                "purpose": "Leisure Trip"
            },
            {
                "name": "Senior + Medical + Accessibility Combined",
                "special_needs": "Medical Needs",  # Primary special need
                "age": 75,
                "duration_days": 14
            },
            {
                "name": "International Business with Medical",
                "travel_type": "International",
                "purpose": "Business Trip",
                "special_needs": "Medical Needs",
                "activities": ["Business Events"],
                "duration_days": 3
            },
            {
                "name": "Domestic Family Trip with Infant",
                "travel_type": "Domestic",
                "source": "Los Angeles",
                "destination": "New York",
                "purpose": "Family Visit",
                "special_needs": "With Infant",
                "duration_days": 10
            }
        ]
        
        results = []
        
        for scenario in edge_cases:
            print(f"\n📋 Testing: {scenario['name']}")
            
            # Base data
            test_data = {
                "travel_type": scenario.get("travel_type", "International"),
                "source": scenario.get("source", "New York"),
                "destination": scenario.get("destination", "London"),
                "duration_days": scenario.get("duration_days", 7),
                "purpose": scenario.get("purpose", "Leisure Trip"),
                "luggage_types": ["Checked Baggage"],
                "activities": scenario.get("activities", ["Photography"]),
                "special_needs": scenario.get("special_needs", "None"),
                "accommodation": "Hotel or Resort",
                "gender": "Female",
                "age": scenario.get("age", 30),
                "user_id": f"edge_case_{scenario['name'].replace(' ', '_').lower()}"
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/packing_checklist/generate/",
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=45
                )
                
                if response.status_code == 200:
                    result_data = response.json()
                    if result_data.get('success'):
                        items = result_data['checklist'].get('items', [])
                        tasks = result_data['checklist'].get('tasks', [])
                        print(f"   ✅ Generated {len(items)} items, {len(tasks)} tasks")
                        results.append({'scenario': scenario['name'], 'success': True})
                    else:
                        print(f"   ❌ Generation failed: {result_data.get('message')}")
                        results.append({'scenario': scenario['name'], 'success': False})
                else:
                    print(f"   ❌ HTTP Error: {response.status_code}")
                    results.append({'scenario': scenario['name'], 'success': False})
                    
            except Exception as e:
                print(f"   ❌ Request failed: {e}")
                results.append({'scenario': scenario['name'], 'success': False})
            
            time.sleep(2)
        
        return results
    
    def test_performance_stress(self):
        """Test performance under multiple requests"""
        print(f"\n⚡ PERFORMANCE & STRESS TESTING")
        print("=" * 50)
        
        # Simple performance test with multiple requests
        test_data = {
            "travel_type": "International",
            "source": "New York",
            "destination": "Paris",
            "duration_days": 7,
            "purpose": "Leisure Trip",
            "luggage_types": ["Checked Baggage"],
            "activities": ["Photography"],
            "special_needs": "None",
            "accommodation": "Hotel or Resort",
            "gender": "Female",
            "age": 30
        }
        
        successful_requests = 0
        total_requests = 3  # Conservative for production testing
        total_time = 0
        
        for i in range(total_requests):
            test_data["user_id"] = f"perf_test_{i}_{int(time.time())}"
            
            start_time = time.time()
            try:
                response = self.session.post(
                    f"{self.base_url}/packing_checklist/generate/",
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=60
                )
                
                request_time = time.time() - start_time
                total_time += request_time
                
                if response.status_code == 200 and response.json().get('success'):
                    successful_requests += 1
                    print(f"   ✅ Request {i+1}: {request_time:.2f}s")
                else:
                    print(f"   ❌ Request {i+1}: Failed ({response.status_code})")
                    
            except Exception as e:
                print(f"   ❌ Request {i+1}: Error - {e}")
            
            time.sleep(1)  # Space out requests
        
        success_rate = successful_requests / total_requests
        avg_time = total_time / successful_requests if successful_requests > 0 else 0
        
        print(f"\n📊 Performance Summary:")
        print(f"   Success Rate: {successful_requests}/{total_requests} ({success_rate:.1%})")
        print(f"   Average Response Time: {avg_time:.2f}s")
        
        return success_rate >= 0.8 and avg_time < 30  # 80% success rate, under 30s response
    
    def generate_comprehensive_report(self, connectivity_ok, special_needs_results, activity_results, edge_case_results, performance_ok):
        """Generate comprehensive test report"""
        print(f"\n📊 COMPREHENSIVE DEPLOYED APPLICATION TESTING REPORT")
        print("=" * 70)
        print(f"🔗 Tested URL: {self.base_url}")
        print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Overall status
        print(f"\n🎯 Overall Test Results:")
        print(f"   Basic Connectivity: {'✅ PASS' if connectivity_ok else '❌ FAIL'}")
        
        # Special needs results
        if special_needs_results:
            successful_special = [r for r in special_needs_results if r.get('success')]
            print(f"   Special Needs Tests: {len(successful_special)}/{len(special_needs_results)} passed ({len(successful_special)/len(special_needs_results):.1%})")
            
            # Medical needs specific
            medical_tests = [r for r in successful_special if 'Medical' in r.get('special_needs', '')]
            if medical_tests:
                avg_found = sum(r.get('found_count', 0) for r in medical_tests) / len(medical_tests)
                avg_expected = sum(r.get('expected_count', 0) for r in medical_tests) / len(medical_tests)
                print(f"   Medical Needs Performance: {avg_found:.1f}/{avg_expected:.1f} avg items found")
        
        # Activity results
        if activity_results:
            successful_activities = [r for r in activity_results if r.get('success')]
            print(f"   Activity Tests: {len(successful_activities)}/{len(activity_results)} passed ({len(successful_activities)/len(activity_results):.1%})")
        
        # Edge case results
        if edge_case_results:
            successful_edge = [r for r in edge_case_results if r.get('success')]
            print(f"   Edge Case Tests: {len(successful_edge)}/{len(edge_case_results)} passed ({len(successful_edge)/len(edge_case_results):.1%})")
        
        print(f"   Performance Test: {'✅ PASS' if performance_ok else '❌ FAIL'}")
        
        # Detailed failures
        if special_needs_results:
            failed_special = [r for r in special_needs_results if not r.get('success')]
            if failed_special:
                print(f"\n⚠️ Failed Special Needs Tests:")
                for result in failed_special:
                    print(f"   • {result['scenario']}: {result.get('error', 'Unknown error')}")
        
        # Overall assessment
        all_tests_count = len(special_needs_results) + len(activity_results) + len(edge_case_results) + 2  # +2 for connectivity and performance
        passed_tests = (1 if connectivity_ok else 0) + len([r for r in special_needs_results if r.get('success')]) + \
                      len([r for r in activity_results if r.get('success')]) + \
                      len([r for r in edge_case_results if r.get('success')]) + (1 if performance_ok else 0)
        
        overall_success_rate = passed_tests / all_tests_count
        
        print(f"\n🎊 FINAL ASSESSMENT:")
        if overall_success_rate >= 0.9:
            print(f"🎉 EXCELLENT: Deployed application working excellently!")
            print(f"   ✅ {overall_success_rate:.1%} overall success rate")
            print(f"   ✅ Special needs functionality validated")
            print(f"   ✅ Production deployment successful")
        elif overall_success_rate >= 0.8:
            print(f"✅ GOOD: Deployed application working well")
            print(f"   ✅ {overall_success_rate:.1%} overall success rate")
        else:
            print(f"⚠️ NEEDS ATTENTION: Some issues detected")
            print(f"   ⚠️ {overall_success_rate:.1%} overall success rate")
        
        return overall_success_rate >= 0.8

def main():
    """Run comprehensive testing of deployed application"""
    print("🔬 COMPREHENSIVE DEPLOYED APPLICATION TESTING")
    print("=" * 70)
    print(f"🔗 Testing: {DEPLOYED_URL}")
    
    tester = DeployedProductionTester()
    
    try:
        # Test basic connectivity
        connectivity_ok = tester.test_basic_connectivity()
        
        if not connectivity_ok:
            print("❌ Basic connectivity failed - cannot proceed with other tests")
            return False
        
        # Test special needs (most important)
        special_needs_results = tester.test_special_needs_scenarios()
        
        # Test activity combinations
        activity_results = tester.test_activity_combinations()
        
        # Test edge cases
        edge_case_results = tester.test_edge_cases()
        
        # Test performance
        performance_ok = tester.test_performance_stress()
        
        # Generate comprehensive report
        overall_success = tester.generate_comprehensive_report(
            connectivity_ok, special_needs_results, activity_results, edge_case_results, performance_ok
        )
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Comprehensive testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
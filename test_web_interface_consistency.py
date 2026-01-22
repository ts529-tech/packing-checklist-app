#!/usr/bin/env python3
"""
Test web interface consistency by running identical inputs multiple times
and verifying the results are identical
"""

import requests
import json
import time

WEB_BASE_URL = "http://localhost:8081"

class WebInterfaceConsistencyTester:
    def __init__(self):
        self.test_results = []
    
    def test_consistency_multiple_runs(self):
        """Test that identical inputs produce identical outputs"""
        print(f"🔄 WEB INTERFACE CONSISTENCY TEST")
        print("=" * 50)
        
        test_scenarios = [
            {
                "name": "Basic International Trip",
                "params": {
                    "travel_type": "International",
                    "source": "New York",
                    "destination": "Paris",
                    "duration_days": 5,
                    "purpose": "Leisure Trip",
                    "luggage_types": ["Carry-On"],
                    "accommodation": "Hotel or Resort",
                    "gender": "Male",
                    "age": 30,
                    "activities": [],
                    "special_needs": "None"
                }
            },
            {
                "name": "Hiking Adventure",
                "params": {
                    "travel_type": "International",
                    "source": "San Francisco", 
                    "destination": "Tokyo",
                    "duration_days": 7,
                    "purpose": "Adventure Trip",
                    "luggage_types": ["Checked Baggage"],
                    "accommodation": "Short-Term Rental",
                    "gender": "Female",
                    "age": 28,
                    "activities": ["Hiking", "Photography"],
                    "special_needs": "None"
                }
            },
            {
                "name": "Business with Medical Needs",
                "params": {
                    "travel_type": "International",
                    "source": "Boston",
                    "destination": "London",
                    "duration_days": 4,
                    "purpose": "Business Trip",
                    "luggage_types": ["Carry-On"],
                    "accommodation": "Hotel or Resort",
                    "gender": "Male",
                    "age": 45,
                    "activities": ["Business Events"],
                    "special_needs": "Medical Needs"
                }
            },
            {
                "name": "Family with Water Sports",
                "params": {
                    "travel_type": "International",
                    "source": "Chicago",
                    "destination": "Sydney",
                    "duration_days": 10,
                    "purpose": "Family Visit",
                    "luggage_types": ["Checked Baggage"],
                    "accommodation": "With Family or Friends",
                    "gender": "Female",
                    "age": 35,
                    "activities": ["Water Sports", "Photography"],
                    "special_needs": "With Child"
                }
            }
        ]
        
        runs_per_scenario = 3  # Test each scenario 3 times
        
        for scenario in test_scenarios:
            print(f"\n📋 Testing Scenario: {scenario['name']}")
            print(f"   Running {runs_per_scenario} identical requests...")
            
            scenario_results = []
            
            for run in range(runs_per_scenario):
                result = self.make_web_request(scenario['params'], f"consistency_test_run_{run}")
                if result:
                    scenario_results.append(result)
                    print(f"   Run {run+1}: ✅ {len(result)} items")
                else:
                    print(f"   Run {run+1}: ❌ Failed")
            
            # Compare all runs for this scenario
            if len(scenario_results) >= 2:
                consistency_check = self.check_consistency_across_runs(scenario_results, scenario['name'])
                self.test_results.append(consistency_check)
                self.print_consistency_result(consistency_check)
            else:
                print(f"   ❌ Not enough successful runs to compare")
                self.test_results.append({
                    'scenario': scenario['name'],
                    'success': False,
                    'error': 'Insufficient successful runs'
                })
    
    def make_web_request(self, params, user_id_suffix):
        """Make a web request and return normalized item list"""
        try:
            web_params = {**params, "user_id": f"consistency_test_{user_id_suffix}_{int(time.time())}"}
            
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=web_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    checklist = result['checklist']
                    items = checklist.get('items', [])
                    
                    # Create normalized item dict for comparison
                    normalized_items = {}
                    for item in items:
                        normalized_items[item['item_id']] = {
                            'item_id': item['item_id'],
                            'name': item['name'],
                            'category': item['category'],
                            'criticality': item['criticality'],
                            'quantity': item['quantity'],
                            'confidence': item.get('confidence', 0.5),
                            'reasons': sorted(item.get('reasons', []))  # Sort reasons for comparison
                        }
                    
                    return normalized_items
                    
        except Exception as e:
            print(f"      Request error: {e}")
            
        return None
    
    def check_consistency_across_runs(self, runs, scenario_name):
        """Check if all runs produced identical results"""
        if len(runs) < 2:
            return {'scenario': scenario_name, 'success': False, 'error': 'Need at least 2 runs'}
        
        # Use first run as baseline
        baseline = runs[0]
        baseline_ids = set(baseline.keys())
        
        all_identical = True
        differences = []
        
        for run_idx in range(1, len(runs)):
            run_data = runs[run_idx]
            run_ids = set(run_data.keys())
            
            # Check if item sets are identical
            if baseline_ids != run_ids:
                all_identical = False
                missing_from_run = baseline_ids - run_ids
                extra_in_run = run_ids - baseline_ids
                differences.append({
                    'run': run_idx + 1,
                    'type': 'item_set_difference',
                    'missing_from_run': list(missing_from_run),
                    'extra_in_run': list(extra_in_run)
                })
                continue
            
            # Check if all common items are identical
            for item_id in baseline_ids:
                baseline_item = baseline[item_id]
                run_item = run_data[item_id]
                
                item_differences = []
                for field in ['name', 'category', 'criticality', 'quantity', 'confidence']:
                    if baseline_item[field] != run_item[field]:
                        item_differences.append(f"{field}: {baseline_item[field]} vs {run_item[field]}")
                
                # Check reasons (sorted lists)
                if baseline_item['reasons'] != run_item['reasons']:
                    item_differences.append(f"reasons: {baseline_item['reasons']} vs {run_item['reasons']}")
                
                if item_differences:
                    all_identical = False
                    differences.append({
                        'run': run_idx + 1,
                        'type': 'item_difference',
                        'item_id': item_id,
                        'item_name': run_item['name'],
                        'differences': item_differences
                    })
        
        return {
            'scenario': scenario_name,
            'success': all_identical,
            'runs_tested': len(runs),
            'total_items': len(baseline),
            'all_identical': all_identical,
            'differences': differences
        }
    
    def print_consistency_result(self, result):
        """Print consistency check result"""
        if result['all_identical']:
            print(f"   🎊 PERFECT CONSISTENCY! All {result['runs_tested']} runs identical ({result['total_items']} items)")
        else:
            print(f"   ⚠️  INCONSISTENCY DETECTED:")
            print(f"      Runs tested: {result['runs_tested']}")
            print(f"      Differences found: {len(result['differences'])}")
            
            # Show first few differences
            for diff in result['differences'][:3]:
                if diff['type'] == 'item_set_difference':
                    print(f"      Run {diff['run']}: Different item sets")
                    if diff['missing_from_run']:
                        print(f"         Missing: {diff['missing_from_run'][:3]}")
                    if diff['extra_in_run']:
                        print(f"         Extra: {diff['extra_in_run'][:3]}")
                elif diff['type'] == 'item_difference':
                    print(f"      Run {diff['run']}: {diff['item_name']} - {diff['differences'][0]}")
    
    def test_deterministic_behavior(self):
        """Test that the system behaves deterministically"""
        print(f"\n🎯 DETERMINISTIC BEHAVIOR TEST")
        print("=" * 40)
        
        # Test the same input with slight delays to check for any randomness
        test_params = {
            "travel_type": "International",
            "source": "New York",
            "destination": "Tokyo",
            "duration_days": 7,
            "purpose": "Leisure Trip",
            "luggage_types": ["Checked Baggage"],
            "accommodation": "Hotel or Resort",
            "gender": "Female",
            "age": 32,
            "activities": ["Hiking", "Snow Sports"],
            "special_needs": "None"
        }
        
        print(f"   Testing deterministic behavior with 5 requests...")
        
        results = []
        for i in range(5):
            result = self.make_web_request(test_params, f"deterministic_test_{i}")
            if result:
                results.append(result)
                print(f"   Request {i+1}: ✅ {len(result)} items")
            else:
                print(f"   Request {i+1}: ❌ Failed")
            
            # Small delay between requests
            time.sleep(0.1)
        
        if len(results) >= 2:
            # Check if all results are identical
            baseline = results[0]
            all_same = True
            
            for i in range(1, len(results)):
                if set(baseline.keys()) != set(results[i].keys()):
                    all_same = False
                    break
                    
                for item_id in baseline.keys():
                    if baseline[item_id] != results[i][item_id]:
                        all_same = False
                        break
                
                if not all_same:
                    break
            
            if all_same:
                print(f"   🎊 DETERMINISTIC: All {len(results)} requests produced identical results")
                return True
            else:
                print(f"   ⚠️  NON-DETERMINISTIC: Results varied between requests")
                return False
        else:
            print(f"   ❌ Insufficient successful requests for comparison")
            return False
    
    def generate_final_report(self):
        """Generate final consistency report"""
        print(f"\n📊 WEB INTERFACE CONSISTENCY FINAL REPORT")
        print("=" * 60)
        
        successful_tests = [t for t in self.test_results if t.get('success', False)]
        failed_tests = [t for t in self.test_results if not t.get('success', False)]
        
        total_tests = len(self.test_results)
        success_rate = (len(successful_tests) / total_tests * 100) if total_tests > 0 else 0
        
        print(f"🎯 Overall Results:")
        print(f"   Total Scenarios Tested: {total_tests}")
        print(f"   Consistent Scenarios: {len(successful_tests)}")
        print(f"   Inconsistent Scenarios: {len(failed_tests)}")
        print(f"   Consistency Rate: {success_rate:.1f}%")
        
        if len(successful_tests) == total_tests:
            print(f"\n🎊 PERFECT WEB INTERFACE CONSISTENCY!")
            print(f"✅ All scenarios produced identical results across multiple runs")
            print(f"✅ Web interface behavior is completely deterministic")
            print(f"✅ Same inputs always produce same outputs")
            
            # Show item counts for successful tests
            if successful_tests:
                print(f"\n📋 Item Generation Summary:")
                for test in successful_tests:
                    print(f"   • {test['scenario']}: {test['total_items']} items (tested {test['runs_tested']} times)")
            
        else:
            print(f"\n⚠️  CONSISTENCY ISSUES DETECTED")
            
            for test in failed_tests:
                print(f"\n❌ {test['scenario']}:")
                if 'differences' in test and test['differences']:
                    print(f"   Found {len(test['differences'])} differences")
                    for diff in test['differences'][:2]:
                        if diff['type'] == 'item_difference':
                            print(f"   • {diff['item_name']}: {diff['differences'][0]}")
                else:
                    print(f"   Error: {test.get('error', 'Unknown error')}")
        
        return len(successful_tests) == total_tests

def main():
    """Run web interface consistency tests"""
    print("🧪 WEB INTERFACE CONSISTENCY TEST SUITE")
    print("=" * 50)
    
    try:
        tester = WebInterfaceConsistencyTester()
        
        # Test consistency across multiple runs
        tester.test_consistency_multiple_runs()
        
        # Test deterministic behavior
        deterministic = tester.test_deterministic_behavior()
        
        # Generate final report
        consistent = tester.generate_final_report()
        
        overall_success = consistent and deterministic
        
        if overall_success:
            print(f"\n🎊 COMPLETE CONSISTENCY VERIFICATION SUCCESS!")
            print(f"✅ Web interface produces identical results for identical inputs")
            print(f"✅ System behavior is completely deterministic")
            print(f"✅ No randomness or variability detected")
        else:
            print(f"\n⚠️  Consistency verification revealed issues")
            print(f"Review the detailed analysis above")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Consistency test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
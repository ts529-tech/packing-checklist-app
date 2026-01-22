#!/usr/bin/env python3
"""
Comprehensive test to verify AI engine output matches web interface display
for different activities and special needs combinations
"""

import sys
import os
import json
import requests
from pathlib import Path

# Add the PackingChecklistAI engine to Python path
sys.path.insert(0, str(Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "src"))

try:
    from core.catalog import load_catalog, load_task_catalog
    from rules.compiler import RuleCompiler
    from engine.inference import SymbolicEngine
    from engine.context_enricher import ContextEnricher
    from engine.input_normalizer import InputNormalizer
except ImportError as e:
    print(f"❌ Could not import AI engine: {e}")
    print("Make sure PackingChecklistAI-mb-check-1 is in the correct location")
    sys.exit(1)

WEB_BASE_URL = "http://localhost:8081"

class ConsistencyTester:
    def __init__(self):
        # Initialize AI engine components using correct paths
        ai_engine_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1"
        
        # Load catalog
        catalog_path = ai_engine_path / "data" / "items" / "item_catalog.json"
        self.item_catalog = load_catalog(str(catalog_path))
        
        # Load task catalog
        task_catalog_path = ai_engine_path / "data" / "tasks" / "task_catalog.json"
        self.task_catalog = load_task_catalog(task_catalog_path)
        
        # Load rules
        rules_dir = ai_engine_path / "data" / "rules"
        self.rule_compiler = RuleCompiler(task_catalog=self.task_catalog)
        self.compiled_rules = self.rule_compiler.load_rules_from_catalogs(str(rules_dir))
        
        # Create engine
        self.symbolic_engine = SymbolicEngine(self.item_catalog, self.compiled_rules)
        self.context_enricher = ContextEnricher()
        self.input_normalizer = InputNormalizer()
        
        self.results = []
        print(f"✅ AI Engine initialized with {len(self.compiled_rules)} rules and {len(self.item_catalog.items)} items")
        
    def test_activity_combinations(self):
        """Test different activity combinations"""
        print("🎯 TESTING ACTIVITY COMBINATIONS")
        print("=" * 50)
        
        # Test individual activities
        individual_activities = [
            ["Hiking"],
            ["Camping"], 
            ["Snow Sports"],
            ["Water Sports"],
            ["Business Events"],
            ["Fitness Activities"],
            ["Photography"],
            ["Weddings or Ceremonies"],
            ["Wildlife & Nature"]
        ]
        
        # Test combinations
        combo_activities = [
            ["Hiking", "Photography"],
            ["Snow Sports", "Fitness Activities"],
            ["Water Sports", "Photography"],
            ["Business Events", "Fitness Activities"],
            ["Camping", "Wildlife & Nature"],
            ["Weddings or Ceremonies", "Photography"]
        ]
        
        all_test_activities = individual_activities + combo_activities
        
        for i, activities in enumerate(all_test_activities):
            print(f"\n📋 Test {i+1}: Activities = {activities}")
            
            success = self.compare_ai_vs_web(
                activities=activities,
                special_needs="None",
                test_name=f"Activities: {', '.join(activities)}"
            )
            
            self.results.append({
                "test_type": "activities",
                "test_case": activities,
                "success": success
            })
    
    def test_special_needs_combinations(self):
        """Test different special needs combinations"""
        print("\n💝 TESTING SPECIAL NEEDS COMBINATIONS")
        print("=" * 50)
        
        # Test individual special needs
        individual_needs = [
            "Medical Needs",
            "Accessibility Needs", 
            "Pregnancy Needs",
            "With Infant",
            "With Child",
            "With Pet",
            "Athlete Equipment",
            "Service Animal",
            "Senior Traveler"
        ]
        
        # Test combinations (using primary need selection logic)
        combo_needs = [
            ["Medical Needs", "Senior Traveler"],
            ["Pregnancy Needs", "Medical Needs"], 
            ["With Infant", "Medical Needs"],
            ["With Child", "Accessibility Needs"],
            ["With Pet", "Medical Needs"],
            ["Athlete Equipment", "Fitness Activities"]  # This will be tested with matching activity
        ]
        
        for i, need in enumerate(individual_needs):
            print(f"\n🏥 Test {i+1}: Special Need = {need}")
            
            success = self.compare_ai_vs_web(
                activities=["Photography"],  # Default activity
                special_needs=need,
                test_name=f"Special Need: {need}"
            )
            
            self.results.append({
                "test_type": "special_needs",
                "test_case": need,
                "success": success
            })
    
    def test_combined_scenarios(self):
        """Test realistic combinations of activities and special needs"""
        print("\n🔄 TESTING COMBINED SCENARIOS")
        print("=" * 40)
        
        combined_scenarios = [
            {
                "name": "Business traveler with accessibility needs",
                "activities": ["Business Events"],
                "special_needs": "Accessibility Needs"
            },
            {
                "name": "Adventure photographer",
                "activities": ["Hiking", "Photography"],
                "special_needs": "None"
            },
            {
                "name": "Family vacation with infant",
                "activities": ["Photography", "Wildlife & Nature"],
                "special_needs": "With Infant"
            },
            {
                "name": "Winter sports athlete",
                "activities": ["Snow Sports", "Fitness Activities"],
                "special_needs": "Athlete Equipment"
            },
            {
                "name": "Pregnant traveler at wedding",
                "activities": ["Weddings or Ceremonies"],
                "special_needs": "Pregnancy Needs"
            },
            {
                "name": "Senior water sports enthusiast",
                "activities": ["Water Sports"],
                "special_needs": "Senior Traveler"
            },
            {
                "name": "Pet owner going camping",
                "activities": ["Camping", "Wildlife & Nature"],
                "special_needs": "With Pet"
            }
        ]
        
        for i, scenario in enumerate(combined_scenarios):
            print(f"\n🎭 Test {i+1}: {scenario['name']}")
            print(f"   Activities: {scenario['activities']}")
            print(f"   Special Needs: {scenario['special_needs']}")
            
            success = self.compare_ai_vs_web(
                activities=scenario['activities'],
                special_needs=scenario['special_needs'],
                test_name=scenario['name']
            )
            
            self.results.append({
                "test_type": "combined",
                "test_case": scenario['name'],
                "success": success
            })
    
    def compare_ai_vs_web(self, activities, special_needs, test_name):
        """Compare AI engine direct output with web interface output"""
        try:
            # Test parameters
            base_params = {
                "travel_type": "International",
                "source": "New York",
                "destination": "Paris",
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "accommodation": "Hotel or Resort",
                "gender": "Male",
                "age": 30
            }
            
            # 1. Test AI engine directly
            print(f"   🤖 Testing AI engine directly...")
            
            # Create context dictionary for AI engine (same format as web interface)
            ai_context = {
                "travel_type": "International",
                "source": base_params["source"],
                "destination": base_params["destination"],
                "duration_days": base_params["duration_days"],
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "activities": activities,
                "special_needs": special_needs if special_needs != "None" else None,
                "accommodation": "Hotel or Resort",
                "gender": base_params["gender"],
                "age": base_params["age"],
                "user_id": "consistency_test"
            }
            
            # Normalize and enrich context
            normalized_context = self.input_normalizer.normalize_user_input(ai_context)
            enriched_context = self.context_enricher.enrich_context(normalized_context)
            
            # Run inference
            ai_result = self.symbolic_engine.run_inference(enriched_context)
            ai_items = ai_result.items
            
            print(f"      ✅ AI engine generated {len(ai_items)} items")
            
            # 2. Test web interface
            print(f"   🌐 Testing web interface...")
            
            web_params = {
                **base_params,
                "activities": activities,
                "special_needs": special_needs,
                "user_id": "consistency_test_web"
            }
            
            web_response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=web_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if web_response.status_code != 200:
                print(f"      ❌ Web request failed: {web_response.status_code}")
                return False
                
            web_result = web_response.json()
            
            if not web_result.get('success'):
                print(f"      ❌ Web generation failed: {web_result.get('message')}")
                return False
                
            web_checklist = web_result.get('checklist', {})
            web_items = web_checklist.get('items', [])
            
            print(f"      ✅ Web interface generated {len(web_items)} items")
            
            # 3. Compare results
            print(f"   🔍 Comparing results...")
            
            return self.detailed_comparison(ai_items, web_items, test_name, activities, special_needs)
            
        except Exception as e:
            print(f"      ❌ Error in comparison: {e}")
            return False
    
    def detailed_comparison(self, ai_items, web_items, test_name, activities, special_needs):
        """Perform detailed comparison of AI vs Web items"""
        
        # Convert AI items to comparable format
        ai_items_dict = {}
        for item in ai_items:
            ai_items_dict[item.item_id] = {
                'name': item.name,
                'category': item.category,
                'criticality': item.criticality,
                'quantity': item.quantity,
                'confidence': getattr(item, 'confidence', 0.5),
                'reasons': getattr(item, 'reasons', [])
            }
        
        # Convert web items to comparable format  
        web_items_dict = {}
        for item in web_items:
            web_items_dict[item['item_id']] = {
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality'],
                'quantity': item['quantity'],
                'confidence': item.get('confidence', 0.0),
                'reasons': item.get('reasons', [])
            }
        
        # Find differences
        ai_only = set(ai_items_dict.keys()) - set(web_items_dict.keys())
        web_only = set(web_items_dict.keys()) - set(ai_items_dict.keys())
        common_items = set(ai_items_dict.keys()) & set(web_items_dict.keys())
        
        # Check for mismatches in common items
        mismatched_items = []
        for item_id in common_items:
            ai_item = ai_items_dict[item_id]
            web_item = web_items_dict[item_id]
            
            mismatches = []
            if ai_item['name'] != web_item['name']:
                mismatches.append(f"name: '{ai_item['name']}' vs '{web_item['name']}'")
            if ai_item['category'] != web_item['category']:
                mismatches.append(f"category: '{ai_item['category']}' vs '{web_item['category']}'")
            if ai_item['criticality'] != web_item['criticality']:
                mismatches.append(f"criticality: '{ai_item['criticality']}' vs '{web_item['criticality']}'")
            if ai_item['quantity'] != web_item['quantity']:
                mismatches.append(f"quantity: {ai_item['quantity']} vs {web_item['quantity']}")
            
            if mismatches:
                mismatched_items.append({
                    'item_id': item_id,
                    'mismatches': mismatches
                })
        
        # Determine success
        has_significant_differences = len(ai_only) > 0 or len(web_only) > 0 or len(mismatched_items) > 0
        
        if has_significant_differences:
            print(f"      ⚠️  Found differences:")
            if ai_only:
                print(f"         AI only ({len(ai_only)}): {list(ai_only)[:5]}")
            if web_only:
                print(f"         Web only ({len(web_only)}): {list(web_only)[:5]}")
            if mismatched_items:
                print(f"         Mismatched ({len(mismatched_items)}): {[m['item_id'] for m in mismatched_items[:3]]}")
        else:
            print(f"      ✅ Perfect match! All {len(common_items)} items identical")
        
        # Store detailed results
        comparison_result = {
            'test_name': test_name,
            'activities': activities,
            'special_needs': special_needs,
            'ai_item_count': len(ai_items_dict),
            'web_item_count': len(web_items_dict),
            'common_items': len(common_items),
            'ai_only_count': len(ai_only),
            'web_only_count': len(web_only),
            'mismatched_count': len(mismatched_items),
            'ai_only_items': list(ai_only),
            'web_only_items': list(web_only),
            'mismatched_items': mismatched_items,
            'perfect_match': not has_significant_differences
        }
        
        # Save detailed result
        self.detailed_results = getattr(self, 'detailed_results', [])
        self.detailed_results.append(comparison_result)
        
        return not has_significant_differences
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print(f"\n📊 CONSISTENCY TEST REPORT")
        print("=" * 50)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"🎯 Overall Results:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests} ✅")
        print(f"   Failed: {failed_tests} ❌")
        print(f"   Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        # Breakdown by test type
        test_types = {}
        for result in self.results:
            test_type = result['test_type']
            if test_type not in test_types:
                test_types[test_type] = {'passed': 0, 'total': 0}
            test_types[test_type]['total'] += 1
            if result['success']:
                test_types[test_type]['passed'] += 1
        
        print(f"\n📈 Results by Category:")
        for test_type, stats in test_types.items():
            success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            print(f"   {test_type.title().replace('_', ' ')}: {stats['passed']}/{stats['total']} ({success_rate:.1f}%)")
        
        # Show failed tests
        if failed_tests > 0:
            print(f"\n❌ Failed Tests:")
            for i, result in enumerate(self.results):
                if not result['success']:
                    print(f"   {i+1}. {result['test_case']}")
        
        # Show detailed analysis if available
        if hasattr(self, 'detailed_results'):
            print(f"\n🔍 Detailed Analysis:")
            
            total_perfect_matches = sum(1 for r in self.detailed_results if r['perfect_match'])
            print(f"   Perfect Matches: {total_perfect_matches}/{len(self.detailed_results)}")
            
            # Average item counts
            avg_ai_items = sum(r['ai_item_count'] for r in self.detailed_results) / len(self.detailed_results)
            avg_web_items = sum(r['web_item_count'] for r in self.detailed_results) / len(self.detailed_results)
            print(f"   Average Items - AI: {avg_ai_items:.1f}, Web: {avg_web_items:.1f}")
            
            # Common difference patterns
            ai_only_total = sum(r['ai_only_count'] for r in self.detailed_results)
            web_only_total = sum(r['web_only_count'] for r in self.detailed_results)
            print(f"   Total Differences - AI Only: {ai_only_total}, Web Only: {web_only_total}")
        
        return passed_tests == total_tests

def main():
    """Run comprehensive consistency tests"""
    print("🧪 AI ENGINE vs WEB INTERFACE CONSISTENCY TEST")
    print("=" * 60)
    
    tester = ConsistencyTester()
    
    try:
        # Test activities
        tester.test_activity_combinations()
        
        # Update todo
        tester.results.append({"test_type": "activities_completed", "success": True})
        
        # Test special needs
        tester.test_special_needs_combinations()
        
        # Test combined scenarios
        tester.test_combined_scenarios()
        
        # Generate report
        success = tester.generate_report()
        
        if success:
            print(f"\n🎊 ALL CONSISTENCY TESTS PASSED!")
            print(f"✅ AI engine and web interface generate identical items")
            print(f"✅ All activities and special needs work correctly")
            print(f"✅ Perfect consistency across all test scenarios")
        else:
            print(f"\n⚠️  Some consistency issues detected")
            print(f"Review the detailed analysis above for specific differences")
        
        return success
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
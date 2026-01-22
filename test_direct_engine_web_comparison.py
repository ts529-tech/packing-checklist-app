#!/usr/bin/env python3
"""
Direct comparison between AI engine output and web interface output
to verify they generate identical item lists
"""

import sys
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

class DirectComparisonTester:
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
        
        print(f"✅ AI Engine initialized with {len(self.compiled_rules)} rules and {len(self.item_catalog.items)} items")
        
        self.comparison_results = []
    
    def compare_identical_inputs(self):
        """Compare engine and web interface with identical inputs"""
        print(f"\n🔍 DIRECT ENGINE vs WEB COMPARISON")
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
                "name": "Business Trip with Special Needs",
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
                "name": "Family Vacation",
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
        
        for scenario in test_scenarios:
            print(f"\n📋 Testing Scenario: {scenario['name']}")
            
            # Test AI engine directly
            engine_items = self.test_ai_engine_direct(scenario['params'])
            
            # Test web interface
            web_items = self.test_web_interface(scenario['params'])
            
            if engine_items is not None and web_items is not None:
                # Compare results
                comparison = self.compare_item_sets(engine_items, web_items, scenario['name'])
                self.comparison_results.append(comparison)
                self.print_comparison_result(comparison)
            else:
                print(f"   ❌ Failed to get results for comparison")
                self.comparison_results.append({
                    'scenario': scenario['name'],
                    'success': False,
                    'error': 'Failed to get results from engine or web'
                })
    
    def test_ai_engine_direct(self, params):
        """Test AI engine directly with the same context format as web"""
        try:
            print(f"   🤖 Testing AI engine directly...")
            
            # Use the engine's infer method directly with the same context
            # The engine expects the same format the web adapter uses
            engine_result = self.symbolic_engine.infer(params)
            
            # Convert engine items to comparable format
            engine_items = {}
            for item in engine_result.items:
                engine_items[item.item_id] = {
                    'item_id': item.item_id,
                    'name': item.name,
                    'category': item.category,
                    'criticality': item.criticality,
                    'quantity': item.quantity,
                    'confidence': getattr(item, 'confidence', 0.5),
                    'reasons': getattr(item, 'reasons', [])
                }
            
            print(f"      ✅ Engine generated {len(engine_items)} items")
            return engine_items
            
        except Exception as e:
            print(f"      ❌ Engine test failed: {e}")
            return None
    
    def test_web_interface(self, params):
        """Test web interface with the same parameters"""
        try:
            print(f"   🌐 Testing web interface...")
            
            # Add user_id for web request
            web_params = {**params, "user_id": "direct_comparison_test"}
            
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
                    
                    # Convert web items to comparable format
                    web_items = {}
                    for item in items:
                        web_items[item['item_id']] = {
                            'item_id': item['item_id'],
                            'name': item['name'],
                            'category': item['category'],
                            'criticality': item['criticality'],
                            'quantity': item['quantity'],
                            'confidence': item.get('confidence', 0.5),
                            'reasons': item.get('reasons', [])
                        }
                    
                    print(f"      ✅ Web generated {len(web_items)} items")
                    return web_items
                else:
                    print(f"      ❌ Web generation failed: {result.get('message')}")
                    return None
            else:
                print(f"      ❌ Web request failed: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"      ❌ Web test failed: {e}")
            return None
    
    def compare_item_sets(self, engine_items, web_items, scenario_name):
        """Compare two item sets and return detailed analysis"""
        engine_ids = set(engine_items.keys())
        web_ids = set(web_items.keys())
        
        # Find differences
        engine_only = engine_ids - web_ids
        web_only = web_ids - engine_ids
        common_items = engine_ids & web_ids
        
        # Check for mismatches in common items
        mismatched_items = []
        for item_id in common_items:
            engine_item = engine_items[item_id]
            web_item = web_items[item_id]
            
            mismatches = []
            if engine_item['name'] != web_item['name']:
                mismatches.append(f"name: '{engine_item['name']}' vs '{web_item['name']}'")
            if engine_item['category'] != web_item['category']:
                mismatches.append(f"category: '{engine_item['category']}' vs '{web_item['category']}'")
            if engine_item['criticality'] != web_item['criticality']:
                mismatches.append(f"criticality: '{engine_item['criticality']}' vs '{web_item['criticality']}'")
            if engine_item['quantity'] != web_item['quantity']:
                mismatches.append(f"quantity: {engine_item['quantity']} vs {web_item['quantity']}")
            
            if mismatches:
                mismatched_items.append({
                    'item_id': item_id,
                    'name': web_item['name'],
                    'mismatches': mismatches
                })
        
        # Determine if this is a perfect match
        perfect_match = (len(engine_only) == 0 and 
                        len(web_only) == 0 and 
                        len(mismatched_items) == 0)
        
        return {
            'scenario': scenario_name,
            'engine_count': len(engine_items),
            'web_count': len(web_items),
            'common_count': len(common_items),
            'engine_only_count': len(engine_only),
            'web_only_count': len(web_only),
            'mismatched_count': len(mismatched_items),
            'engine_only_items': list(engine_only),
            'web_only_items': list(web_only),
            'mismatched_items': mismatched_items,
            'perfect_match': perfect_match,
            'success': perfect_match
        }
    
    def print_comparison_result(self, comparison):
        """Print comparison result summary"""
        if comparison['perfect_match']:
            print(f"   🎊 PERFECT MATCH! Both generated {comparison['common_count']} identical items")
        else:
            print(f"   ⚠️  DIFFERENCES FOUND:")
            print(f"      Engine: {comparison['engine_count']} items")
            print(f"      Web: {comparison['web_count']} items") 
            print(f"      Common: {comparison['common_count']} items")
            
            if comparison['engine_only_count'] > 0:
                print(f"      Engine only ({comparison['engine_only_count']}): {comparison['engine_only_items'][:5]}")
            
            if comparison['web_only_count'] > 0:
                print(f"      Web only ({comparison['web_only_count']}): {comparison['web_only_items'][:5]}")
            
            if comparison['mismatched_count'] > 0:
                print(f"      Mismatched ({comparison['mismatched_count']}):")
                for mismatch in comparison['mismatched_items'][:3]:
                    print(f"        • {mismatch['name']}: {', '.join(mismatch['mismatches'])}")
    
    def generate_final_report(self):
        """Generate final comparison report"""
        print(f"\n📊 DIRECT COMPARISON FINAL REPORT")
        print("=" * 50)
        
        total_tests = len(self.comparison_results)
        perfect_matches = sum(1 for r in self.comparison_results if r.get('perfect_match', False))
        failed_tests = sum(1 for r in self.comparison_results if not r.get('success', False))
        
        print(f"🎯 Overall Results:")
        print(f"   Total Scenarios Tested: {total_tests}")
        print(f"   Perfect Matches: {perfect_matches}")
        print(f"   Differences Found: {total_tests - perfect_matches - failed_tests}")
        print(f"   Failed Tests: {failed_tests}")
        print(f"   Match Rate: {(perfect_matches/total_tests*100):.1f}%")
        
        if perfect_matches == total_tests:
            print(f"\n🎊 PERFECT CONSISTENCY CONFIRMED!")
            print(f"✅ AI Engine and Web Interface generate IDENTICAL items")
            print(f"✅ All {total_tests} test scenarios produced perfect matches")
            print(f"✅ Same item IDs, names, categories, criticalities, and quantities")
        else:
            print(f"\n⚠️  INCONSISTENCIES DETECTED")
            
            # Show scenarios with differences
            for result in self.comparison_results:
                if not result.get('perfect_match', False):
                    print(f"\n❌ {result['scenario']}:")
                    if result.get('success', False):
                        print(f"   Engine: {result['engine_count']} items")
                        print(f"   Web: {result['web_count']} items")
                        if result['engine_only_count'] > 0:
                            print(f"   Engine only: {result['engine_only_items']}")
                        if result['web_only_count'] > 0:
                            print(f"   Web only: {result['web_only_items']}")
                    else:
                        print(f"   Error: {result.get('error', 'Unknown error')}")
        
        return perfect_matches == total_tests

def main():
    """Run direct comparison tests"""
    print("🔬 DIRECT ENGINE vs WEB COMPARISON TEST")
    print("=" * 60)
    
    try:
        tester = DirectComparisonTester()
        
        # Run comparison tests
        tester.compare_identical_inputs()
        
        # Generate final report
        success = tester.generate_final_report()
        
        if success:
            print(f"\n🎊 CONSISTENCY VERIFICATION COMPLETE!")
            print(f"✅ Engine and Web Interface outputs are IDENTICAL")
            print(f"✅ Perfect consistency confirmed across all test scenarios")
        else:
            print(f"\n⚠️  Consistency issues detected")
            print(f"Review the detailed analysis above")
        
        return success
        
    except Exception as e:
        print(f"❌ Direct comparison test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
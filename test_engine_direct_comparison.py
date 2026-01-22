#!/usr/bin/env python3
"""
Test the updated AI engine directly and compare with web interface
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
except ImportError as e:
    print(f"❌ Could not import AI engine: {e}")
    print("Make sure PackingChecklistAI-mb-check-1 is in the correct location")
    sys.exit(1)

WEB_BASE_URL = "http://localhost:8081"

class EngineDirectTester:
    def __init__(self):
        # Initialize AI engine components using correct paths
        ai_engine_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1"
        
        print("🔧 Initializing AI Engine Components...")
        
        # Load catalog
        catalog_path = ai_engine_path / "data" / "items" / "item_catalog.json"
        self.item_catalog = load_catalog(str(catalog_path))
        print(f"   ✅ Loaded item catalog: {len(self.item_catalog.items)} items")
        
        # Load task catalog
        task_catalog_path = ai_engine_path / "data" / "tasks" / "task_catalog.json"
        self.task_catalog = load_task_catalog(task_catalog_path)
        print(f"   ✅ Loaded task catalog: {len(self.task_catalog.tasks)} tasks")
        
        # Load rules
        rules_dir = ai_engine_path / "data" / "rules"
        self.rule_compiler = RuleCompiler(task_catalog=self.task_catalog)
        self.compiled_rules = self.rule_compiler.load_rules_from_catalogs(str(rules_dir))
        print(f"   ✅ Loaded rules: {len(self.compiled_rules)} rules")
        
        # Create engine
        self.symbolic_engine = SymbolicEngine(self.item_catalog, self.compiled_rules)
        print(f"   ✅ Created symbolic engine")
        
        self.comparisons = []
    
    def test_engine_direct(self):
        """Test the AI engine directly with various scenarios"""
        print(f"\n🤖 TESTING AI ENGINE DIRECTLY")
        print("=" * 40)
        
        # Test scenarios in the format the engine expects
        test_scenarios = [
            {
                "name": "Basic International Travel",
                "context": {
                    "origin": "New York",
                    "destination": "Paris", 
                    "duration_days": 5,
                    "luggage": "Carry-On",
                    "purpose": "Leisure Trip",
                    "activities": [],
                    "gender": "Male",
                    "age": 30,
                    "accommodation": "Hotel or Resort"
                }
            },
            {
                "name": "Hiking Adventure",
                "context": {
                    "origin": "San Francisco",
                    "destination": "Tokyo",
                    "duration_days": 7,
                    "luggage": "Checked Baggage", 
                    "purpose": "Adventure Trip",
                    "activities": ["Hiking", "Photography"],
                    "gender": "Female",
                    "age": 28,
                    "accommodation": "Short-Term Rental"
                }
            },
            {
                "name": "Business with Medical",
                "context": {
                    "origin": "Boston",
                    "destination": "London",
                    "duration_days": 4,
                    "luggage": "Carry-On",
                    "purpose": "Business Trip", 
                    "activities": ["Business Events"],
                    "special_needs": ["Medical Needs"],
                    "gender": "Male",
                    "age": 45,
                    "accommodation": "Hotel or Resort"
                }
            },
            {
                "name": "Family Water Sports",
                "context": {
                    "origin": "Chicago",
                    "destination": "Sydney",
                    "duration_days": 10,
                    "luggage": "Checked Baggage",
                    "purpose": "Family Visit",
                    "activities": ["Water Sports", "Photography"],
                    "special_needs": ["With Child"],
                    "gender": "Female",
                    "age": 35,
                    "accommodation": "With Family or Friends"
                }
            }
        ]
        
        for scenario in test_scenarios:
            print(f"\n📋 Testing: {scenario['name']}")
            
            try:
                # Run the engine directly
                engine_result = self.symbolic_engine.infer(scenario['context'])
                
                print(f"   🤖 Engine Results:")
                print(f"      Items: {len(engine_result.items)}")
                print(f"      Tasks: {len(engine_result.tasks)}")
                print(f"      Rules Activated: {len(engine_result.rule_activations)}")
                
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
                
                # Show sample items
                sample_items = list(engine_items.values())[:5]
                print(f"      Sample Items:")
                for item in sample_items:
                    reasons = ', '.join(item['reasons'][:1]) if item['reasons'] else 'No reason'
                    print(f"        • {item['name']} ({item['category']}, {item['criticality']}) - {reasons}")
                
                # Store result for later comparison
                scenario['engine_result'] = {
                    'items': engine_items,
                    'total_items': len(engine_items),
                    'item_ids': sorted(engine_items.keys())
                }
                
            except Exception as e:
                print(f"   ❌ Engine test failed: {e}")
                import traceback
                traceback.print_exc()
                scenario['engine_result'] = None
    
    def test_web_interface_comparison(self):
        """Test web interface with converted parameters and compare"""
        print(f"\n🌐 TESTING WEB INTERFACE FOR COMPARISON")
        print("=" * 50)
        
        # Test scenarios converted to web interface format
        web_scenarios = [
            {
                "name": "Basic International Travel",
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
                "name": "Business with Medical",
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
                "name": "Family Water Sports",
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
        
        for i, scenario in enumerate(web_scenarios):
            print(f"\n📋 Testing: {scenario['name']}")
            
            try:
                # Make web request
                web_params = {**scenario['params'], "user_id": f"engine_comparison_test_{i}"}
                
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
                        
                        print(f"   🌐 Web Results:")
                        print(f"      Items: {len(items)}")
                        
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
                        
                        # Show sample items
                        sample_items = list(web_items.values())[:5]
                        print(f"      Sample Items:")
                        for item in sample_items:
                            reasons = ', '.join(item['reasons'][:1]) if item['reasons'] else 'No reason'
                            print(f"        • {item['name']} ({item['category']}, {item['criticality']}) - {reasons}")
                        
                        # Store result for comparison
                        scenario['web_result'] = {
                            'items': web_items,
                            'total_items': len(web_items),
                            'item_ids': sorted(web_items.keys())
                        }
                        
                    else:
                        print(f"   ❌ Web generation failed: {result.get('message')}")
                        scenario['web_result'] = None
                else:
                    print(f"   ❌ Web request failed: {response.status_code}")
                    scenario['web_result'] = None
                    
            except Exception as e:
                print(f"   ❌ Web test failed: {e}")
                scenario['web_result'] = None
        
        return web_scenarios
    
    def compare_engine_vs_web(self, engine_scenarios, web_scenarios):
        """Compare engine results with web results"""
        print(f"\n🔍 COMPARING ENGINE vs WEB RESULTS")
        print("=" * 50)
        
        comparisons = []
        
        for i, (engine_scenario, web_scenario) in enumerate(zip(engine_scenarios, web_scenarios)):
            print(f"\n📊 Comparison: {engine_scenario['name']}")
            
            engine_result = engine_scenario.get('engine_result')
            web_result = web_scenario.get('web_result')
            
            if engine_result is None or web_result is None:
                print(f"   ❌ Cannot compare - missing results")
                comparisons.append({
                    'scenario': engine_scenario['name'],
                    'success': False,
                    'error': 'Missing engine or web results'
                })
                continue
            
            # Compare item counts
            engine_count = engine_result['total_items']
            web_count = web_result['total_items']
            
            print(f"   📋 Item Counts:")
            print(f"      Engine: {engine_count} items")
            print(f"      Web: {web_count} items")
            print(f"      Difference: {web_count - engine_count:+d}")
            
            # Compare item sets
            engine_ids = set(engine_result['item_ids'])
            web_ids = set(web_result['item_ids'])
            
            common_items = engine_ids & web_ids
            engine_only = engine_ids - web_ids
            web_only = web_ids - engine_ids
            
            print(f"   🔍 Item Set Analysis:")
            print(f"      Common items: {len(common_items)}")
            print(f"      Engine only: {len(engine_only)}")
            print(f"      Web only: {len(web_only)}")
            
            if engine_only:
                print(f"      Engine exclusive: {list(engine_only)[:5]}")
            if web_only:
                print(f"      Web exclusive: {list(web_only)[:5]}")
            
            # Check for property mismatches in common items
            mismatches = []
            for item_id in common_items:
                engine_item = engine_result['items'][item_id]
                web_item = web_result['items'][item_id]
                
                item_mismatches = []
                if engine_item['name'] != web_item['name']:
                    item_mismatches.append(f"name: '{engine_item['name']}' vs '{web_item['name']}'")
                if engine_item['category'] != web_item['category']:
                    item_mismatches.append(f"category: '{engine_item['category']}' vs '{web_item['category']}'")
                if engine_item['criticality'] != web_item['criticality']:
                    item_mismatches.append(f"criticality: '{engine_item['criticality']}' vs '{web_item['criticality']}'")
                if engine_item['quantity'] != web_item['quantity']:
                    item_mismatches.append(f"quantity: {engine_item['quantity']} vs {web_item['quantity']}")
                
                if item_mismatches:
                    mismatches.append({
                        'item_id': item_id,
                        'name': web_item['name'],
                        'mismatches': item_mismatches
                    })
            
            if mismatches:
                print(f"   ⚠️  Property mismatches: {len(mismatches)}")
                for mismatch in mismatches[:3]:
                    print(f"      • {mismatch['name']}: {mismatch['mismatches'][0]}")
            
            # Determine match quality
            perfect_match = (len(engine_only) == 0 and 
                            len(web_only) == 0 and 
                            len(mismatches) == 0)
            
            if perfect_match:
                print(f"   🎊 PERFECT MATCH!")
            else:
                total_differences = len(engine_only) + len(web_only) + len(mismatches)
                print(f"   ⚠️  {total_differences} differences detected")
            
            comparisons.append({
                'scenario': engine_scenario['name'],
                'success': perfect_match,
                'engine_count': engine_count,
                'web_count': web_count,
                'common_count': len(common_items),
                'engine_only_count': len(engine_only),
                'web_only_count': len(web_only),
                'mismatch_count': len(mismatches),
                'perfect_match': perfect_match
            })
        
        return comparisons
    
    def generate_final_report(self, comparisons):
        """Generate final comparison report"""
        print(f"\n📊 FINAL ENGINE vs WEB COMPARISON REPORT")
        print("=" * 60)
        
        total_tests = len(comparisons)
        perfect_matches = sum(1 for c in comparisons if c.get('perfect_match', False))
        failed_tests = sum(1 for c in comparisons if not c.get('success', False))
        
        print(f"🎯 Overall Results:")
        print(f"   Total Comparisons: {total_tests}")
        print(f"   Perfect Matches: {perfect_matches}")
        print(f"   Differences Found: {total_tests - perfect_matches - failed_tests}")
        print(f"   Failed Tests: {failed_tests}")
        print(f"   Match Rate: {(perfect_matches/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
        
        if perfect_matches == total_tests:
            print(f"\n🎊 COMPLETE ENGINE-WEB CONSISTENCY!")
            print(f"✅ AI Engine and Web Interface generate IDENTICAL results")
            print(f"✅ All {total_tests} scenarios produced perfect matches")
            print(f"✅ Web interface perfectly represents engine output")
        else:
            print(f"\n📈 Comparison Summary:")
            for comparison in comparisons:
                status = "✅" if comparison.get('perfect_match', False) else "⚠️"
                print(f"   {status} {comparison['scenario']}: Engine({comparison.get('engine_count', '?')}) vs Web({comparison.get('web_count', '?')})")
        
        return perfect_matches == total_tests

def main():
    """Run engine direct comparison test"""
    print("🔬 AI ENGINE DIRECT COMPARISON TEST")
    print("=" * 50)
    
    try:
        tester = EngineDirectTester()
        
        # Test engine scenarios (this modifies scenarios in place)
        engine_scenarios = [
            {"name": "Basic International Travel", "context": {"origin": "New York", "destination": "Paris", "duration_days": 5, "luggage": "Carry-On", "purpose": "Leisure Trip", "activities": [], "gender": "Male", "age": 30, "accommodation": "Hotel or Resort"}},
            {"name": "Hiking Adventure", "context": {"origin": "San Francisco", "destination": "Tokyo", "duration_days": 7, "luggage": "Checked Baggage", "purpose": "Adventure Trip", "activities": ["Hiking", "Photography"], "gender": "Female", "age": 28, "accommodation": "Short-Term Rental"}},
            {"name": "Business with Medical", "context": {"origin": "Boston", "destination": "London", "duration_days": 4, "luggage": "Carry-On", "purpose": "Business Trip", "activities": ["Business Events"], "special_needs": ["Medical Needs"], "gender": "Male", "age": 45, "accommodation": "Hotel or Resort"}},
            {"name": "Family Water Sports", "context": {"origin": "Chicago", "destination": "Sydney", "duration_days": 10, "luggage": "Checked Baggage", "purpose": "Family Visit", "activities": ["Water Sports", "Photography"], "special_needs": ["With Child"], "gender": "Female", "age": 35, "accommodation": "With Family or Friends"}}
        ]
        
        # Test engine directly
        tester.test_engine_direct()
        
        # Update engine_scenarios with results
        for i, scenario in enumerate(engine_scenarios):
            if i < len(engine_scenarios):
                # Results were stored in the scenarios during test_engine_direct
                pass
        
        # Test web interface
        web_scenarios = tester.test_web_interface_comparison()
        
        # Compare results
        comparisons = tester.compare_engine_vs_web(engine_scenarios, web_scenarios)
        
        # Generate final report
        success = tester.generate_final_report(comparisons)
        
        return success
        
    except Exception as e:
        print(f"❌ Engine direct comparison test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
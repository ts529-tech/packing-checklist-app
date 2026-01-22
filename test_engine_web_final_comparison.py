#!/usr/bin/env python3
"""
Final comparison test between AI engine and web interface
with correct understanding of engine output structure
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

class FinalComparisonTester:
    def __init__(self):
        # Initialize AI engine components
        ai_engine_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1"
        
        print("🔧 Initializing AI Engine...")
        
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
        
        print(f"✅ Engine initialized: {len(self.compiled_rules)} rules, {len(self.item_catalog.items)} items")
    
    def run_comprehensive_comparison(self):
        """Run comprehensive comparison between engine and web"""
        print(f"\n🔍 COMPREHENSIVE ENGINE vs WEB COMPARISON")
        print("=" * 60)
        
        test_scenarios = [
            {
                "name": "Basic International Trip",
                "engine_context": {
                    "origin": "New York",
                    "destination": "Paris",
                    "duration_days": 5,
                    "luggage": "Carry-On",
                    "purpose": "Leisure Trip",
                    "activities": [],
                    "gender": "Male",
                    "age": 30,
                    "accommodation": "Hotel or Resort"
                },
                "web_params": {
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
                "engine_context": {
                    "origin": "San Francisco",
                    "destination": "Tokyo",
                    "duration_days": 7,
                    "luggage": "Checked Baggage",
                    "purpose": "Adventure Trip",
                    "activities": ["Hiking", "Photography"],
                    "gender": "Female",
                    "age": 28,
                    "accommodation": "Short-Term Rental"
                },
                "web_params": {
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
                "engine_context": {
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
                },
                "web_params": {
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
            }
        ]
        
        comparison_results = []
        
        for scenario in test_scenarios:
            print(f"\n📋 Testing: {scenario['name']}")
            
            # Test engine
            engine_items = self.test_engine_direct(scenario['engine_context'])
            
            # Test web
            web_items = self.test_web_interface(scenario['web_params'])
            
            if engine_items is not None and web_items is not None:
                # Compare
                comparison = self.compare_results(engine_items, web_items, scenario['name'])
                comparison_results.append(comparison)
                self.print_comparison_summary(comparison)
            else:
                print(f"   ❌ Comparison failed - missing data")
                comparison_results.append({
                    'scenario': scenario['name'],
                    'success': False,
                    'perfect_match': False
                })
        
        return comparison_results
    
    def test_engine_direct(self, context):
        """Test AI engine directly"""
        try:
            print(f"   🤖 Testing engine...")
            result = self.symbolic_engine.infer(context)
            
            # Convert engine output to comparable format
            engine_items = {}
            for item_id, candidate in result.items.items():
                # Look up item details from catalog
                catalog_item = self.item_catalog.get(item_id)
                if catalog_item:
                    # Extract category from item_id (format: CATEGORY-ITEM)
                    category = item_id.split('-')[0] if '-' in item_id else 'UNK'
                    
                    engine_items[item_id] = {
                        'item_id': item_id,
                        'name': catalog_item.name,
                        'category': category,
                        'criticality': candidate.criticality,
                        'quantity': candidate.qty or 1,
                        'confidence': candidate.confidence,
                        'reasons': list(candidate.reasons) if candidate.reasons else []
                    }
            
            print(f"      ✅ Engine: {len(engine_items)} items")
            return engine_items
            
        except Exception as e:
            print(f"      ❌ Engine failed: {e}")
            return None
    
    def test_web_interface(self, params):
        """Test web interface"""
        try:
            print(f"   🌐 Testing web...")
            web_params = {**params, "user_id": "final_comparison_test"}
            
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=web_params,
                headers={'Content-Type': 'application/json'},
                timeout=20
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    items = result['checklist'].get('items', [])
                    
                    # Convert to comparable format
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
                    
                    print(f"      ✅ Web: {len(web_items)} items")
                    return web_items
            
            print(f"      ❌ Web failed: {response.status_code}")
            return None
            
        except Exception as e:
            print(f"      ❌ Web failed: {e}")
            return None
    
    def compare_results(self, engine_items, web_items, scenario_name):
        """Compare engine and web results"""
        engine_ids = set(engine_items.keys())
        web_ids = set(web_items.keys())
        
        # Find differences
        common_items = engine_ids & web_ids
        engine_only = engine_ids - web_ids
        web_only = web_ids - engine_ids
        
        # Check property mismatches in common items
        mismatches = []
        for item_id in common_items:
            engine_item = engine_items[item_id]
            web_item = web_items[item_id]
            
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
        
        perfect_match = (len(engine_only) == 0 and 
                        len(web_only) == 0 and 
                        len(mismatches) == 0)
        
        return {
            'scenario': scenario_name,
            'engine_count': len(engine_items),
            'web_count': len(web_items),
            'common_count': len(common_items),
            'engine_only_count': len(engine_only),
            'web_only_count': len(web_only),
            'mismatch_count': len(mismatches),
            'engine_only_items': list(engine_only)[:5],
            'web_only_items': list(web_only)[:5],
            'mismatched_items': mismatches[:5],
            'perfect_match': perfect_match,
            'success': True
        }
    
    def print_comparison_summary(self, comparison):
        """Print comparison summary"""
        print(f"   📊 Comparison Results:")
        print(f"      Engine: {comparison['engine_count']} items")
        print(f"      Web: {comparison['web_count']} items")
        print(f"      Common: {comparison['common_count']} items")
        
        if comparison['perfect_match']:
            print(f"   🎊 PERFECT MATCH!")
        else:
            print(f"   ⚠️  Differences found:")
            if comparison['engine_only_count'] > 0:
                print(f"      Engine only: {comparison['engine_only_items']}")
            if comparison['web_only_count'] > 0:
                print(f"      Web only: {comparison['web_only_items']}")
            if comparison['mismatch_count'] > 0:
                print(f"      Mismatches: {comparison['mismatch_count']}")
                for mismatch in comparison['mismatched_items'][:2]:
                    print(f"        • {mismatch['name']}: {mismatch['mismatches'][0]}")
    
    def generate_final_report(self, comparison_results):
        """Generate final comparison report"""
        print(f"\n📊 FINAL ENGINE vs WEB COMPARISON REPORT")
        print("=" * 70)
        
        total_tests = len(comparison_results)
        successful_tests = [r for r in comparison_results if r.get('success', False)]
        perfect_matches = [r for r in successful_tests if r.get('perfect_match', False)]
        
        print(f"🎯 Overall Results:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Successful Tests: {len(successful_tests)}")
        print(f"   Perfect Matches: {len(perfect_matches)}")
        print(f"   Match Rate: {(len(perfect_matches)/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
        
        if len(perfect_matches) == total_tests:
            print(f"\n🎊 COMPLETE ENGINE-WEB CONSISTENCY CONFIRMED!")
            print(f"✅ AI Engine and Web Interface generate IDENTICAL results")
            print(f"✅ Perfect consistency across all {total_tests} test scenarios")
            print(f"✅ Same items, quantities, criticalities, and properties")
            
            # Show item counts for perfect matches
            print(f"\n📋 Test Results Summary:")
            for result in perfect_matches:
                print(f"   • {result['scenario']}: {result['common_count']} identical items")
        
        else:
            print(f"\n📈 Detailed Analysis:")
            for result in successful_tests:
                status = "✅" if result.get('perfect_match', False) else "⚠️"
                print(f"   {status} {result['scenario']}:")
                print(f"      Engine: {result['engine_count']} items")
                print(f"      Web: {result['web_count']} items")
                if not result.get('perfect_match', False):
                    print(f"      Differences: E-only({result['engine_only_count']}), W-only({result['web_only_count']}), Mismatched({result['mismatch_count']})")
        
        return len(perfect_matches) == total_tests

def main():
    """Run final engine vs web comparison"""
    print("🔬 FINAL AI ENGINE vs WEB INTERFACE COMPARISON")
    print("=" * 70)
    
    try:
        tester = FinalComparisonTester()
        
        # Run comprehensive comparison
        comparison_results = tester.run_comprehensive_comparison()
        
        # Generate final report
        perfect_consistency = tester.generate_final_report(comparison_results)
        
        if perfect_consistency:
            print(f"\n🎊 VERIFICATION COMPLETE: ENGINE AND WEB ARE IDENTICAL!")
        else:
            print(f"\n⚠️  Engine and web have some differences")
        
        return perfect_consistency
        
    except Exception as e:
        print(f"❌ Final comparison failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
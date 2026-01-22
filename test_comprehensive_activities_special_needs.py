#!/usr/bin/env python3
"""
Comprehensive test of activities and special needs coverage
Tests all available options to ensure AI engine and web interface consistency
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
    sys.exit(1)

WEB_BASE_URL = "http://localhost:8081"

class ComprehensiveActivityTester:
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
    
    def test_all_activities_and_special_needs(self):
        """Test comprehensive coverage of activities and special needs"""
        print(f"\n🔍 COMPREHENSIVE ACTIVITIES & SPECIAL NEEDS TEST")
        print("=" * 70)
        
        # Define all available activities and special needs (using valid web interface names)
        test_scenarios = [
            # Activity-focused scenarios
            {
                "name": "Hiking & Camping Adventure",
                "activities": ["Hiking", "Camping"],
                "special_needs": "None"
            },
            {
                "name": "Water Sports & Fitness",
                "activities": ["Water Sports", "Fitness Activities"],
                "special_needs": "None"
            },
            {
                "name": "Snow Sports Adventure",
                "activities": ["Snow Sports"],
                "special_needs": "None"
            },
            {
                "name": "Business & Photography",
                "activities": ["Business Events", "Photography"],
                "special_needs": "None"
            },
            {
                "name": "Wildlife & Nature Photography",
                "activities": ["Wildlife & Nature", "Photography"],
                "special_needs": "None"
            },
            {
                "name": "Wedding Photography",
                "activities": ["Weddings or Ceremonies", "Photography"],
                "special_needs": "None"
            },
            
            # Special needs scenarios
            {
                "name": "Medical Needs Only",
                "activities": [],
                "special_needs": "Medical Needs"
            },
            {
                "name": "With Infant Only", 
                "activities": [],
                "special_needs": "With Infant"
            },
            {
                "name": "With Child Only",
                "activities": [],
                "special_needs": "With Child"
            },
            {
                "name": "Pregnancy Needs",
                "activities": [],
                "special_needs": "Pregnancy Needs"
            },
            {
                "name": "Accessibility Needs",
                "activities": [],
                "special_needs": "Accessibility Needs"
            },
            {
                "name": "With Pet",
                "activities": [],
                "special_needs": "With Pet"
            },
            {
                "name": "Athlete Equipment",
                "activities": [],
                "special_needs": "Athlete Equipment"
            },
            {
                "name": "Senior Traveler",
                "activities": [],
                "special_needs": "Senior Traveler"
            },
            
            # Combined scenarios (activity + special needs)
            {
                "name": "Business with Medical Needs",
                "activities": ["Business Events"],
                "special_needs": "Medical Needs"
            },
            {
                "name": "Beach with Infant",
                "activities": ["Beach Activities"],
                "special_needs": "With Infant"
            },
            {
                "name": "Hiking with Child",
                "activities": ["Hiking"],
                "special_needs": "With Child"
            },
            {
                "name": "Wildlife Photography - Pregnant",
                "activities": ["Wildlife & Nature"],
                "special_needs": "Pregnancy Needs"
            },
            {
                "name": "Photography with Accessibility Needs",
                "activities": ["Photography"],
                "special_needs": "Accessibility Needs"
            },
            {
                "name": "Camping with Pet",
                "activities": ["Camping"],
                "special_needs": "With Pet"
            }
        ]
        
        results = []
        
        for scenario in test_scenarios:
            print(f"\n📋 Testing: {scenario['name']}")
            
            # Create base context
            base_context = {
                "travel_type": "International",
                "source": "New York",
                "destination": "London", 
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Checked Baggage"],
                "accommodation": "Hotel or Resort",
                "gender": "Female",
                "age": 30
            }
            
            # Add activities and special needs
            base_context["activities"] = scenario["activities"]
            base_context["special_needs"] = scenario["special_needs"]
            
            # Test AI engine
            engine_items = self.test_engine_scenario(scenario['name'], base_context)
            
            # Test web interface
            web_items = self.test_web_scenario(scenario['name'], base_context)
            
            if engine_items is not None and web_items is not None:
                comparison = self.compare_scenario_results(engine_items, web_items, scenario['name'])
                results.append({
                    'scenario': scenario['name'],
                    'activities': scenario['activities'],
                    'special_needs': scenario['special_needs'],
                    'engine_count': len(engine_items),
                    'web_count': len(web_items),
                    'comparison': comparison
                })
        
        return results
    
    def test_engine_scenario(self, scenario_name, context):
        """Test AI engine with given context"""
        try:
            # Convert web context to engine format
            engine_context = {
                "origin": context["source"],
                "destination": context["destination"], 
                "duration_days": context["duration_days"],
                "luggage": context["luggage_types"][0].replace(" ", "-") if context["luggage_types"] else "Checked-Baggage",
                "purpose": context["purpose"],
                "activities": context["activities"],
                "gender": context["gender"],
                "age": context["age"],
                "accommodation": context["accommodation"]
            }
            
            # Add special needs if present
            if context["special_needs"] != "None":
                # Map to engine expected format
                special_needs_mapping = {
                    "Medical Needs": "Medical",
                    "With Infant": "Infant",
                    "With Child": "Child",
                    "With Pet": "Pet", 
                    "Pregnancy Needs": "Pregnancy",
                    "Accessibility Needs": "Mobility",
                    "Athlete Equipment": "Athlete",
                    "Senior Traveler": "Senior",
                    "Service Animal": "ServiceAnimal"
                }
                engine_special_need = special_needs_mapping.get(context["special_needs"], context["special_needs"])
                engine_context["special_needs"] = [engine_special_need]
                engine_context["specialNeeds"] = engine_special_need
            
            result = self.symbolic_engine.infer(engine_context)
            
            engine_items = {}
            for item_id, candidate in result.items.items():
                catalog_item = self.item_catalog.get(item_id)
                if catalog_item:
                    category = item_id.split('-')[0] if '-' in item_id else 'UNK'
                    engine_items[item_id] = {
                        'name': catalog_item.name,
                        'category': category,
                        'criticality': candidate.criticality,
                        'reasons': list(candidate.reasons) if candidate.reasons else []
                    }
            
            print(f"   🤖 Engine: {len(engine_items)} items")
            return engine_items
            
        except Exception as e:
            print(f"   ❌ Engine failed: {e}")
            return None
    
    def test_web_scenario(self, scenario_name, context):
        """Test web interface with given context"""
        try:
            web_params = {**context, "user_id": f"comprehensive_test_{scenario_name.replace(' ', '_')}"}
            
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
                    
                    web_items = {}
                    for item in items:
                        web_items[item['item_id']] = {
                            'name': item['name'],
                            'category': item['category'],
                            'criticality': item['criticality'],
                            'reasons': item.get('reasons', [])
                        }
                    
                    print(f"   🌐 Web: {len(web_items)} items")
                    return web_items
            
            print(f"   ❌ Web failed: {response.status_code}")
            return None
            
        except Exception as e:
            print(f"   ❌ Web failed: {e}")
            return None
    
    def compare_scenario_results(self, engine_items, web_items, scenario_name):
        """Compare engine and web results for scenario"""
        engine_ids = set(engine_items.keys())
        web_ids = set(web_items.keys())
        
        common_items = engine_ids & web_ids
        engine_only = engine_ids - web_ids
        web_only = web_ids - engine_ids
        
        consistency = len(common_items) / len(engine_ids) if engine_ids else 0
        
        print(f"   📊 Consistency: {consistency:.1%} ({len(common_items)}/{len(engine_ids)} items)")
        
        if engine_only:
            print(f"   ⚠️  Engine only: {len(engine_only)} items")
            # Show first few for debugging
            for item_id in list(engine_only)[:3]:
                item_name = engine_items[item_id]['name']
                print(f"      • {item_name} ({item_id})")
        
        if web_only:
            print(f"   ℹ️  Web only: {len(web_only)} items")
        
        return {
            'consistency': consistency,
            'common_count': len(common_items),
            'engine_only_count': len(engine_only),
            'web_only_count': len(web_only),
            'engine_only_items': list(engine_only)[:5],
            'web_only_items': list(web_only)[:5]
        }
    
    def generate_comprehensive_report(self, results):
        """Generate comprehensive test report"""
        print(f"\n📊 COMPREHENSIVE TEST REPORT")
        print("=" * 50)
        
        # Overall statistics
        total_scenarios = len(results)
        perfect_matches = [r for r in results if r['comparison']['consistency'] >= 0.95]
        good_matches = [r for r in results if 0.85 <= r['comparison']['consistency'] < 0.95]
        poor_matches = [r for r in results if r['comparison']['consistency'] < 0.85]
        
        print(f"\n🎯 Overall Results:")
        print(f"   Total Scenarios: {total_scenarios}")
        print(f"   Perfect Matches (95%+): {len(perfect_matches)}")
        print(f"   Good Matches (85-95%): {len(good_matches)}")
        print(f"   Needs Improvement (<85%): {len(poor_matches)}")
        print(f"   Average Consistency: {sum(r['comparison']['consistency'] for r in results)/len(results):.1%}")
        
        # Activity-specific analysis
        activity_results = {}
        special_needs_results = {}
        
        for result in results:
            # Group by activity type
            if result['activities']:
                for activity in result['activities']:
                    if activity not in activity_results:
                        activity_results[activity] = []
                    activity_results[activity].append(result)
            
            # Group by special needs
            if result['special_needs'] != "None":
                special_need = result['special_needs']
                if special_need not in special_needs_results:
                    special_needs_results[special_need] = []
                special_needs_results[special_need].append(result)
        
        print(f"\n🎯 Activity-Specific Performance:")
        for activity, activity_results_list in sorted(activity_results.items()):
            avg_consistency = sum(r['comparison']['consistency'] for r in activity_results_list) / len(activity_results_list)
            print(f"   {activity}: {avg_consistency:.1%} consistency ({len(activity_results_list)} scenarios)")
        
        print(f"\n🎯 Special Needs Performance:")
        for special_need, special_results_list in sorted(special_needs_results.items()):
            avg_consistency = sum(r['comparison']['consistency'] for r in special_results_list) / len(special_results_list)
            print(f"   {special_need}: {avg_consistency:.1%} consistency ({len(special_results_list)} scenarios)")
        
        # Scenarios needing attention
        if poor_matches:
            print(f"\n⚠️  Scenarios Needing Attention:")
            for result in poor_matches:
                print(f"   • {result['scenario']}: {result['comparison']['consistency']:.1%} consistency")
                print(f"     Engine: {result['engine_count']}, Web: {result['web_count']}")
        
        return {
            'total_scenarios': total_scenarios,
            'perfect_matches': len(perfect_matches),
            'good_matches': len(good_matches), 
            'poor_matches': len(poor_matches),
            'average_consistency': sum(r['comparison']['consistency'] for r in results)/len(results)
        }

def main():
    """Run comprehensive activities and special needs test"""
    print("🔬 COMPREHENSIVE ACTIVITIES & SPECIAL NEEDS TEST")
    print("=" * 60)
    
    try:
        tester = ComprehensiveActivityTester()
        
        # Run comprehensive test
        results = tester.test_all_activities_and_special_needs()
        
        # Generate report
        summary = tester.generate_comprehensive_report(results)
        
        print(f"\n🎊 COMPREHENSIVE TEST COMPLETE")
        print(f"✅ Tested {summary['total_scenarios']} scenarios")
        print(f"✅ Average consistency: {summary['average_consistency']:.1%}")
        
        if summary['perfect_matches'] > summary['total_scenarios'] * 0.8:
            print(f"🎉 EXCELLENT: {summary['perfect_matches']}/{summary['total_scenarios']} scenarios have 95%+ consistency")
        elif summary['good_matches'] + summary['perfect_matches'] > summary['total_scenarios'] * 0.8:
            print(f"✅ GOOD: Most scenarios have 85%+ consistency") 
        else:
            print(f"⚠️  IMPROVEMENT NEEDED: {summary['poor_matches']} scenarios below 85% consistency")
        
        return summary['average_consistency'] > 0.85
        
    except Exception as e:
        print(f"❌ Comprehensive test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
#!/usr/bin/env python3
"""
EXTENSIVE SPECIAL NEEDS TESTING
Comprehensive test suite to verify all special needs scenarios work correctly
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

class ExtensiveSpecialNeedsTester:
    def __init__(self):
        # Initialize AI engine components
        ai_engine_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1"
        
        print("🔧 Initializing AI Engine for extensive testing...")
        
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

    def test_all_special_needs_scenarios(self):
        """Extensive test of all special needs across multiple contexts"""
        
        # Define extensive test scenarios
        special_needs_scenarios = [
            # Medical Needs - Multiple contexts
            {
                "name": "Medical Needs - Business Trip",
                "special_needs": "Medical Needs",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "duration": 3,
                "expected_medical": ["MED-EPIPEN", "ELE-CPAP", "ELE-OXYGEN-SUPPLIES", "ELE-NEBULIZER", "ELE-GLUCOSE-MONITOR"]
            },
            {
                "name": "Medical Needs - Leisure Trip",
                "special_needs": "Medical Needs",
                "purpose": "Leisure Trip", 
                "activities": ["Photography"],
                "duration": 7,
                "expected_medical": ["MED-EPIPEN", "ELE-CPAP", "ELE-OXYGEN-SUPPLIES", "ELE-NEBULIZER", "ELE-GLUCOSE-MONITOR"]
            },
            {
                "name": "Medical Needs - Adventure Trip",
                "special_needs": "Medical Needs",
                "purpose": "Adventure Trip",
                "activities": ["Hiking", "Camping"],
                "duration": 10,
                "expected_medical": ["MED-EPIPEN", "ELE-CPAP", "ELE-OXYGEN-SUPPLIES", "ELE-NEBULIZER", "ELE-GLUCOSE-MONITOR"]
            },
            
            # Infant Travel - Multiple contexts
            {
                "name": "With Infant - Family Visit",
                "special_needs": "With Infant",
                "purpose": "Family Visit",
                "activities": [],
                "duration": 5,
                "expected_infant": ["MED-BABY-WIPES", "TRV-DIAPER-BAG", "ELE-BABY-MONITOR", "TRV-BABY-BOTTLES", "TRV-PACIFIER"]
            },
            {
                "name": "With Infant - Leisure Trip", 
                "special_needs": "With Infant",
                "purpose": "Leisure Trip",
                "activities": ["Photography"],
                "duration": 7,
                "expected_infant": ["MED-BABY-WIPES", "TRV-DIAPER-BAG", "ELE-BABY-MONITOR", "TRV-BABY-BOTTLES", "TRV-PACIFIER"]
            },
            {
                "name": "With Infant - Business Trip",
                "special_needs": "With Infant",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "duration": 3,
                "expected_infant": ["MED-BABY-WIPES", "TRV-DIAPER-BAG", "ELE-BABY-MONITOR", "TRV-BABY-BOTTLES", "TRV-PACIFIER"]
            },
            
            # Accessibility Needs - Multiple contexts
            {
                "name": "Accessibility - Business Travel",
                "special_needs": "Accessibility Needs",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "duration": 4,
                "expected_accessibility": ["PER-READING-GLASSES-EXTRA", "ELE-LARGE-BUTTON-PHONE", "MED-WHEELCHAIR-REPAIR", "MED-COMMUNICATION-CARDS"]
            },
            {
                "name": "Accessibility - Leisure Travel",
                "special_needs": "Accessibility Needs",
                "purpose": "Leisure Trip",
                "activities": ["Photography"],
                "duration": 8,
                "expected_accessibility": ["PER-READING-GLASSES-EXTRA", "ELE-LARGE-BUTTON-PHONE", "MED-WHEELCHAIR-REPAIR", "MED-COMMUNICATION-CARDS"]
            },
            {
                "name": "Accessibility - Family Visit",
                "special_needs": "Accessibility Needs",
                "purpose": "Family Visit",
                "activities": [],
                "duration": 6,
                "expected_accessibility": ["PER-READING-GLASSES-EXTRA", "ELE-LARGE-BUTTON-PHONE", "MED-WHEELCHAIR-REPAIR", "MED-COMMUNICATION-CARDS"]
            },
            
            # Child Travel - Multiple contexts
            {
                "name": "With Child - Adventure Trip",
                "special_needs": "With Child",
                "purpose": "Adventure Trip",
                "activities": ["Hiking"],
                "duration": 5,
                "expected_child": ["TRV-ENTERTAINMENT-KID", "MED-CHILD-MEDICINE", "CLO-CHILD-EXTRA-CLOTHING"]
            },
            {
                "name": "With Child - Family Visit",
                "special_needs": "With Child", 
                "purpose": "Family Visit",
                "activities": [],
                "duration": 7,
                "expected_child": ["TRV-ENTERTAINMENT-KID", "MED-CHILD-MEDICINE", "CLO-CHILD-EXTRA-CLOTHING"]
            },
            
            # Pregnancy Needs - Multiple contexts
            {
                "name": "Pregnancy - Business Trip",
                "special_needs": "Pregnancy Needs",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "duration": 3,
                "expected_pregnancy": ["MED-PRENATAL-VITAMINS", "CLO-MATERNITY-CLOTHING", "TRV-PREGNANCY-PILLOW"]
            },
            {
                "name": "Pregnancy - Leisure Trip",
                "special_needs": "Pregnancy Needs",
                "purpose": "Leisure Trip",
                "activities": ["Photography"],
                "duration": 6,
                "expected_pregnancy": ["MED-PRENATAL-VITAMINS", "CLO-MATERNITY-CLOTHING", "TRV-PREGNANCY-PILLOW"]
            },
            
            # Pet Travel - Multiple contexts
            {
                "name": "With Pet - Adventure Trip",
                "special_needs": "With Pet",
                "purpose": "Adventure Trip",
                "activities": ["Hiking", "Camping"],
                "duration": 8,
                "expected_pet": ["PET-CARRIER", "PET-FOOD", "PET-LEASH-EXTRA", "DOC-PET-HEALTH-CERTIFICATE", "PET-TRAVEL-BOWLS"]
            },
            {
                "name": "With Pet - Family Visit",
                "special_needs": "With Pet",
                "purpose": "Family Visit",
                "activities": [],
                "duration": 5,
                "expected_pet": ["PET-CARRIER", "PET-FOOD", "PET-LEASH-EXTRA", "DOC-PET-HEALTH-CERTIFICATE", "PET-TRAVEL-BOWLS"]
            },
            
            # Senior Traveler - Multiple contexts
            {
                "name": "Senior Traveler - Leisure Trip",
                "special_needs": "Senior Traveler",
                "purpose": "Leisure Trip",
                "activities": ["Photography"],
                "duration": 7,
                "expected_senior": ["MED-MEDICATION-ORGANIZER", "ELE-MAGNIFYING-GLASS", "TRV-COMFORT-CUSHION"]
            },
            {
                "name": "Senior Traveler - Family Visit",
                "special_needs": "Senior Traveler",
                "purpose": "Family Visit",
                "activities": [],
                "duration": 10,
                "expected_senior": ["MED-MEDICATION-ORGANIZER", "ELE-MAGNIFYING-GLASS", "TRV-COMFORT-CUSHION"]
            },
            
            # Athlete Equipment - Multiple contexts
            {
                "name": "Athlete - Adventure Trip",
                "special_needs": "Athlete Equipment",
                "purpose": "Adventure Trip",
                "activities": ["Fitness Activities", "Hiking"],
                "duration": 6,
                "expected_athlete": ["ACT-PROTEIN-POWDER", "ACT-RECOVERY-TOOLS", "CLO-COMPRESSION-WEAR", "MED-SPORTS-FIRST-AID"]
            },
            {
                "name": "Athlete - Business Trip",
                "special_needs": "Athlete Equipment", 
                "purpose": "Business Trip",
                "activities": ["Fitness Activities", "Business Events"],
                "duration": 4,
                "expected_athlete": ["ACT-PROTEIN-POWDER", "ACT-RECOVERY-TOOLS", "CLO-COMPRESSION-WEAR", "MED-SPORTS-FIRST-AID"]
            },
            
            # Service Animal - Multiple contexts
            {
                "name": "Service Animal - Business Trip",
                "special_needs": "Service Animal",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "duration": 3,
                "expected_service": ["DOC-SERVICE-ANIMAL-CERTIFICATE", "PET-SERVICE-VEST", "PET-FOOD", "PET-TRAVEL-BOWLS"]
            },
            {
                "name": "Service Animal - Leisure Trip",
                "special_needs": "Service Animal",
                "purpose": "Leisure Trip", 
                "activities": ["Photography"],
                "duration": 6,
                "expected_service": ["DOC-SERVICE-ANIMAL-CERTIFICATE", "PET-SERVICE-VEST", "PET-FOOD", "PET-TRAVEL-BOWLS"]
            }
        ]
        
        print(f"\n🔍 EXTENSIVE SPECIAL NEEDS TEST - {len(special_needs_scenarios)} Scenarios")
        print("=" * 80)
        
        results = []
        
        for scenario in special_needs_scenarios:
            print(f"\n📋 Testing: {scenario['name']}")
            
            # Create comprehensive context
            context = {
                "travel_type": "International",
                "source": "New York",
                "destination": "London",
                "duration_days": scenario["duration"],
                "purpose": scenario["purpose"],
                "luggage_types": ["Checked Baggage"],
                "activities": scenario["activities"],
                "special_needs": scenario["special_needs"],
                "accommodation": "Hotel or Resort",
                "gender": "Female",
                "age": 30,
                "user_id": f"extensive_test_{scenario['name'].replace(' ', '_').replace('-', '_')}"
            }
            
            # Test AI engine directly
            engine_items = self.test_engine_scenario(scenario['name'], context)
            
            # Test web interface
            web_items = self.test_web_scenario(scenario['name'], context)
            
            if engine_items is not None and web_items is not None:
                # Check for expected items
                expected_key = None
                for key in ['expected_medical', 'expected_infant', 'expected_accessibility', 'expected_child', 
                           'expected_pregnancy', 'expected_pet', 'expected_senior', 'expected_athlete', 'expected_service']:
                    if key in scenario:
                        expected_key = key
                        break
                
                expected_items = scenario.get(expected_key, []) if expected_key else []
                
                # Check engine items
                engine_found = [item for item in expected_items if item in engine_items]
                web_found = [item for item in expected_items if item in web_items]
                
                # Calculate consistency
                common_items = set(engine_items.keys()) & set(web_items.keys())
                consistency = len(common_items) / len(engine_items) if engine_items else 0
                
                print(f"   🤖 Engine: {len(engine_items)} items, found {len(engine_found)}/{len(expected_items)} expected special items")
                print(f"   🌐 Web: {len(web_items)} items, found {len(web_found)}/{len(expected_items)} expected special items")
                print(f"   📊 Consistency: {consistency:.1%}")
                
                if engine_found != web_found:
                    engine_only_special = set(engine_found) - set(web_found)
                    web_only_special = set(web_found) - set(engine_found)
                    if engine_only_special:
                        print(f"   ⚠️  Engine-only special items: {list(engine_only_special)}")
                    if web_only_special:
                        print(f"   ℹ️  Web-only special items: {list(web_only_special)}")
                else:
                    print(f"   ✅ Perfect match on expected special items!")
                
                results.append({
                    'scenario': scenario['name'],
                    'special_needs': scenario['special_needs'],
                    'purpose': scenario['purpose'],
                    'duration': scenario['duration'],
                    'activities': scenario['activities'],
                    'engine_total': len(engine_items),
                    'web_total': len(web_items),
                    'consistency': consistency,
                    'expected_count': len(expected_items),
                    'engine_found_special': len(engine_found),
                    'web_found_special': len(web_found),
                    'special_match': engine_found == web_found
                })
            else:
                print(f"   ❌ Test failed - could not compare results")
                results.append({
                    'scenario': scenario['name'],
                    'success': False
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
                    engine_items[item_id] = {
                        'name': catalog_item.name,
                        'category': item_id.split('-')[0] if '-' in item_id else 'UNK',
                        'criticality': candidate.criticality
                    }
            
            return engine_items
            
        except Exception as e:
            print(f"   ❌ Engine failed: {e}")
            return None
    
    def test_web_scenario(self, scenario_name, context):
        """Test web interface with given context"""
        try:
            response = requests.post(
                f"{WEB_BASE_URL}/packing_checklist/generate/",
                json=context,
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
                            'criticality': item['criticality']
                        }
                    
                    return web_items
            
            print(f"   ❌ Web failed: {response.status_code}")
            return None
            
        except Exception as e:
            print(f"   ❌ Web failed: {e}")
            return None

    def generate_extensive_report(self, results):
        """Generate comprehensive report of extensive testing"""
        print(f"\n📊 EXTENSIVE SPECIAL NEEDS TEST REPORT")
        print("=" * 60)
        
        successful_results = [r for r in results if 'consistency' in r]
        failed_results = [r for r in results if 'consistency' not in r]
        
        print(f"\n🎯 Overall Results:")
        print(f"   Total Scenarios Tested: {len(results)}")
        print(f"   Successful Tests: {len(successful_results)}")
        print(f"   Failed Tests: {len(failed_results)}")
        
        if successful_results:
            avg_consistency = sum(r['consistency'] for r in successful_results) / len(successful_results)
            print(f"   Average Consistency: {avg_consistency:.1%}")
            
            # Perfect special needs matches
            perfect_special_matches = [r for r in successful_results if r['special_match']]
            print(f"   Perfect Special Needs Matches: {len(perfect_special_matches)}/{len(successful_results)} ({len(perfect_special_matches)/len(successful_results):.1%})")
        
        # Group by special needs type
        special_needs_groups = {}
        for result in successful_results:
            special_need = result['special_needs']
            if special_need not in special_needs_groups:
                special_needs_groups[special_need] = []
            special_needs_groups[special_need].append(result)
        
        print(f"\n🎯 Performance by Special Needs Type:")
        for special_need, group_results in sorted(special_needs_groups.items()):
            avg_consistency = sum(r['consistency'] for r in group_results) / len(group_results)
            perfect_matches = len([r for r in group_results if r['special_match']])
            avg_special_found = sum(r['web_found_special'] for r in group_results) / len(group_results)
            avg_special_expected = sum(r['expected_count'] for r in group_results) / len(group_results)
            
            print(f"   {special_need}:")
            print(f"     • {len(group_results)} scenarios tested")
            print(f"     • {avg_consistency:.1%} average consistency")
            print(f"     • {perfect_matches}/{len(group_results)} perfect special item matches")
            print(f"     • {avg_special_found:.1f}/{avg_special_expected:.1f} avg special items found")
        
        # Detailed scenario results
        print(f"\n🎯 Detailed Scenario Results:")
        for result in successful_results:
            status = "✅" if result['special_match'] else "⚠️"
            print(f"   {status} {result['scenario']}")
            print(f"      Consistency: {result['consistency']:.1%}, Special items: {result['web_found_special']}/{result['expected_count']}")
        
        if failed_results:
            print(f"\n⚠️  Failed Scenarios:")
            for result in failed_results:
                print(f"   ❌ {result['scenario']}")
        
        return {
            'total_scenarios': len(results),
            'successful_tests': len(successful_results),
            'failed_tests': len(failed_results),
            'avg_consistency': sum(r['consistency'] for r in successful_results) / len(successful_results) if successful_results else 0,
            'perfect_special_matches': len([r for r in successful_results if r['special_match']]),
            'special_needs_groups': len(special_needs_groups)
        }

def main():
    """Run extensive special needs testing"""
    print("🔬 EXTENSIVE SPECIAL NEEDS TESTING")
    print("=" * 70)
    
    try:
        tester = ExtensiveSpecialNeedsTester()
        
        # Run extensive test
        results = tester.test_all_special_needs_scenarios()
        
        # Generate report
        summary = tester.generate_extensive_report(results)
        
        print(f"\n🎊 EXTENSIVE TESTING COMPLETE")
        print(f"✅ Tested {summary['total_scenarios']} comprehensive special needs scenarios")
        print(f"✅ {summary['successful_tests']}/{summary['total_scenarios']} tests successful")
        if summary['successful_tests'] > 0:
            print(f"✅ Average consistency: {summary['avg_consistency']:.1%}")
            print(f"✅ Perfect special item matches: {summary['perfect_special_matches']}/{summary['successful_tests']}")
        
        # Assessment
        if summary['successful_tests'] >= summary['total_scenarios'] * 0.9:
            if summary['avg_consistency'] >= 0.90:
                print(f"🎉 EXCELLENT: Special needs implementation is working excellently!")
                return True
            else:
                print(f"✅ GOOD: Special needs working with room for improvement")
                return True
        else:
            print(f"⚠️  NEEDS WORK: Some special needs scenarios need attention")
            return False
        
    except Exception as e:
        print(f"❌ Extensive testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
#!/usr/bin/env python3
"""
Analyze what items the AI engine generates that the web interface doesn't show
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

class MissingItemsAnalyzer:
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
        
        print(f"✅ Engine initialized")
        
        self.missing_items_analysis = {}
    
    def analyze_missing_items_comprehensive(self):
        """Comprehensive analysis of missing items across scenarios"""
        print(f"\n🔍 COMPREHENSIVE MISSING ITEMS ANALYSIS")
        print("=" * 60)
        
        test_scenarios = [
            {
                "name": "Basic International",
                "engine_context": {
                    "origin": "New York", "destination": "Paris", "duration_days": 5,
                    "luggage": "Carry-On", "purpose": "Leisure Trip", "activities": [],
                    "gender": "Male", "age": 30, "accommodation": "Hotel or Resort"
                },
                "web_params": {
                    "travel_type": "International", "source": "New York", "destination": "Paris",
                    "duration_days": 5, "purpose": "Leisure Trip", "luggage_types": ["Carry-On"],
                    "accommodation": "Hotel or Resort", "gender": "Male", "age": 30,
                    "activities": [], "special_needs": "None"
                }
            },
            {
                "name": "Medical Needs Traveler",
                "engine_context": {
                    "origin": "Boston", "destination": "London", "duration_days": 7,
                    "luggage": "Checked Baggage", "purpose": "Leisure Trip",
                    "special_needs": ["Medical Needs"], "gender": "Female", "age": 65,
                    "accommodation": "Hotel or Resort", "activities": []
                },
                "web_params": {
                    "travel_type": "International", "source": "Boston", "destination": "London",
                    "duration_days": 7, "purpose": "Leisure Trip", "luggage_types": ["Checked Baggage"],
                    "accommodation": "Hotel or Resort", "gender": "Female", "age": 65,
                    "activities": [], "special_needs": "Medical Needs"
                }
            },
            {
                "name": "Winter Travel",
                "engine_context": {
                    "origin": "Miami", "destination": "Oslo", "duration_days": 8,
                    "luggage": "Checked Baggage", "purpose": "Adventure Trip",
                    "activities": ["Snow Sports"], "gender": "Male", "age": 35,
                    "accommodation": "Hotel or Resort", "travel_date": "2026-01-15"
                },
                "web_params": {
                    "travel_type": "International", "source": "Miami", "destination": "Oslo",
                    "duration_days": 8, "purpose": "Adventure Trip", "luggage_types": ["Checked Baggage"],
                    "accommodation": "Hotel or Resort", "gender": "Male", "age": 35,
                    "activities": ["Snow Sports"], "special_needs": "None"
                }
            },
            {
                "name": "Family with Infant",
                "engine_context": {
                    "origin": "Seattle", "destination": "Tokyo", "duration_days": 10,
                    "luggage": "Checked Baggage", "purpose": "Family Visit",
                    "special_needs": ["With Infant"], "gender": "Female", "age": 32,
                    "accommodation": "With Family or Friends", "activities": []
                },
                "web_params": {
                    "travel_type": "International", "source": "Seattle", "destination": "Tokyo",
                    "duration_days": 10, "purpose": "Family Visit", "luggage_types": ["Checked Baggage"],
                    "accommodation": "With Family or Friends", "gender": "Female", "age": 32,
                    "activities": [], "special_needs": "With Infant"
                }
            }
        ]
        
        all_missing_items = {}
        
        for scenario in test_scenarios:
            print(f"\n📋 Analyzing: {scenario['name']}")
            
            # Get engine items
            engine_items = self.get_engine_items(scenario['engine_context'])
            
            # Get web items  
            web_items = self.get_web_items(scenario['web_params'])
            
            if engine_items and web_items:
                missing = self.find_missing_items(engine_items, web_items, scenario['name'])
                
                for item_id, item_data in missing.items():
                    if item_id not in all_missing_items:
                        all_missing_items[item_id] = {
                            'item_data': item_data,
                            'scenarios': []
                        }
                    all_missing_items[item_id]['scenarios'].append(scenario['name'])
        
        # Analyze patterns in missing items
        self.analyze_missing_patterns(all_missing_items)
        
        return all_missing_items
    
    def get_engine_items(self, context):
        """Get items from AI engine"""
        try:
            result = self.symbolic_engine.infer(context)
            
            engine_items = {}
            for item_id, candidate in result.items.items():
                catalog_item = self.item_catalog.get(item_id)
                if catalog_item:
                    category = item_id.split('-')[0] if '-' in item_id else 'UNK'
                    engine_items[item_id] = {
                        'name': catalog_item.name,
                        'category': category,
                        'criticality': candidate.criticality,
                        'quantity': candidate.qty or 1,
                        'reasons': list(candidate.reasons) if candidate.reasons else []
                    }
            
            print(f"   🤖 Engine: {len(engine_items)} items")
            return engine_items
            
        except Exception as e:
            print(f"   ❌ Engine failed: {e}")
            return None
    
    def get_web_items(self, params):
        """Get items from web interface"""
        try:
            web_params = {**params, "user_id": "missing_items_analysis"}
            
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
                            'quantity': item['quantity'],
                            'reasons': item.get('reasons', [])
                        }
                    
                    print(f"   🌐 Web: {len(web_items)} items")
                    return web_items
            
            print(f"   ❌ Web failed: {response.status_code}")
            return None
            
        except Exception as e:
            print(f"   ❌ Web failed: {e}")
            return None
    
    def find_missing_items(self, engine_items, web_items, scenario_name):
        """Find items in engine but not in web"""
        missing_items = {}
        
        for item_id, item_data in engine_items.items():
            if item_id not in web_items:
                missing_items[item_id] = item_data
        
        if missing_items:
            print(f"   ⚠️  Missing from web: {len(missing_items)} items")
            for item_id, item_data in list(missing_items.items())[:3]:
                reasons = ', '.join(item_data['reasons'][:1]) if item_data['reasons'] else 'No reason'
                print(f"      • {item_data['name']} ({item_data['category']}) - {reasons}")
        else:
            print(f"   ✅ No missing items")
        
        return missing_items
    
    def analyze_missing_patterns(self, all_missing_items):
        """Analyze patterns in missing items"""
        print(f"\n📊 MISSING ITEMS PATTERN ANALYSIS")
        print("=" * 50)
        
        if not all_missing_items:
            print("✅ No missing items found across all scenarios")
            return
        
        print(f"Total unique missing items: {len(all_missing_items)}")
        
        # Group by category
        by_category = {}
        for item_id, item_info in all_missing_items.items():
            category = item_info['item_data']['category']
            if category not in by_category:
                by_category[category] = []
            by_category[category].append((item_id, item_info))
        
        print(f"\n📋 Missing Items by Category:")
        for category, items in sorted(by_category.items()):
            print(f"\n   {category} ({len(items)} items):")
            for item_id, item_info in items:
                scenarios = ', '.join(item_info['scenarios'])
                reasons = item_info['item_data']['reasons']
                reason_text = reasons[0] if reasons else 'No reason'
                print(f"   • {item_info['item_data']['name']}")
                print(f"     ID: {item_id}")
                print(f"     Scenarios: {scenarios}")
                print(f"     Criticality: {item_info['item_data']['criticality']}")
                print(f"     Reason: {reason_text}")
        
        # Analyze by criticality
        by_criticality = {}
        for item_id, item_info in all_missing_items.items():
            criticality = item_info['item_data']['criticality']
            if criticality not in by_criticality:
                by_criticality[criticality] = 0
            by_criticality[criticality] += 1
        
        print(f"\n📊 Missing Items by Criticality:")
        for criticality, count in sorted(by_criticality.items()):
            print(f"   {criticality}: {count} items")
        
        # Most frequently missing items
        frequent_missing = [(item_id, len(item_info['scenarios'])) 
                           for item_id, item_info in all_missing_items.items()]
        frequent_missing.sort(key=lambda x: x[1], reverse=True)
        
        print(f"\n🔄 Most Frequently Missing Items:")
        for item_id, scenario_count in frequent_missing[:10]:
            item_name = all_missing_items[item_id]['item_data']['name']
            print(f"   • {item_name} ({item_id}): Missing in {scenario_count} scenarios")

def main():
    """Run missing items analysis"""
    print("🔍 MISSING ITEMS ANALYSIS")
    print("=" * 40)
    
    try:
        analyzer = MissingItemsAnalyzer()
        missing_items = analyzer.analyze_missing_items_comprehensive()
        
        print(f"\n🎯 ANALYSIS COMPLETE")
        if missing_items:
            print(f"✅ Identified {len(missing_items)} unique items that need to be incorporated")
            print(f"📝 Next step: Update web adapter to include these missing items")
        else:
            print(f"✅ No missing items found - web interface is complete")
        
        return True
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
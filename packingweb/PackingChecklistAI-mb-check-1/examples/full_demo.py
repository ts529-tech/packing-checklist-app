"""
Full Demo: Packing Checklist Seed Generator

Demonstrates the complete system with 8 diverse travel scenarios:
1. Business trip to Tokyo (winter)
2. Beach vacation to Bangkok (summer)
3. Hiking trip to Oslo (spring)
4. Weekend domestic trip
5. Family trip with children to Cancún
6. Medical special needs trip to Paris
7. Overnight business trip
8. Wildlife adventure in Sydney

Tests all 189 enabled rules across all families:
- Essentials (travel, clothing, personal care)
- Safety (documents, medical, special needs)
- Regulatory (TSA, compliance)
- Contextual (weather, activities, duration, destination)
- Preferences (comfort items)
- Dependencies (electronics bundles)
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

def print_results(scenario_name: str, context: dict, output, catalog):
    """Print test results for a scenario"""
    print_section(f"SCENARIO: {scenario_name}")

    print(f"\nInput Context:")
    for key, value in context.items():
        print(f"  {key}: {value}")

    print(f"\nRules Activated: {len(output.rule_activations)}")
    print(f"Items Recommended: {len(output.items)}")
    print(f"Tasks Generated: {len(output.tasks)}")

    # Group items by criticality
    mandatory = [item for item in output.items.values() if item.criticality == "mandatory"]
    recommended = [item for item in output.items.values() if item.criticality == "recommended"]
    optional = [item for item in output.items.values() if item.criticality == "optional"]

    # Sort each group by confidence, then item_id
    mandatory.sort(key=lambda x: (-x.confidence, x.item_id))
    recommended.sort(key=lambda x: (-x.confidence, x.item_id))
    optional.sort(key=lambda x: (-x.confidence, x.item_id))

    # Display MANDATORY items
    if mandatory:
        print(f"\n🔴🧳 MANDATORY Items ({len(mandatory)}):")
        for i, item in enumerate(mandatory, 1):
            reason = item.reasons[0] if item.reasons else "No reason provided"
            # Get item name from catalog
            item_name = catalog.get(item.item_id).name if catalog.get(item.item_id) else item.item_id
            print(f"  {i:2d}. {item_name:30s} | Confidence: {item.confidence:.2f}")
            print(f"      → {reason}")

    # Display RECOMMENDED items
    if recommended:
        print(f"\n🟡🧳 RECOMMENDED Items ({len(recommended)}):")
        for i, item in enumerate(recommended, 1):
            reason = item.reasons[0] if item.reasons else "No reason provided"
            # Get item name from catalog
            item_name = catalog.get(item.item_id).name if catalog.get(item.item_id) else item.item_id
            print(f"  {i:2d}. {item_name:30s} | Confidence: {item.confidence:.2f}")
            print(f"      → {reason}")

    # Display OPTIONAL items
    if optional:
        print(f"\n🟢🧳 OPTIONAL Items ({len(optional)}):")
        for i, item in enumerate(optional, 1):
            reason = item.reasons[0] if item.reasons else "No reason provided"
            # Get item name from catalog
            item_name = catalog.get(item.item_id).name if catalog.get(item.item_id) else item.item_id
            print(f"  {i:2d}. {item_name:30s} | Confidence: {item.confidence:.2f}")
            print(f"      → {reason}")

    # Group tasks by urgency
    urgent_tasks = [t for t in output.tasks.values() if t.urgency == "urgent"]
    soon_tasks = [t for t in output.tasks.values() if t.urgency == "soon"]
    normal_tasks = [t for t in output.tasks.values() if t.urgency == "normal"]

    # Display URGENT tasks
    if urgent_tasks:
        print(f"\n🔴📋 URGENT Tasks ({len(urgent_tasks)}):")
        for i, task in enumerate(urgent_tasks, 1):
            print(f"  {i:2d}. {task.title}")
            print(f"      → {task.details}")

    # Display SOON tasks
    if soon_tasks:
        print(f"\n🟡📋 SOON Tasks ({len(soon_tasks)}):")
        for i, task in enumerate(soon_tasks, 1):
            print(f"  {i:2d}. {task.title}")
            print(f"      → {task.details}")

    # Display NORMAL tasks
    if normal_tasks:
        print(f"\n🟢📋 NORMAL Tasks ({len(normal_tasks)}):")
        for i, task in enumerate(normal_tasks, 1):
            print(f"  {i:2d}. {task.title}")
            print(f"      → {task.details}")

    print(f"\nRule Families Activated:")
    families = {}
    for rule_id in output.rule_activations.keys():
        # Extract family from rule ID (format: rule.family.name.version)
        parts = rule_id.split('.')
        if len(parts) >= 3:
            family = parts[1]
            families[family] = families.get(family, 0) + 1

    for family, count in sorted(families.items(), key=lambda x: -x[1]):
        print(f"  {family:30s}: {count} rules")

    print(f"\nDerived Properties:")
    for key, value in output.derived.items():
        if isinstance(value, bool):
            print(f"  {key:30s}: {'✓' if value else '✗'}")
        else:
            print(f"  {key:30s}: {value}")

def run_full_demo():
    """Run full demo with 8 diverse travel scenarios"""

    print_section("LOADING DATA")

    # Load catalog
    catalog_path = Path(__file__).parent.parent / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    print(f"✓ Loaded {len(catalog.items)} items from catalog")

    # Load task catalog
    task_catalog_path = Path(__file__).parent.parent / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(task_catalog_path)
    print(f"✓ Loaded {len(task_catalog.tasks)} tasks from task catalog")

    # Load rules from catalogs
    rules_dir = Path(__file__).parent.parent / "data" / "rules"
    compiler = RuleCompiler(task_catalog=task_catalog)
    rules = compiler.load_rules_from_catalogs(str(rules_dir))
    print(f"✓ Loaded {len(rules)} rules from rule catalogs")

    # Create engine
    engine = SymbolicEngine(catalog, rules)
    print(f"✓ Created inference engine")

    # Test scenarios - NEW INPUT FORMAT
    scenarios = [
        {
            "name": "Business Trip to Tokyo (Winter)",
            "context": {
                "origin": "New York",
                "destination": "Tokyo",
                "travel_date": "2026-02-15",  # Winter
                "duration_days": 5,
                "luggage": "Carry-On",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "gender": "Male",
                "age": 35,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Beach Vacation to Bangkok (Summer)",
            "context": {
                "origin": "Los Angeles",
                "destination": "Bangkok",
                "travel_date": "2026-07-20",  # Summer
                "duration_days": 10,
                "luggage": "Checked Baggage",
                "purpose": "Leisure Trip",
                "activities": ["Water Sports"],
                "gender": "Female",
                "age": 28,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Hiking Trip to Oslo (Spring)",
            "context": {
                "origin": "Boston",
                "destination": "Oslo",
                "travel_date": "2026-05-10",  # Spring
                "duration_days": 7,
                "luggage": "Carry-On",
                "purpose": "Adventure Trip",
                "activities": ["Hiking", "Photography", "Wildlife & Nature"],
                "gender": "Male",
                "age": 42,
                "accommodation": "Short-Term Rental"
            }
        },
        {
            "name": "Weekend Domestic Trip (Carry-on)",
            "context": {
                "origin": "New York",
                "destination": "Miami",
                "travel_date": "2026-06-15",  # Summer
                "duration_days": 3,
                "luggage": "Carry-On",
                "purpose": "Leisure Trip",
                "activities": ["Water Sports"],
                "gender": "Female",
                "age": 25,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Family Trip with Children to Cancun",
            "context": {
                "origin": "Chicago",
                "destination": "Cancún",
                "travel_date": "2026-08-05",  # Summer
                "duration_days": 8,
                "luggage": "Checked Baggage",
                "purpose": "Family Visit",
                "special_needs": ["With Child"],
                "activities": ["Water Sports"],
                "gender": "Female",
                "age": 38,
                "accommodation": "With Family or Friends"
            }
        },
        {
            "name": "Medical Special Needs - Long International Trip",
            "context": {
                "origin": "San Francisco",
                "destination": "Paris",
                "travel_date": "2026-09-20",  # Fall
                "duration_days": 14,
                "luggage": "Checked Baggage",
                "purpose": "Leisure Trip",
                "special_needs": ["Medical Needs", "Senior Citizen"],
                "activities": [],
                "gender": "Male",
                "age": 68,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Overnight Business Trip",
            "context": {
                "origin": "Boston",
                "destination": "New York",
                "travel_date": "2026-10-12",  # Fall
                "duration_days": 1,
                "luggage": "Personal Item",
                "purpose": "Business Trip",
                "activities": ["Business Events"],
                "gender": "Male",
                "age": 45,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Wildlife Adventure in Sydney",
            "context": {
                "origin": "Denver",
                "destination": "Sydney",
                "travel_date": "2026-11-10",  # Spring in Southern Hemisphere
                "duration_days": 12,
                "luggage": "Checked Baggage",
                "purpose": "Adventure Trip",
                "activities": ["Wildlife & Nature", "Photography", "Hiking"],
                "gender": "Female",
                "age": 31,
                "accommodation": "Hotel or Resort"
            }
        }
    ]

    # Run each scenario
    results_summary = []
    for scenario in scenarios:
        output = engine.infer(scenario["context"])
        print_results(scenario["name"], scenario["context"], output, catalog)

        results_summary.append({
            "name": scenario["name"],
            "rules_activated": len(output.rule_activations),
            "items": len(output.items),
            "tasks": len(output.tasks)
        })

    # Print summary
    print_section("TEST SUMMARY")
    print(f"\nTotal Scenarios Tested: {len(scenarios)}")
    print(f"\nResults by Scenario:")
    print(f"{'Scenario':<50s} | Rules | Items | Tasks")
    print("-" * 80)
    for result in results_summary:
        print(f"{result['name']:<50s} | {result['rules_activated']:5d} | "
              f"{result['items']:5d} | {result['tasks']:5d}")

    # Calculate averages
    avg_rules = sum(r["rules_activated"] for r in results_summary) / len(results_summary)
    avg_items = sum(r["items"] for r in results_summary) / len(results_summary)
    avg_tasks = sum(r["tasks"] for r in results_summary) / len(results_summary)

    print("-" * 80)
    print(f"{'AVERAGE':<50s} | {avg_rules:5.1f} | {avg_items:5.1f} | {avg_tasks:5.1f}")

    print(f"\n✓ All scenarios completed successfully!")
    print(f"✓ System working with {len(catalog.items)} items and {len(rules)} rules")

if __name__ == "__main__":
    run_full_demo()

"""
Enhanced demo showing hierarchical item display with bundles expanded.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine
from core.display import HierarchicalDisplay


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def run_hierarchical_demo():
    """Run demo with hierarchical item display"""

    print_section("LOADING DATA")

    # Load catalog
    catalog_path = Path(__file__).parent.parent / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    print(f"✓ Loaded {len(catalog.items)} items from catalog")

    # Load task catalog
    task_catalog_path = Path(__file__).parent.parent / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(str(task_catalog_path))
    print(f"✓ Loaded {len(task_catalog.tasks)} tasks from task catalog")

    # Load rules
    rules_dir = Path(__file__).parent.parent / "data" / "rules"
    compiler = RuleCompiler(task_catalog=task_catalog)
    rules = compiler.load_rules_from_directory(str(rules_dir))
    print(f"✓ Loaded {len(rules)} rules")

    # Create engine
    engine = SymbolicEngine(catalog, rules)
    print(f"✓ Created inference engine")

    # Create hierarchical display helper
    display = HierarchicalDisplay(catalog)

    # Test scenario: Iceland photography trip
    print_section("SCENARIO: Photography Trip to Iceland (5 days, Cold Weather)")

    context = {
        "travelType": "International",
        "destination": "Iceland",
        "temperature_f": 42,
        "duration_days": 5,
        "luggage": "Carry-on",
        "purpose": "Leisure",
        "activities": ["photography", "sightseeing", "hiking"]
    }

    print("\nContext:")
    for key, value in context.items():
        print(f"  {key}: {value}")

    # Run inference
    output = engine.infer(context)

    # Display results hierarchically
    display.print_hierarchical_items(output.items, "RECOMMENDED ITEMS (HIERARCHICAL)")

    # Also show summary statistics
    print_section("STATISTICS")

    # Count groups vs standalone
    groups = {}
    standalone = []

    hierarchy = display.build_hierarchy(output.items)

    for item_id in output.items.keys():
        item = catalog.get(item_id)
        if item:
            display_group = getattr(item, 'display_group', None)
            if display_group:
                if display_group not in groups:
                    groups[display_group] = []
                groups[display_group].append(item_id)
            else:
                standalone.append(item_id)

    print(f"\nTotal Items: {len(output.items)}")
    print(f"  Grouped: {sum(len(items) for items in groups.values())}")
    print(f"  Standalone: {len(standalone)}")

    if groups:
        print(f"\nGroups:")
        for group_name, item_ids in groups.items():
            group_display_name = group_name.replace('_', ' ').title()
            print(f"  • {group_display_name} → {len(item_ids)} items")

    print(f"\nRequiredness:")
    req_counts = {'mandatory': 0, 'recommended': 0, 'optional': 0}
    for candidate in output.items.values():
        req_counts[candidate.requiredness] += 1

    for level, count in req_counts.items():
        print(f"  {level.capitalize()}: {count}")

    print(f"\nRules Activated: {len(output.rule_activations)}")
    print(f"Tasks Generated: {len(output.tasks)}")

    # Show top urgent tasks
    print_section("URGENT TASKS (TOP 5)")
    urgent_tasks = [t for t in output.tasks.values() if t.urgency == "urgent"]
    for i, task in enumerate(urgent_tasks[:5], 1):
        print(f"{i}. {task.title}")
        print(f"   → {task.details}")

    print(f"\n... and {len(urgent_tasks) - 5} more urgent tasks" if len(urgent_tasks) > 5 else "")


if __name__ == "__main__":
    run_hierarchical_demo()

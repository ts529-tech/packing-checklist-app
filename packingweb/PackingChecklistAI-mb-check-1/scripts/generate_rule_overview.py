#!/usr/bin/env python3
"""
Generate a simple, human-readable index of all rules.
Format: "When X, pack Y" and "When X, do Y"
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List

def simplify_condition(when_def) -> str:
    """Convert condition to simple human-readable text."""
    if not when_def:
        return "on any trip"

    def process_condition(cond, conjunction="and") -> List[str]:
        """Recursively process conditions."""
        conditions = []

        if isinstance(cond, list):
            for subcond in cond:
                conditions.extend(process_condition(subcond))
            return conditions

        if isinstance(cond, dict):
            # Handle logical operators
            if 'all' in cond:
                parts = []
                for subcond in cond['all']:
                    parts.extend(process_condition(subcond, "and"))
                return parts

            if 'any' in cond:
                parts = []
                for subcond in cond['any']:
                    parts.extend(process_condition(subcond, "or"))
                return [" OR ".join(parts)] if len(parts) > 1 else parts

            # Handle field conditions
            if 'field' in cond:
                field = cond['field'].replace('context.', '')
                operator = cond.get('operator', '==')
                value = cond.get('value', '')

                # Special handling for contains_fact
                if operator == 'contains_fact':
                    pred = value.get('predicate', '')
                    args = value.get('args', [])

                    # Simplify fact predicates
                    if pred == 'has_special_need':
                        return [f"traveling with {args[0].lower()} needs"]
                    elif pred == 'has_liquids':
                        return ["packing liquids"]
                    elif pred == 'selected':
                        return [f"packing {args[0]}"]
                    else:
                        return [f"{pred}"]

                # Simplify field conditions
                field_map = {
                    'travelType': 'traveling',
                    'duration_days': 'trip is',
                    'luggage': 'using',
                    'purpose': 'trip purpose is',
                    'activities': 'doing',
                    'specialNeeds': 'special need is',
                    'gender': 'traveler is',
                    'age': 'traveler age is',
                    'temperature_f': 'temperature is',
                    'temp_category': 'weather is',
                    'climate_zone': 'climate is',
                    'accommodation': 'staying at'
                }

                simple_field = field_map.get(field, field)

                # Simplify operators and values
                if operator == '==':
                    return [f"{simple_field} {value}"]
                elif operator == 'in':
                    if isinstance(value, list):
                        if len(value) == 1:
                            return [f"{simple_field} {value[0]}"]
                        else:
                            return [f"{simple_field} {' or '.join(map(str, value))}"]
                    return [f"{simple_field} {value}"]
                elif operator == '>=':
                    if 'days' in field:
                        return [f"trip is {value}+ days"]
                    elif 'age' in field:
                        return [f"age {value}+"]
                    else:
                        return [f"{simple_field} ≥ {value}"]
                elif operator == '<=':
                    if 'days' in field:
                        return [f"trip is ≤{value} days"]
                    else:
                        return [f"{simple_field} ≤ {value}"]
                elif operator == '>':
                    return [f"{simple_field} > {value}"]
                elif operator == '<':
                    return [f"{simple_field} < {value}"]
                elif operator == 'intersects':
                    if isinstance(value, list):
                        return [f"doing {' or '.join(value)}"]
                    return [f"{simple_field} includes {value}"]
                elif operator == 'contains':
                    return [f"{simple_field} available"]
                else:
                    return [f"{simple_field} {operator} {value}"]

        return [str(cond)]

    parts = process_condition(when_def)

    if not parts:
        return "on any trip"

    # Join parts
    result = ", ".join(parts)

    # Clean up
    result = result.replace("traveling International", "traveling internationally")
    result = result.replace("traveling Domestic", "on domestic trips")
    result = result.replace("using Carry-on", "using carry-on")
    result = result.replace("using Checked", "using checked baggage")
    result = result.replace("trip purpose is Business", "on business trips")
    result = result.replace("trip purpose is Leisure", "on leisure trips")

    return result

def get_item_name(item_id: str) -> str:
    """Get friendly name for common items."""
    names = {
        'DOC-PASSPORT': 'passport',
        'DOC-ID': 'government ID',
        'DOC-VISA': 'visa',
        'MED-RX': 'prescription medications',
        'PER-TOOTHBRUSH': 'toothbrush',
        'PER-TOOTHPASTE': 'toothpaste',
        'CLO-UNDERWEAR': 'underwear',
        'CLO-SOCKS': 'socks',
        'TRV-LUGGAGE': 'luggage/suitcase',
        'ELE-PHONE': 'phone',
        'TRV-TSA-QUART-BAG': 'TSA quart bag',
    }

    # If not in map, convert ID to readable format
    if item_id in names:
        return names[item_id]

    # Convert like "CLO-DRESS-SHIRT" -> "dress shirt"
    parts = item_id.split('-')[1:]  # Skip category prefix
    return ' '.join(parts).lower().replace('_', ' ')

def get_task_summary(task_id: str) -> str:
    """Get simple summary for tasks."""
    summaries = {
        'task.tsa_3_1_1': 'follow TSA 3-1-1 liquids rule',
        'task.verify_prescriptions': 'verify prescription medications',
        'task.check_vaccination_requirements': 'check vaccination requirements',
        'task.pack_quart_bag': 'pack liquids in TSA quart bag',
        'task.tsa_sharp_objects_warning': 'remember no sharp objects in carry-on',
    }

    if task_id in summaries:
        return summaries[task_id]

    # Convert task ID to readable format
    task_name = task_id.replace('task.', '').replace('_', ' ')
    return task_name

def generate_rule_overview():
    """Generate simple human-readable rules index."""

    base_dir = Path('data/rules')

    categories = [
        ('regulatory', 'REGULATORY RULES', 'TSA/FAA compliance & travel documents'),
        ('wellbeing', 'HEALTH & SAFETY RULES', 'Medical needs & accessibility'),
        ('essential', 'ESSENTIAL RULES', 'Items everyone needs'),
        ('contextual', 'TRIP-SPECIFIC RULES', 'Based on weather, destination, duration, accommodation'),
        ('activities', 'ACTIVITY RULES', 'Gear for specific activities'),
        ('traveler', 'TRAVELER RULES', 'Based on age, gender, preferences'),
        ('dependencies', 'ITEM DEPENDENCY RULES', 'Related items that go together')
    ]

    output_lines = []
    output_lines.append("=" * 100)
    output_lines.append("PACKING CHECKLIST AI - SIMPLE RULES GUIDE".center(100))
    output_lines.append("=" * 100)
    output_lines.append("")
    output_lines.append("All 192 packing rules explained in simple terms")
    output_lines.append("Format: 'When X, pack Y' for items | 'When X, do Y' for tasks")
    output_lines.append("")
    output_lines.append("=" * 100)
    output_lines.append("")

    total_rules = 0
    total_item_rules = 0
    total_task_rules = 0

    for category_name, display_name, description in categories:
        catalog_file = base_dir / f"{category_name}_catalog.yaml"

        if not catalog_file.exists():
            continue

        with open(catalog_file, 'r') as f:
            data = yaml.safe_load(f)

        rules = data.get('rules', [])
        enabled_rules = [r for r in rules if r.get('enabled', True)]

        output_lines.append("")
        output_lines.append("=" * 100)
        output_lines.append(f"{display_name}")
        output_lines.append("=" * 100)
        output_lines.append(f"{description}")
        output_lines.append(f"Rules: {len(enabled_rules)} enabled, {len(rules) - len(enabled_rules)} disabled")
        output_lines.append("=" * 100)
        output_lines.append("")

        # Sort by priority (descending)
        sorted_rules = sorted(enabled_rules, key=lambda r: r.get('priority', 0), reverse=True)

        for i, rule in enumerate(sorted_rules, 1):
            rule_id = rule.get('id', 'unknown')
            desc = rule.get('description', 'No description')
            priority = rule.get('priority', 100)

            # Get condition
            when_def = rule.get('when', {})
            condition = simplify_condition(when_def)

            # Get actions
            then_def = rule.get('then', {})
            items = then_def.get('emit_items', [])
            tasks = then_def.get('emit_tasks', [])
            facts = then_def.get('emit_facts', []) + then_def.get('add_facts', [])

            # Format output
            output_lines.append(f"{i}. {desc}")
            output_lines.append(f"   Priority: {priority} | ID: {rule_id}")
            output_lines.append("")

            # Items
            if items:
                total_item_rules += 1
                for item in items:
                    item_id = item.get('item_id', 'unknown')
                    criticality = item.get('criticality', 'recommended')
                    item_name = get_item_name(item_id)

                    crit_emoji = {
                        'mandatory': '🔴🧳',
                        'recommended': '🟡🧳',
                        'optional': '🟢🧳'
                    }.get(criticality, '🟡🧳')

                    output_lines.append(f"   {crit_emoji} When {condition}, pack {item_name} ({criticality})")

            # Tasks
            if tasks:
                total_task_rules += 1
                for task in tasks:
                    if isinstance(task, str):
                        task_summary = get_task_summary(task)
                        output_lines.append(f"   📋 When {condition}, {task_summary}")
                    elif isinstance(task, dict):
                        title = task.get('title', 'complete task')
                        output_lines.append(f"   📋 When {condition}, {title.lower()}")

            # Facts (if no items or tasks, show facts)
            if facts and not items and not tasks:
                for fact in facts:
                    pred = fact.get('predicate', 'unknown')
                    output_lines.append(f"   ℹ️  When {condition}, system notes: {pred}")

            if not items and not tasks and not facts:
                output_lines.append(f"   ℹ️  When {condition}, this rule activates")

            output_lines.append("")

        total_rules += len(enabled_rules)

    # Summary
    output_lines.append("")
    output_lines.append("=" * 100)
    output_lines.append("SUMMARY")
    output_lines.append("=" * 100)
    output_lines.append(f"Total Active Rules: {total_rules}")
    output_lines.append(f"  • {total_item_rules} rules recommend items")
    output_lines.append(f"  • {total_task_rules} rules generate tasks")
    output_lines.append(f"  • {total_rules - total_item_rules - total_task_rules} rules emit facts (for chaining)")
    output_lines.append("")
    output_lines.append("Legend:")
    output_lines.append("  🔴🧳 Mandatory Item - Critical items you must bring")
    output_lines.append("  🟡🧳 Recommended Item - Strongly suggested items")
    output_lines.append("  🟢🧳 Optional Item - Nice-to-have comfort items")
    output_lines.append("  📋 Task - Pre-trip action to complete (urgency varies)")
    output_lines.append("  ℹ️  Info - System fact for rule chaining")
    output_lines.append("")
    output_lines.append("=" * 100)

    # Write to file
    output_file = base_dir / "rule_overview.txt"
    with open(output_file, 'w') as f:
        f.write('\n'.join(output_lines))

    print(f"✅ Generated rule overview: {output_file}")
    print(f"   Total rules documented: {total_rules}")
    print(f"   File size: {output_file.stat().st_size / 1024:.1f} KB")

if __name__ == '__main__':
    generate_rule_overview()

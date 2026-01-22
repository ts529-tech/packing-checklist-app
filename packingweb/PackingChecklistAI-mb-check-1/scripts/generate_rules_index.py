#!/usr/bin/env python3
"""
Generate a human-readable index of all rules.
Creates RULES_INDEX.txt with organized rule summaries.
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List

def format_condition(when_def, indent=0) -> str:
    """Format when conditions in human-readable form."""
    if not when_def:
        return "  " * indent + "Always active"

    lines = []
    prefix = "  " * indent

    if isinstance(when_def, list):
        for i, cond in enumerate(when_def):
            if i > 0:
                lines.append(prefix + "AND")
            lines.extend(format_condition(cond, indent).split('\n'))
        return '\n'.join(lines)

    if isinstance(when_def, dict):
        if 'all' in when_def:
            for i, cond in enumerate(when_def['all']):
                if i > 0:
                    lines.append(prefix + "AND")
                lines.extend(format_condition(cond, indent).split('\n'))
            return '\n'.join(lines)

        if 'any' in when_def:
            lines.append(prefix + "(Any of:")
            for cond in when_def['any']:
                lines.extend(format_condition(cond, indent + 1).split('\n'))
            lines.append(prefix + ")")
            return '\n'.join(lines)

        if 'field' in when_def:
            field = when_def['field'].replace('context.', '')
            operator = when_def.get('operator', '==')
            value = when_def.get('value', '')

            # Special handling for contains_fact
            if operator == 'contains_fact':
                pred = value.get('predicate', '')
                args = value.get('args', [])
                return f"{prefix}When: {pred}({', '.join(map(str, args))})"

            # Format operator
            op_map = {
                '==': 'is',
                '!=': 'is not',
                '>': 'greater than',
                '>=': 'at least',
                '<': 'less than',
                '<=': 'at most',
                'in': 'in',
                'contains': 'contains'
            }
            op_str = op_map.get(operator, operator)

            return f"{prefix}When: {field} {op_str} {value}"

    return f"{prefix}Condition: {when_def}"

def format_items(items: List[Dict]) -> str:
    """Format emitted items."""
    if not items:
        return "None"

    lines = []
    for item in items:
        item_id = item.get('item_id', 'Unknown')
        criticality = item.get('criticality', 'recommended')
        lines.append(f"    • {item_id} ({criticality})")

    return '\n'.join(lines) if lines else "None"

def format_tasks(tasks: List) -> str:
    """Format emitted tasks."""
    if not tasks:
        return "None"

    lines = []
    for task in tasks:
        if isinstance(task, str):
            lines.append(f"    • {task}")
        elif isinstance(task, dict):
            task_id = task.get('task_id', 'inline')
            title = task.get('title', 'No title')
            lines.append(f"    • {task_id}: {title}")

    return '\n'.join(lines) if lines else "None"

def format_facts(facts: List[Dict]) -> str:
    """Format emitted facts."""
    if not facts:
        return "None"

    lines = []
    for fact in facts:
        pred = fact.get('predicate', 'unknown')
        args = fact.get('args', [])
        lines.append(f"    • {pred}({', '.join(map(str, args))})")

    return '\n'.join(lines) if lines else "None"

def generate_rules_index():
    """Generate human-readable rules index."""

    base_dir = Path('data/rules')

    categories = [
        ('regulatory', 'Regulatory Rules (TSA/FAA Compliance)', 'TSA regulations, travel documents, legal requirements'),
        ('wellbeing', 'Wellbeing Rules (Health & Safety)', 'Medical needs, accessibility, special care requirements'),
        ('essential', 'Essential Rules (Universal Needs)', 'Items everyone needs regardless of trip type'),
        ('contextual', 'Contextual Rules (Trip-Specific)', 'Weather, destination, duration, accommodation-based recommendations'),
        ('activities', 'Activities Rules (Activity Gear)', 'Equipment and gear for specific activities'),
        ('traveler', 'Traveler Rules (Demographics & Preferences)', 'Age, gender, comfort preferences'),
        ('dependencies', 'Dependencies Rules (Item Bundling)', 'Items that trigger related items')
    ]

    output_lines = []
    output_lines.append("=" * 100)
    output_lines.append("PACKING CHECKLIST AI - RULES INDEX")
    output_lines.append("=" * 100)
    output_lines.append("")
    output_lines.append("Complete catalog of all 192 rules organized by category")
    output_lines.append(f"Generated from consolidated rule catalogs")
    output_lines.append("")
    output_lines.append("=" * 100)
    output_lines.append("")

    total_rules = 0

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
        output_lines.append(f"{display_name.upper()}")
        output_lines.append("=" * 100)
        output_lines.append(f"Description: {description}")
        output_lines.append(f"Total Rules: {len(rules)} ({len(enabled_rules)} enabled)")
        output_lines.append("=" * 100)
        output_lines.append("")

        # Sort by priority (descending)
        sorted_rules = sorted(rules, key=lambda r: r.get('priority', 0), reverse=True)

        for i, rule in enumerate(sorted_rules, 1):
            rule_id = rule.get('id', 'unknown')
            desc = rule.get('description', 'No description')
            priority = rule.get('priority', 100)
            confidence = rule.get('confidence', 0.5)
            enabled = rule.get('enabled', True)
            family = rule.get('family', 'general')

            status = "✓ ENABLED" if enabled else "✗ DISABLED"

            output_lines.append(f"[{i}] {rule_id}")
            output_lines.append(f"    Status: {status}")
            output_lines.append(f"    Priority: {priority} | Confidence: {confidence} | Family: {family}")
            output_lines.append(f"    Description: {desc}")
            output_lines.append(f"")

            # Format when conditions
            when_def = rule.get('when', {})
            output_lines.append(f"    Triggers:")
            condition_lines = format_condition(when_def, indent=3)
            output_lines.append(condition_lines)
            output_lines.append(f"")

            # Format then actions
            then_def = rule.get('then', {})

            items = then_def.get('emit_items', [])
            tasks = then_def.get('emit_tasks', [])
            facts = then_def.get('emit_facts', [])
            add_facts = then_def.get('add_facts', [])  # Some rules use 'add_facts' instead

            output_lines.append(f"    Actions:")

            if items:
                output_lines.append(f"      Recommends Items:")
                output_lines.append(format_items(items))

            if tasks:
                output_lines.append(f"      Generates Tasks:")
                output_lines.append(format_tasks(tasks))

            if facts or add_facts:
                output_lines.append(f"      Emits Facts:")
                all_facts = facts + add_facts
                output_lines.append(format_facts(all_facts))

            if not items and not tasks and not facts and not add_facts:
                output_lines.append(f"      (No actions defined)")

            output_lines.append("")
            output_lines.append("-" * 100)
            output_lines.append("")

        total_rules += len(rules)

    # Summary
    output_lines.append("")
    output_lines.append("=" * 100)
    output_lines.append("SUMMARY")
    output_lines.append("=" * 100)
    output_lines.append(f"Total Rules: {total_rules}")
    output_lines.append(f"Categories: 7")
    output_lines.append("")
    output_lines.append("Priority Ranges:")
    output_lines.append("  • 175-200: Regulatory (TSA compliance, travel documents)")
    output_lines.append("  • 160-175: Safety Critical (Medical, special needs)")
    output_lines.append("  • 140-165: High (Essential clothing, personal care)")
    output_lines.append("  • 120-140: Medium-High (Weather, destinations, activities)")
    output_lines.append("  • 105-125: Medium (Demographics, preferences)")
    output_lines.append("  • 80-100: Low (Dependencies)")
    output_lines.append("")
    output_lines.append("=" * 100)

    # Write to file
    output_file = base_dir / "RULES_INDEX.txt"
    with open(output_file, 'w') as f:
        f.write('\n'.join(output_lines))

    print(f"✅ Generated rules index: {output_file}")
    print(f"   Total rules documented: {total_rules}")
    print(f"   File size: {output_file.stat().st_size / 1024:.1f} KB")

if __name__ == '__main__':
    generate_rules_index()

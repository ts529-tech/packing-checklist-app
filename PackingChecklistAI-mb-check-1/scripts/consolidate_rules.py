#!/usr/bin/env python3
"""
Consolidate rule files into category catalogs.
Converts 48 files → 7 catalog files (Hybrid Option A)
"""

import yaml
from pathlib import Path
from typing import List, Dict, Any

def load_rules_from_file(filepath: Path) -> List[Dict[str, Any]]:
    """Load rules from a single YAML file."""
    with open(filepath, 'r') as f:
        data = yaml.safe_load(f)
        return data.get('rules', [])

def consolidate_category(category_dir: Path, output_file: Path, category_name: str):
    """Consolidate all rules in a category directory into one catalog file."""

    # Collect all YAML files in the category
    yaml_files = sorted(category_dir.rglob('*.yaml'))

    if not yaml_files:
        print(f"⚠️  No YAML files found in {category_dir}")
        return

    # Collect all rules
    all_rules = []
    for yaml_file in yaml_files:
        rules = load_rules_from_file(yaml_file)
        all_rules.extend(rules)
        print(f"  ✓ Loaded {len(rules)} rules from {yaml_file.relative_to(category_dir.parent)}")

    # Create catalog structure
    catalog = {
        'rules': all_rules
    }

    # Write consolidated catalog
    with open(output_file, 'w') as f:
        # Write header
        f.write(f"# {category_name.title()} Rules Catalog\n")
        f.write(f"# Consolidated from {len(yaml_files)} files\n")
        f.write(f"# Total rules: {len(all_rules)}\n\n")

        # Write YAML
        yaml.safe_dump(catalog, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    print(f"✅ Created {output_file.name} with {len(all_rules)} rules\n")
    return len(all_rules)

def main():
    """Consolidate all rule categories."""

    base_dir = Path('data/rules')

    categories = [
        ('regulatory', 'Regulatory (TSA/FAA Compliance)'),
        ('wellbeing', 'Wellbeing (Health & Safety)'),
        ('essential', 'Essential (Universal Needs)'),
        ('contextual', 'Contextual (Trip-Specific)'),
        ('activities', 'Activities (Activity-Specific Gear)'),
        ('traveler', 'Traveler (Demographics & Preferences)'),
        ('dependencies', 'Dependencies (Item Bundling)')
    ]

    total_rules = 0

    print("🔄 Starting rule consolidation (Hybrid Option A)\n")
    print("=" * 60)

    for category_dirname, category_display_name in categories:
        print(f"\n📦 Processing: {category_display_name}")
        print("-" * 60)

        category_dir = base_dir / category_dirname
        output_file = base_dir / f"{category_dirname}_catalog.yaml"

        if not category_dir.exists():
            print(f"⚠️  Directory not found: {category_dir}")
            continue

        count = consolidate_category(category_dir, output_file, category_display_name)
        if count:
            total_rules += count

    print("=" * 60)
    print(f"\n✅ Consolidation complete!")
    print(f"   Total rules migrated: {total_rules}")
    print(f"   Created 7 catalog files in data/rules/")

if __name__ == '__main__':
    main()

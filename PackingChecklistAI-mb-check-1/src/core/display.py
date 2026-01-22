"""
Display utilities for hierarchical item presentation.
"""

from typing import Dict, List, Set, Tuple
from core.data_model import Candidate, SeedOutput, Catalog


class HierarchicalDisplay:
    """Handles hierarchical display of items with display grouping"""

    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    def build_hierarchy(self, items: Dict[str, Candidate]) -> Dict[str, any]:
        """
        Build hierarchical structure from flat item list using display_group metadata.

        Returns:
            {
                'groups': {
                    'group_name': [item_ids in this group]
                },
                'standalone': [item_ids without a group]
            }
        """
        groups = {}
        standalone = []

        # Group items by their display_group metadata
        for item_id, candidate in items.items():
            item = self.catalog.get(item_id)
            if not item:
                continue

            # Check if item has display_group metadata
            display_group = getattr(item, 'display_group', None)

            if display_group:
                # Add to group
                if display_group not in groups:
                    groups[display_group] = []
                groups[display_group].append(item_id)
            else:
                # Standalone item
                standalone.append(item_id)

        return {
            'groups': groups,
            'standalone': standalone
        }

    def format_items_hierarchical(self, items: Dict[str, Candidate]) -> List[Tuple[str, str]]:
        """
        Format items hierarchically for display with grouping.

        Returns:
            List of (indent_level, formatted_string) tuples
        """
        hierarchy = self.build_hierarchy(items)
        lines = []

        # Group by requiredness
        by_req = {'mandatory': [], 'recommended': [], 'optional': []}
        for item_id, candidate in items.items():
            by_req[candidate.requiredness].append((item_id, candidate))

        # Track which items have been displayed
        displayed = set()

        for req_level in ['mandatory', 'recommended', 'optional']:
            group_items = by_req[req_level]
            if not group_items:
                continue

            # First, display groups
            for group_name, group_item_ids in hierarchy['groups'].items():
                # Check if any items in this group are at this requiredness level
                group_items_at_level = [
                    (item_id, items[item_id])
                    for item_id in group_item_ids
                    if item_id in items and items[item_id].requiredness == req_level
                ]

                if not group_items_at_level:
                    continue

                # Display group header (using first item's info)
                first_item_id, first_candidate = group_items_at_level[0]
                symbol = "✓" if req_level == "mandatory" else "•"

                # Format group name nicely
                group_display_name = group_name.replace('_', ' ').title()

                lines.append((
                    0,
                    f"{symbol} {group_display_name} [GROUP]",
                    first_candidate
                ))

                # Show group items
                for item_id, candidate in group_items_at_level:
                    item = self.catalog.get(item_id)
                    if item:
                        lines.append((
                            1,
                            f"  ↳ {item.name} ({item_id})",
                            candidate
                        ))
                        displayed.add(item_id)

            # Then, display standalone items
            for item_id, candidate in group_items:
                if item_id in displayed:
                    continue

                if item_id in hierarchy['standalone']:
                    item = self.catalog.get(item_id)
                    if not item:
                        continue

                    symbol = "✓" if req_level == "mandatory" else "•"
                    lines.append((
                        0,
                        f"{symbol} {item.name} ({item_id})",
                        candidate
                    ))
                    lines.append((
                        1,
                        f"Confidence: {candidate.confidence:.2f} | Context Match: {candidate.context_match_score:.2f}",
                        None
                    ))

                    reasons = candidate.reasons if hasattr(candidate, 'reasons') else ()
                    if reasons:
                        lines.append((1, f"Reason: {reasons[0]}", None))

                    displayed.add(item_id)

        return lines

    def print_hierarchical_items(self, items: Dict[str, Candidate], title: str = "ITEMS"):
        """Print items in hierarchical format with grouping"""
        print(f"\n{'='*80}")
        print(f"  {title}")
        print(f"{'='*80}\n")

        # Group by requiredness
        by_req = {'mandatory': [], 'recommended': [], 'optional': []}
        for item_id, candidate in items.items():
            by_req[candidate.requiredness].append((item_id, candidate))

        hierarchy = self.build_hierarchy(items)

        # Track which items have been displayed
        processed = set()

        for req_level, label in [('mandatory', 'MANDATORY'), ('recommended', 'RECOMMENDED'), ('optional', 'OPTIONAL')]:
            group_items = by_req[req_level]
            if not group_items:
                continue

            print(f"{label}:")

            # First, display groups
            for group_name, group_item_ids in hierarchy['groups'].items():
                # Check if any items in this group are at this requiredness level
                group_items_at_level = [
                    (item_id, items[item_id])
                    for item_id in group_item_ids
                    if item_id in items and items[item_id].requiredness == req_level
                ]

                if not group_items_at_level:
                    continue

                # Display group header
                first_item_id, first_candidate = group_items_at_level[0]
                symbol = "✓" if req_level == "mandatory" else "•"

                # Format group name nicely
                group_display_name = group_name.replace('_', ' ').title()

                print(f"  {symbol} {group_display_name} [GROUP]")
                print(f"    Confidence: {first_candidate.confidence:.2f} | Context Match: {first_candidate.context_match_score:.2f}")

                reasons = first_candidate.reasons if hasattr(first_candidate, 'reasons') else ()
                if reasons:
                    print(f"    Reason: {reasons[0]}")

                # Show group items
                print(f"    Items:")
                for item_id, candidate in group_items_at_level:
                    item = self.catalog.get(item_id)
                    if item:
                        print(f"      ↳ {item.name} ({item_id})")
                        processed.add(item_id)

            # Then, display standalone items
            for item_id, candidate in group_items:
                if item_id in processed:
                    continue

                if item_id in hierarchy['standalone']:
                    item = self.catalog.get(item_id)
                    if not item:
                        continue

                    symbol = "✓" if req_level == "mandatory" else "•"
                    print(f"  {symbol} {item.name} ({item_id})")
                    print(f"    Confidence: {candidate.confidence:.2f} | Context Match: {candidate.context_match_score:.2f}")

                    reasons = candidate.reasons if hasattr(candidate, 'reasons') else ()
                    if reasons:
                        print(f"    Reason: {reasons[0]}")

                    processed.add(item_id)

            print()  # Blank line between groups

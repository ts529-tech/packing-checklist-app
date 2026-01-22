"""
Eligibility checking utilities.

Determines if an item is eligible given travel context based on metadata filtering.
"""

from typing import Dict, Any
from core.data_model import Item


def eligible(item: Item, context: Dict[str, Any]) -> bool:
    """
    Check if an item is eligible given the context.

    An item is eligible if ALL of its filtering criteria match the context:
    - travelType matches (or item allows any)
    - purpose matches (or item allows any)
    - luggage matches (or item allows any)
    - specialNeeds matches (or item allows any)

    Args:
        item: Item to check
        context: Travel context dictionary

    Returns:
        True if item is eligible, False otherwise
    """

    # Travel type check
    if item.travelType:
        ctx_travel = context.get("travelType", "Domestic")
        if ctx_travel not in item.travelType:
            return False

    # Purpose check
    if item.purpose:
        ctx_purpose = context.get("purpose", "Leisure")
        if ctx_purpose not in item.purpose:
            return False

    # Luggage check
    if item.luggage:
        ctx_luggage = context.get("luggage", "Carry-on")
        if ctx_luggage not in item.luggage:
            return False

    # Special needs check
    if item.specialNeeds:
        ctx_needs = context.get("specialNeeds", "None")
        if ctx_needs not in item.specialNeeds:
            return False

    return True


def matches_any(item: Item, **filters: Any) -> bool:
    """
    Check if item matches any of the provided filters.

    Example:
        matches_any(item, category_id="DOC", flags="safety_critical")
    """
    for key, value in filters.items():
        if hasattr(item, key):
            item_value = getattr(item, key)

            # Handle tuple/list membership
            if isinstance(item_value, (tuple, list)):
                if value in item_value:
                    return True
            # Handle direct equality
            elif item_value == value:
                return True

    return False


def matches_all(item: Item, **filters: Any) -> bool:
    """
    Check if item matches all of the provided filters.

    Example:
        matches_all(item, category_id="DOC", criticality="mandatory")
    """
    for key, value in filters.items():
        if not hasattr(item, key):
            return False

        item_value = getattr(item, key)

        # Handle tuple/list membership
        if isinstance(item_value, (tuple, list)):
            if value not in item_value:
                return False
        # Handle direct equality
        elif item_value != value:
            return False

    return True

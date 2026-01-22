"""
Fact manipulation utilities for inference engine.
"""

from typing import Set, Any
from core.data_model import Fact, F


def has_fact(facts: Set[Fact], predicate: str, *args: Any) -> bool:
    """
    Check if a fact with given predicate and args exists in the fact set.

    Args:
        facts: Set of facts
        predicate: Predicate name
        *args: Fact arguments

    Returns:
        True if fact exists, False otherwise

    Example:
        >>> facts = {F("cold_weather", True), F("selected", "ELE-CAM")}
        >>> has_fact(facts, "cold_weather", True)
        True
        >>> has_fact(facts, "selected", "ELE-CAM")
        True
        >>> has_fact(facts, "rain_risk", True)
        False
    """
    return Fact(pred=predicate, args=tuple(args)) in facts


def add_fact(predicate: str, *args: Any) -> Set[Fact]:
    """
    Create a singleton set with a new fact.

    Convenience function for rule consequents.

    Args:
        predicate: Predicate name
        *args: Fact arguments

    Returns:
        Set containing the new fact

    Example:
        >>> add_fact("cold_weather", True)
        {Fact('cold_weather', (True,))}
    """
    return {Fact(pred=predicate, args=tuple(args))}


def get_fact_args(facts: Set[Fact], predicate: str) -> list[tuple]:
    """
    Get all argument tuples for facts matching a predicate.

    Args:
        facts: Set of facts
        predicate: Predicate to match

    Returns:
        List of argument tuples

    Example:
        >>> facts = {F("selected", "ELE-CAM"), F("selected", "ELE-ADAPT"), F("cold_weather", True)}
        >>> get_fact_args(facts, "selected")
        [('ELE-CAM',), ('ELE-ADAPT',)]
    """
    return [f.args for f in facts if f.pred == predicate]


def count_facts(facts: Set[Fact], predicate: str) -> int:
    """
    Count how many facts match a given predicate.

    Args:
        facts: Set of facts
        predicate: Predicate to count

    Returns:
        Number of matching facts
    """
    return sum(1 for f in facts if f.pred == predicate)


def remove_fact(facts: Set[Fact], predicate: str, *args: Any) -> Set[Fact]:
    """
    Remove a fact from the set (returns new set).

    Args:
        facts: Set of facts
        predicate: Predicate name
        *args: Fact arguments

    Returns:
        New set without the specified fact
    """
    fact_to_remove = Fact(pred=predicate, args=tuple(args))
    return {f for f in facts if f != fact_to_remove}


def merge_facts(*fact_sets: Set[Fact]) -> Set[Fact]:
    """
    Merge multiple fact sets into one.

    Args:
        *fact_sets: Variable number of fact sets

    Returns:
        Union of all fact sets
    """
    result = set()
    for fs in fact_sets:
        result |= fs
    return result

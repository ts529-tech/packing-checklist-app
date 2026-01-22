"""
Trip planning algorithms package.

This package contains algorithms for multi-day trip itinerary planning:
    - Greedy Heuristic: Fast constructive algorithm
    - Dynamic Programming: Resource-bounded with Pareto pruning
"""

# Algorithm functions
from .dynamic_programming import plan_trip_dynamic_programming
from .greedy_heuristic import plan_trip_greedy_heuristic

# Parameter classes
from .dynamic_programming import DPParams
from .greedy_heuristic import GreedyParams

__all__ = [
    # Functions
    "plan_trip_dynamic_programming",
    "plan_trip_greedy_heuristic",
    # Parameter classes
    "DPParams",
    "GreedyParams",
]

"""
Core data models for the packing checklist system.

Enhanced with features for preference learning and constraint optimization.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Set, Tuple, Optional


@dataclass(frozen=True)
class Fact:
    """A hashable symbolic assertion used in forward-chaining inference.

    Examples:
        Fact('travel_type', ('International',))
        Fact('cold_weather', (True,))
        Fact('selected', ('ELE-CAM',))
    """
    pred: str
    args: Tuple[Any, ...] = field(default_factory=tuple)
    meta: Dict[str, Any] = field(default_factory=dict, compare=False, hash=False)

    def __repr__(self):
        args_str = ', '.join(repr(a) for a in self.args)
        return f"Fact({self.pred!r}, ({args_str}))"


def F(pred: str, *args: Any, **meta: Any) -> Fact:
    """Convenience factory for creating Facts"""
    return Fact(pred=pred, args=tuple(args), meta=meta)


@dataclass(frozen=True)
class Item:
    """Item from the catalog with metadata for reasoning and optimization"""

    # Core identity
    item_id: str
    name: str
    description: str
    category_id: str

    # Display
    item_symbol: Optional[str] = None  # SF Symbol name
    price: float = 0.0
    display_group: Optional[str] = None  # for grouping related items in display

    # Regulatory/safety flags
    flags: Tuple[str, ...] = tuple()  # e.g., "tsa_liquid", "lithium_battery"
    placement: Optional[str] = None  # "carry_on_only" | "checked_only" | "any"

    # Optimization features (for constraint solver)
    weight_grams: Optional[float] = None
    volume_ml: Optional[float] = None
    criticality: str = "recommended"  # "mandatory" | "important" | "recommended" | "nice_to_have" | "luxury"

    # Learning features (for preference modeling)
    usage_frequency: str = "conditional"  # "every_trip" | "conditional" | "rare"
    personalization_axis: Tuple[str, ...] = tuple()  # e.g., ("comfort", "minimalism")
    substitute_group: Optional[str] = None  # items that can replace each other
    multi_purpose: bool = False


@dataclass
class Candidate:
    """A recommended item from the seed generator or learning model.

    Enhanced with rich metadata for learning and optimization.
    """

    # Core
    item_id: str
    criticality: str = "recommended"  # "mandatory" | "recommended" | "optional"
    qty: Optional[int] = None
    placement: Optional[str] = None

    # Provenance (for explainability)
    reasons: Tuple[str, ...] = tuple()
    origin_rules: Tuple[str, ...] = tuple()
    inferred: bool = True

    # Flags (inherited from item + rule-added)
    flags: Tuple[str, ...] = tuple()

    # Learning signals (NEW for research)
    confidence: float = 0.5  # Seed generator's confidence (0-1)
    rule_support_count: int = 1  # How many rules recommended this?
    context_match_score: float = 0.5  # How well context matches item triggers?

    # Feature vectors (NEW for lift model)
    triggered_by_rule_families: Tuple[str, ...] = tuple()
    context_sensitivity: Dict[str, float] = field(default_factory=dict)

    # For optimization
    utility_score: Optional[float] = None  # Populated by lift model

    @property
    def requiredness(self) -> str:
        """Alias for criticality to maintain compatibility with display module"""
        return self.criticality


@dataclass
class Task:
    """A pre-trip task or reminder"""

    task_id: str
    title: str
    details: str
    urgency: str = "normal"  # "urgent" | "soon" | "normal"

    # Provenance
    origin_rules: Tuple[str, ...] = tuple()
    reasons: Tuple[str, ...] = tuple()

    # Catalog metadata (optional)
    category: str = ""
    tags: Tuple[str, ...] = tuple()


@dataclass
class Catalog:
    """Complete item catalog with lookup utilities"""

    items: Dict[str, Item] = field(default_factory=dict)
    categories: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    bundles: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    @staticmethod
    def from_raw(raw: Dict[str, Any]) -> "Catalog":
        """Load catalog from raw JSON/dict structure"""
        c = Catalog()
        cats = raw.get("categories", {})
        c.categories = {cid: cmeta for cid, cmeta in cats.items()}
        c.bundles = raw.get("bundles", {})

        for cid, cmeta in cats.items():
            for _, imeta in cmeta.get("items", {}).items():
                it = Item(
                    item_id=imeta["item_id"],
                    name=imeta["item"],
                    description=imeta.get("description", ""),
                    category_id=cid,
                    item_symbol=imeta.get("item_symbol"),
                    price=float(imeta.get("price", 0) or 0),
                    display_group=imeta.get("display_group"),
                    flags=tuple(imeta.get("flags", [])),
                    placement=imeta.get("placement"),
                    weight_grams=imeta.get("weight_grams"),
                    volume_ml=imeta.get("volume_ml"),
                    criticality=imeta.get("criticality", "recommended"),
                    usage_frequency=imeta.get("usage_frequency", "conditional"),
                    personalization_axis=tuple(imeta.get("personalization_axis", [])),
                    substitute_group=imeta.get("substitute_group"),
                    multi_purpose=imeta.get("multi_purpose", False),
                )
                c.items[it.item_id] = it
        return c

    def get(self, item_id: str) -> Optional[Item]:
        """Retrieve item by ID"""
        return self.items.get(item_id)

    def get_by_category(self, category_id: str) -> List[Item]:
        """Get all items in a category"""
        return [item for item in self.items.values() if item.category_id == category_id]

    def get_by_flag(self, flag: str) -> List[Item]:
        """Get all items with a specific flag"""
        return [item for item in self.items.values() if flag in item.flags]


@dataclass
class TaskCatalog:
    """Task catalog with lookup utilities"""

    tasks: Dict[str, Task] = field(default_factory=dict)
    categories: List[str] = field(default_factory=list)

    @staticmethod
    def from_raw(raw: Dict[str, Any]) -> "TaskCatalog":
        """Load task catalog from raw JSON/dict structure"""
        tc = TaskCatalog()
        tc.categories = raw.get("categories", [])

        for task_id, task_data in raw.get("tasks", {}).items():
            task = Task(
                task_id=task_data["task_id"],
                title=task_data["title"],
                details=task_data["details"],
                urgency=task_data.get("urgency", "normal"),
                origin_rules=tuple(),  # Will be set by rules
                reasons=(task_data.get("reason", ""),),
                category=task_data.get("category", ""),
                tags=tuple(task_data.get("tags", []))
            )
            tc.tasks[task_id] = task
        return tc

    def get(self, task_id: str) -> Optional[Task]:
        """Retrieve task by ID"""
        return self.tasks.get(task_id)

    def get_by_category(self, category: str) -> List[Task]:
        """Get all tasks in a category"""
        return [task for task in self.tasks.values() if task.category == category]

    def get_by_tag(self, tag: str) -> List[Task]:
        """Get all tasks with a specific tag"""
        return [task for task in self.tasks.values() if tag in task.tags]


@dataclass
class Context:
    """Travel context with enrichment"""

    # Core user inputs
    travelType: str  # "Domestic" | "International"
    purpose: str  # "Leisure" | "Business" | etc.
    luggage: str  # "Personal" | "Carry-on" | "Checked"
    specialNeeds: str = "None"
    activities: List[str] = field(default_factory=list)
    duration_days: Optional[int] = None

    # NEW USER INPUTS (Schema Rehaul)
    origin: Optional[str] = None
    travel_date: Optional[str] = None  # ISO format: "2026-06-15"
    gender: Optional[str] = None
    age: Optional[int] = None
    accommodation: Optional[str] = None
    all_special_needs: List[str] = field(default_factory=list)  # Multi-select storage

    # Weather (raw or forecast)
    temperature_f: Optional[float] = None
    precip_prob: Optional[float] = None
    humidity: Optional[float] = None

    # Enriched fields (auto-populated)
    temp_category: Optional[str] = None  # "freezing" | "cold" | "mild" | "warm" | "hot"
    duration_category: Optional[str] = None  # "overnight" | "weekend" | "week" | "long"
    outdoor_intensive: bool = False
    formal_events: bool = False

    # Destination metadata
    destination: Optional[str] = None
    country: Optional[str] = None
    voltage: Optional[int] = None
    tap_water_safe: Optional[bool] = None

    # Luggage constraints
    max_weight_kg: Optional[float] = None
    max_volume_liters: Optional[float] = None

    # UI state
    ui: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for rule evaluation"""
        return {
            "travelType": self.travelType,
            "purpose": self.purpose,
            "luggage": self.luggage,
            "specialNeeds": self.specialNeeds,
            "activities": self.activities,
            "duration_days": self.duration_days,
            "origin": self.origin,
            "travel_date": self.travel_date,
            "gender": self.gender,
            "age": self.age,
            "accommodation": self.accommodation,
            "all_special_needs": self.all_special_needs,
            "temperature_f": self.temperature_f,
            "precip_prob": self.precip_prob,
            "humidity": self.humidity,
            "temp_category": self.temp_category,
            "duration_category": self.duration_category,
            "outdoor_intensive": self.outdoor_intensive,
            "formal_events": self.formal_events,
            "destination": self.destination,
            "country": self.country,
            "voltage": self.voltage,
            "tap_water_safe": self.tap_water_safe,
            "max_weight_kg": self.max_weight_kg,
            "max_volume_liters": self.max_volume_liters,
            "ui": self.ui,
        }


@dataclass
class SeedOutput:
    """Structured output from seed generator for learning pipeline"""

    # Core outputs
    items: Dict[str, Candidate]
    tasks: Dict[str, Task]
    facts: Set[Fact]

    # Derived properties
    derived: Dict[str, Any]

    # For learning
    context_features: Dict[str, float] = field(default_factory=dict)
    rule_activations: Dict[str, float] = field(default_factory=dict)

    # For optimization
    constraints: List[Dict[str, Any]] = field(default_factory=list)
    mandatory_items: Set[str] = field(default_factory=set)
    item_dependencies: Dict[str, Set[str]] = field(default_factory=dict)

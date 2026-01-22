"""
Symbolic inference engine with forward-chaining fixpoint iteration.

Integrates with the modular rule system and produces rich outputs for learning.
"""

from typing import Dict, Any, List, Set, Optional
from dataclasses import dataclass, field
from collections import defaultdict

from core.data_model import Catalog, Candidate, Task, Fact, SeedOutput
from rules.compiler import CompiledRule
from engine.context_enricher import ContextEnricher
from utils.fact_helpers import has_fact


@dataclass
class CandidateBuilder:
    """
    Builder for merging multiple candidate recommendations for the same item.

    Handles criticality escalation, placement conflicts, quantity merging, etc.
    """
    item_id: str
    criticality: str = "optional"
    placement: str = "any"
    qty: Optional[int] = None

    reasons: List[str] = field(default_factory=list)
    origin_rules: List[str] = field(default_factory=list)
    flags: Set[str] = field(default_factory=set)

    confidence_values: List[float] = field(default_factory=list)
    context_match_scores: List[float] = field(default_factory=list)
    triggered_rule_families: Set[str] = field(default_factory=set)

    def merge(self, candidate: Candidate, rule_family: str = "general"):
        """Merge another candidate into this builder"""

        # Criticality: escalate to highest priority
        crit_rank = {"optional": 1, "recommended": 2, "mandatory": 3}
        if crit_rank.get(candidate.criticality, 2) > crit_rank.get(self.criticality, 2):
            self.criticality = candidate.criticality

        # Placement: check for conflicts
        if self.placement == "any":
            self.placement = candidate.placement or "any"
        elif candidate.placement and candidate.placement != "any":
            if self.placement != candidate.placement:
                # Conflict detected
                self.placement = "any"
                self.flags.add("placement_conflict")

        # Quantity: take maximum
        if candidate.qty is not None:
            if self.qty is None or candidate.qty > self.qty:
                self.qty = candidate.qty

        # Flags: union
        self.flags.update(candidate.flags)

        # Provenance
        for rule in candidate.origin_rules:
            if rule not in self.origin_rules:
                self.origin_rules.append(rule)

        for reason in candidate.reasons:
            if reason not in self.reasons:
                self.reasons.append(reason)

        # Learning signals
        if hasattr(candidate, 'confidence'):
            self.confidence_values.append(candidate.confidence)

        if hasattr(candidate, 'context_match_score'):
            self.context_match_scores.append(candidate.context_match_score)

        self.triggered_rule_families.add(rule_family)

    def build(self) -> Candidate:
        """Build final candidate from accumulated data"""

        # Aggregate confidence (average of all rules)
        avg_confidence = (
            sum(self.confidence_values) / len(self.confidence_values)
            if self.confidence_values else 0.5
        )

        # Aggregate context match score (max of all rules)
        max_context_match = (
            max(self.context_match_scores)
            if self.context_match_scores else 0.5
        )

        return Candidate(
            item_id=self.item_id,
            criticality=self.criticality,
            placement=self.placement,
            qty=self.qty,
            reasons=tuple(self.reasons),
            origin_rules=tuple(self.origin_rules),
            flags=tuple(self.flags),
            confidence=avg_confidence,
            rule_support_count=len(self.origin_rules),
            context_match_score=max_context_match,
            triggered_by_rule_families=tuple(self.triggered_rule_families),
        )


class SymbolicEngine:
    """Forward-chaining inference engine for packing checklist generation"""

    def __init__(self, catalog: Catalog, rules: List[CompiledRule]):
        """
        Initialize engine.

        Args:
            catalog: Item catalog
            rules: List of compiled rules (from YAML/JSON)
        """
        self.catalog = catalog
        self.rules = sorted(rules, key=lambda r: (-r.priority, r.rule_id))
        self.enricher = ContextEnricher()

    def infer(self, context: Dict[str, Any], initial_facts: Optional[Set[Fact]] = None) -> SeedOutput:
        """
        Run forward-chaining inference to generate packing checklist.

        Args:
            context: Travel context (travelType, purpose, luggage, etc.)
            initial_facts: Optional initial fact set (e.g., visa_required)

        Returns:
            SeedOutput with items, tasks, facts, and derived properties
        """

        # 0. Normalize user input (Schema Rehaul)
        from engine.input_normalizer import InputNormalizer

        normalizer = InputNormalizer()
        context, normalization_facts = normalizer.normalize(context)

        # Merge normalization facts with initial facts
        if initial_facts is None:
            initial_facts = normalization_facts
        else:
            initial_facts = initial_facts | normalization_facts

        # 1. Enrich context
        enriched_context = self.enricher.enrich(context)

        # 2. Initialize working memory
        facts: Set[Fact] = set(initial_facts) if initial_facts else set()
        items: Dict[str, CandidateBuilder] = {}
        tasks: Dict[str, Task] = {}

        rule_activations = {}  # rule_id -> activation count

        # 3. Run fixpoint iteration
        changed = True
        iteration = 0
        max_iterations = 100  # Safety limit

        while changed and iteration < max_iterations:
            changed = False
            iteration += 1

            for rule in self.rules:
                # Check when clause
                try:
                    if not rule.when_func(facts, enriched_context, self.catalog):
                        continue
                except Exception as e:
                    print(f"Warning: Error in rule {rule.rule_id} when clause: {e}")
                    continue

                # Execute then clause
                try:
                    new_facts, new_items, new_tasks = rule.then_func(
                        facts, enriched_context, self.catalog
                    )
                except Exception as e:
                    print(f"Warning: Error in rule {rule.rule_id} then clause: {e}")
                    continue

                # Track activation
                rule_activations[rule.rule_id] = rule_activations.get(rule.rule_id, 0) + 1

                # Merge facts
                before_facts = len(facts)
                facts |= new_facts
                if len(facts) > before_facts:
                    changed = True

                # Merge items
                for candidate in new_items:
                    if candidate.item_id not in items:
                        items[candidate.item_id] = CandidateBuilder(
                            item_id=candidate.item_id
                        )
                        changed = True

                    items[candidate.item_id].merge(candidate, rule.family)

                # Merge tasks
                for task in new_tasks:
                    if task.task_id not in tasks:
                        tasks[task.task_id] = task
                        changed = True
                    else:
                        # Merge task urgency (take most urgent)
                        existing = tasks[task.task_id]
                        urgency_rank = {"normal": 1, "soon": 2, "urgent": 3}
                        if urgency_rank.get(task.urgency, 1) > urgency_rank.get(existing.urgency, 1):
                            tasks[task.task_id] = task

        # 4. Build final candidates
        final_items = {
            item_id: builder.build()
            for item_id, builder in items.items()
        }

        # 5. Derive properties
        derived = self._derive_properties(enriched_context, facts, final_items, tasks)

        # 6. Extract constraints and dependencies
        constraints = self._extract_constraints(final_items)
        mandatory_items = self._extract_mandatory_items(final_items)
        dependencies = self._extract_dependencies(final_items)

        # 7. Build output
        return SeedOutput(
            items=final_items,
            tasks=tasks,
            facts=facts,
            derived=derived,
            context_features=self._extract_context_features(enriched_context),
            rule_activations={k: v for k, v in rule_activations.items() if v > 0},
            constraints=constraints,
            mandatory_items=mandatory_items,
            item_dependencies=dependencies
        )

    def _derive_properties(self, context: Dict[str, Any], facts: Set[Fact],
                          items: Dict[str, Candidate], tasks: Dict[str, Task]) -> Dict[str, Any]:
        """
        Derive high-level properties for evaluation and UX.

        Args:
            context: Enriched context
            facts: Inferred facts
            items: Item candidates
            tasks: Task list

        Returns:
            Dictionary of derived properties
        """
        # Document readiness
        if context.get("travelType") == "International":
            docs_required = {"DOC-PASSPORT", "DOC-BOOKING"}
            docs_optional = {"DOC-VISA"} if "DOC-VISA" in self.catalog.items else set()
        else:
            docs_required = {"DOC-ID", "DOC-BOOKING"}
            docs_optional = set()

        docs_missing = sorted([d for d in docs_required if d not in items])
        docs_ready = (len(docs_missing) == 0)

        # Battery compliance
        battery_violations = [
            item_id for item_id, cand in items.items()
            if "lithium_battery" in cand.flags and cand.placement not in ["carry_on", "carry_on_only"]
        ]
        battery_compliant = (len(battery_violations) == 0)

        # TSA liquids compliance
        has_liquids = any("tsa_liquid" in cand.flags for cand in items.values())
        tsa_liquids_compliant = True
        if context.get("luggage") == "Carry-on" and has_liquids:
            tsa_liquids_compliant = has_fact(facts, "has_tsa_quart_bag", True)

        # Pre-trip readiness
        urgent_tasks = sorted([t.task_id for t in tasks.values() if t.urgency == "urgent"])
        pretrip_ready = (len(urgent_tasks) == 0)

        # Situation flags
        situations = set()
        if context.get("specialNeeds") in {"Children", "Pet", "Medical", "Pregnant"}:
            situations.add("traveling_with_dependents_or_special_needs")
        if context.get("duration_days", 0) >= 7 and context.get("luggage") in {"Carry-on", "Personal"}:
            situations.add("long_trip_light_luggage")
        if context.get("temp_category") in {"cold", "freezing"}:
            situations.add("cold_weather")
        if context.get("precip_prob", 0) >= 0.4:
            situations.add("rain_risk")

        return {
            "docs_ready": docs_ready,
            "docs_missing": docs_missing,
            "battery_compliant": battery_compliant,
            "battery_violations": battery_violations,
            "tsa_liquids_compliant": tsa_liquids_compliant,
            "pretrip_ready": pretrip_ready,
            "urgent_tasks": urgent_tasks,
            "situations": sorted(situations),
            "total_items": len(items),
            "mandatory_items": sum(1 for c in items.values() if c.criticality == "mandatory"),
            "recommended_items": sum(1 for c in items.values() if c.criticality == "recommended"),
            "optional_items": sum(1 for c in items.values() if c.criticality == "optional"),
        }

    def _extract_context_features(self, context: Dict[str, Any]) -> Dict[str, float]:
        """
        Extract normalized feature vector from context for learning.

        Args:
            context: Enriched context

        Returns:
            Dictionary of normalized features
        """
        features = {}

        # Binary features
        features["is_international"] = 1.0 if context.get("travelType") == "International" else 0.0
        features["is_business"] = 1.0 if context.get("purpose") == "Business" else 0.0
        features["is_carry_on"] = 1.0 if context.get("luggage") == "Carry-on" else 0.0

        # Normalized numeric features
        if context.get("temperature_f") is not None:
            features["temp_normalized"] = (context["temperature_f"] - 32) / 100.0  # 0-1 range for 32-132°F

        if context.get("precip_prob") is not None:
            features["precip_prob"] = context["precip_prob"]

        if context.get("duration_days") is not None:
            features["duration_normalized"] = min(context["duration_days"] / 14.0, 1.0)  # 0-1 for 0-14 days

        if context.get("outdoor_ratio") is not None:
            features["outdoor_ratio"] = context["outdoor_ratio"]

        # Categorical features (one-hot)
        temp_cat = context.get("temp_category", "mild")
        for cat in ["freezing", "cold", "mild", "warm", "hot"]:
            features[f"temp_{cat}"] = 1.0 if temp_cat == cat else 0.0

        return features

    def _extract_constraints(self, items: Dict[str, Candidate]) -> List[Dict[str, Any]]:
        """Extract constraints for optimization"""
        constraints = []

        # Placement constraints
        for item_id, candidate in items.items():
            if candidate.placement in ["carry_on", "carry_on_only"]:
                constraints.append({
                    "type": "placement",
                    "item_id": item_id,
                    "placement": "carry_on"
                })

        return constraints

    def _extract_mandatory_items(self, items: Dict[str, Candidate]) -> Set[str]:
        """Extract items that must be included"""
        return {
            item_id for item_id, candidate in items.items()
            if candidate.criticality == "mandatory"
        }

    def _extract_dependencies(self, items: Dict[str, Candidate]) -> Dict[str, Set[str]]:
        """
        Extract item dependencies (e.g., camera requires charger).

        This is a simplified version - in production would parse dependency rules.
        """
        dependencies = defaultdict(set)

        # Simple heuristic: electronics items often require chargers
        for item_id in items:
            item = self.catalog.get(item_id)
            if not item:
                continue

            # If item name suggests it needs a charger
            if any(keyword in item.name.lower() for keyword in ["camera", "phone", "laptop"]):
                # Look for corresponding charger
                charger_id = item_id.replace("BODY", "CHARGER").replace("DEVICE", "CHARGER")
                if charger_id != item_id and charger_id in self.catalog.items:
                    dependencies[item_id].add(charger_id)

        return dict(dependencies)

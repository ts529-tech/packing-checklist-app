"""
Rule Compiler: Converts declarative YAML/JSON rules to executable Python rules.

This module provides a clean interface between human-editable rule definitions
and the inference engine's execution model.
"""

from typing import Any, Dict, List, Set, Callable, Tuple
from dataclasses import dataclass
import yaml
import json
from pathlib import Path
import re


@dataclass
class CompiledRule:
    """Executable rule compiled from declarative definition"""
    rule_id: str
    family: str
    priority: int
    confidence: float
    metadata: Dict[str, Any]
    description: str
    parameters: Dict[str, Any]
    when_func: Callable
    then_func: Callable


class RuleCompiler:
    """Compiles declarative rules into executable predicates and actions"""

    def __init__(self, task_catalog=None):
        self.task_catalog = task_catalog  # Optional TaskCatalog for task lookups
        self.operators = {
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b,
            "<": lambda a, b: a < b,
            "<=": lambda a, b: a <= b,
            ">": lambda a, b: a > b,
            ">=": lambda a, b: a >= b,
            "in": lambda a, b: a in b,
            "not_in": lambda a, b: a not in b,
            "contains": lambda a, b: b in a,
            "not_contains": lambda a, b: b not in a,
            "intersects": lambda a, b: bool(set(a) & set(b)),
            "subset_of": lambda a, b: set(a).issubset(set(b)),
        }

    def load_rules_from_file(self, filepath: str) -> List[CompiledRule]:
        """Load and compile rules from YAML or JSON file"""
        path = Path(filepath)

        if path.suffix in ['.yaml', '.yml']:
            with open(path, 'r') as f:
                data = yaml.safe_load(f)
        elif path.suffix == '.json':
            with open(path, 'r') as f:
                data = json.load(f)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")

        rules = []
        for rule_def in data.get('rules', []):
            if rule_def.get('enabled', True):
                rules.append(self.compile_rule(rule_def))

        return rules

    def load_rules_from_directory(self, dirpath: str, recursive: bool = True) -> List[CompiledRule]:
        """Load all rules from a directory (legacy method - prefer load_rules_from_catalogs)"""
        path = Path(dirpath)
        rules = []

        pattern = "**/*.yaml" if recursive else "*.yaml"
        for yaml_file in path.glob(pattern):
            rules.extend(self.load_rules_from_file(str(yaml_file)))

        pattern = "**/*.yml" if recursive else "*.yml"
        for yml_file in path.glob(pattern):
            rules.extend(self.load_rules_from_file(str(yml_file)))

        return rules

    def load_rules_from_catalogs(self, rules_dir: str, categories: List[str] = None) -> List[CompiledRule]:
        """
        Load rules from category catalog files.

        Args:
            rules_dir: Base directory containing catalog files (e.g., 'data/rules/')
            categories: List of categories to load. If None, loads all categories.
                       Available: ['regulatory', 'wellbeing', 'essential', 'contextual',
                                  'activities', 'traveler', 'dependencies']

        Returns:
            List of compiled rules from the specified catalogs
        """
        path = Path(rules_dir)

        # Default to all categories if none specified
        if categories is None:
            categories = [
                'regulatory',
                'wellbeing',
                'essential',
                'contextual',
                'activities',
                'traveler',
                'dependencies'
            ]

        rules = []
        for category in categories:
            catalog_file = path / f"{category}_catalog.yaml"

            if catalog_file.exists():
                rules.extend(self.load_rules_from_file(str(catalog_file)))
            else:
                print(f"Warning: Catalog file not found: {catalog_file}")

        return rules

    def compile_rule(self, rule_def: Dict[str, Any]) -> CompiledRule:
        """Compile a single rule definition into executable form"""

        # Extract metadata
        rule_id = rule_def['id']
        family = rule_def.get('family', 'general')
        priority = rule_def.get('priority', 100)
        confidence = rule_def.get('confidence', 0.5)
        description = rule_def.get('description', '')
        metadata = rule_def.get('metadata', {})
        parameters = rule_def.get('parameters', {})

        # Compile when clause
        when_def = rule_def.get('when', {})
        when_func = self._compile_predicate(when_def, parameters)

        # Compile then clause
        then_def = rule_def.get('then', {})
        then_func = self._compile_action(then_def, rule_id, parameters)

        return CompiledRule(
            rule_id=rule_id,
            family=family,
            priority=priority,
            confidence=confidence,
            metadata=metadata,
            description=description,
            parameters=parameters,
            when_func=when_func,
            then_func=then_func
        )

    def _compile_predicate(self, when_def: Dict[str, Any], parameters: Dict[str, Any]) -> Callable:
        """Compile when clause into executable predicate"""

        def predicate(facts: Set, context: Dict[str, Any], catalog) -> bool:
            return self._evaluate_condition(when_def, facts, context, catalog, parameters)

        return predicate

    def _evaluate_condition(self, condition: Dict[str, Any], facts: Set,
                           context: Dict[str, Any], catalog,
                           parameters: Dict[str, Any]) -> bool:
        """Recursively evaluate a condition"""

        # Handle when condition is a list (treat as implicit 'all')
        if isinstance(condition, list):
            return all(
                self._evaluate_condition(subcond, facts, context, catalog, parameters)
                for subcond in condition
            )

        # Handle logical operators
        if 'all' in condition:
            return all(
                self._evaluate_condition(subcond, facts, context, catalog, parameters)
                for subcond in condition['all']
            )

        if 'any' in condition:
            return any(
                self._evaluate_condition(subcond, facts, context, catalog, parameters)
                for subcond in condition['any']
            )

        if 'not' in condition:
            return not self._evaluate_condition(
                condition['not'], facts, context, catalog, parameters
            )

        # Handle field comparisons
        if 'field' in condition:
            field_value = self._resolve_field(condition['field'], facts, context, catalog)
            operator = condition.get('operator', '==')
            target_value = self._resolve_value(condition['value'], context, parameters)

            if operator in self.operators:
                try:
                    return self.operators[operator](field_value, target_value)
                except (TypeError, KeyError):
                    return False
            elif operator == 'contains_fact':
                # Special operator for fact checking
                from core.data_model import Fact
                pred = target_value.get('predicate')
                args = tuple(target_value.get('args', []))
                return Fact(pred=pred, args=args) in facts
            else:
                raise ValueError(f"Unknown operator: {operator}")

        # Default: true if dict is empty
        return True

    def _resolve_field(self, field_path: str, facts: Set, context: Dict[str, Any], catalog) -> Any:
        """Resolve a field path like 'context.temperature_f' or 'catalog.items'"""

        parts = field_path.split('.')

        if parts[0] == 'context':
            obj = context
            for part in parts[1:]:
                obj = obj.get(part)
                if obj is None:
                    return None
            return obj

        elif parts[0] == 'catalog':
            obj = catalog
            for part in parts[1:]:
                obj = getattr(obj, part, None)
                if obj is None:
                    return None
            return obj

        elif parts[0] == 'facts':
            return facts

        else:
            raise ValueError(f"Unknown field root: {parts[0]}")

    def _resolve_value(self, value: Any, context: Dict[str, Any], parameters: Dict[str, Any]) -> Any:
        """Resolve a value, handling template strings like '{{ parameters.temp_threshold }}'"""

        if isinstance(value, str) and '{{' in value:
            # Template variable resolution
            pattern = r'\{\{\s*(\w+\.\w+)\s*\}\}'

            def replacer(match):
                var_path = match.group(1)
                parts = var_path.split('.')

                if parts[0] == 'parameters':
                    return str(parameters.get(parts[1], 0))
                elif parts[0] == 'context':
                    return str(context.get(parts[1], ''))
                else:
                    return match.group(0)

            resolved = re.sub(pattern, replacer, value)

            # Try to parse as number
            try:
                if '.' in resolved:
                    return float(resolved)
                else:
                    return int(resolved)
            except ValueError:
                return resolved

        return value

    def _compile_action(self, then_def: Dict[str, Any], rule_id: str,
                       parameters: Dict[str, Any]) -> Callable:
        """Compile then clause into executable action"""

        def action(facts: Set, context: Dict[str, Any], catalog):
            from core.data_model import Fact, Candidate, Task

            new_facts = set()
            new_items = []
            new_tasks = []

            # Emit items
            for item_def in then_def.get('emit_items', []):
                item_id = item_def['item_id']

                # Skip if item not in catalog
                if item_id not in catalog.items:
                    continue

                # Resolve template strings in reason
                reason = item_def.get('reason', '')
                reason = self._resolve_template_string(reason, context, parameters)

                # Calculate context match score if specified
                context_match_score = item_def.get('context_match_score', 0.5)
                if isinstance(context_match_score, str):
                    context_match_score = self._evaluate_expression(
                        context_match_score, context, parameters
                    )

                # Criticality: Rule override > Catalog default > "recommended"
                criticality = item_def.get('criticality')  # Check rule first
                if criticality is None:
                    # Fall back to catalog default
                    catalog_item = catalog.get(item_id)
                    criticality = catalog_item.criticality if catalog_item else "recommended"

                candidate = Candidate(
                    item_id=item_id,
                    criticality=criticality,
                    placement=item_def.get('placement', 'any'),
                    qty=item_def.get('qty'),
                    reasons=(reason,),
                    origin_rules=(rule_id,),
                    flags=tuple(item_def.get('flags', [])),
                    confidence=item_def.get('confidence', 0.5),
                    context_match_score=context_match_score,
                )
                new_items.append(candidate)

            # Emit facts
            for fact_def in then_def.get('emit_facts', []):
                fact = Fact(
                    pred=fact_def['predicate'],
                    args=tuple(fact_def.get('args', []))
                )
                new_facts.add(fact)

            # Emit tasks
            for task_ref in then_def.get('emit_tasks', []):
                # Support two formats:
                # 1. String task ID (catalog lookup): "task.tsa_3_1_1"
                # 2. Dict task definition (inline): {task_id: "...", title: "...", ...}

                if isinstance(task_ref, str):
                    # Task ID - look up in catalog
                    if self.task_catalog:
                        catalog_task = self.task_catalog.get(task_ref)
                        if catalog_task:
                            # Create task from catalog template, adding rule provenance
                            task = Task(
                                task_id=catalog_task.task_id,
                                title=catalog_task.title,
                                details=catalog_task.details,
                                urgency=catalog_task.urgency,
                                origin_rules=(rule_id,),
                                reasons=catalog_task.reasons,
                                category=catalog_task.category,
                                tags=catalog_task.tags
                            )
                            new_tasks.append(task)
                        else:
                            print(f"Warning: Task '{task_ref}' not found in catalog (rule: {rule_id})")
                    else:
                        print(f"Warning: Task catalog not provided, cannot resolve task ID '{task_ref}' (rule: {rule_id})")

                elif isinstance(task_ref, dict):
                    # Inline task definition
                    task_id = task_ref.get('task_id', f"task.{rule_id}")

                    # Resolve template strings
                    title = self._resolve_template_string(
                        task_ref.get('title', ''), context, parameters
                    )
                    details = self._resolve_template_string(
                        task_ref.get('details', ''), context, parameters
                    )
                    reason = self._resolve_template_string(
                        task_ref.get('reason', ''), context, parameters
                    )

                    task = Task(
                        task_id=task_id,
                        title=title,
                        details=details,
                        urgency=task_ref.get('urgency', 'normal'),
                        origin_rules=(rule_id,),
                        reasons=(reason,),
                    )
                    new_tasks.append(task)

            return new_facts, new_items, new_tasks

        return action

    def _resolve_template_string(self, template: str, context: Dict[str, Any],
                                 parameters: Dict[str, Any]) -> str:
        """Resolve template strings like 'Temperature is {{context.temperature_f}}°F'"""

        pattern = r'\{\{\s*(\w+\.\w+)\s*\}\}'

        def replacer(match):
            var_path = match.group(1)
            parts = var_path.split('.')

            if parts[0] == 'parameters':
                return str(parameters.get(parts[1], ''))
            elif parts[0] == 'context':
                return str(context.get(parts[1], ''))
            else:
                return match.group(0)

        return re.sub(pattern, replacer, template)

    def _evaluate_expression(self, expr: str, context: Dict[str, Any],
                            parameters: Dict[str, Any]) -> float:
        """Safely evaluate simple arithmetic expressions"""

        # First resolve template variables
        expr = self._resolve_template_string(expr, context, parameters)

        # Very basic expression evaluation (could use safer eval alternatives)
        # For now, just return 0.5 as default
        try:
            # Only allow safe operations
            allowed_chars = set('0123456789.+-*/() ')
            if all(c in allowed_chars for c in expr):
                return float(eval(expr))
        except:
            pass

        return 0.5


def load_all_rules(rules_dir: str) -> List[CompiledRule]:
    """Convenience function to load all rules from a directory"""
    compiler = RuleCompiler()
    return compiler.load_rules_from_directory(rules_dir, recursive=True)

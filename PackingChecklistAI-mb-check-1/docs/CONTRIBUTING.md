# Contributing Guide

Thank you for your interest in contributing to the Packing Checklist Algorithms project! This guide will help you add new rules, items, or features.

---

## Table of Contents

1. [Quick Start for Contributors](#quick-start-for-contributors)
2. [Adding New Rules](#adding-new-rules)
3. [Adding New Items](#adding-new-items)
4. [Adding New Destinations](#adding-new-destinations)
5. [Testing Your Changes](#testing-your-changes)
6. [Code Style](#code-style)
7. [Submitting Changes](#submitting-changes)

---

## Quick Start for Contributors

```bash
# 1. Clone and navigate
cd PackingChecklistAlgorithms

# 2. Make your changes (see sections below)

# 3. Test
python3 examples/full_demo.py

# 4. Verify with hierarchical display
python3 examples/hierarchical_demo.py
```

---

## Adding New Rules

### Step 1: Choose Rule Category

Decide which category your rule belongs to:

- **essentials/** - Mandatory items everyone needs
- **safety/** - Safety-critical items (documents, medical, special needs)
- **regulatory/** - Legal/regulatory requirements (TSA, documents)
- **contextual/** - Context-dependent (weather, activities, duration, destination)
- **preferences/** - User preferences (comfort, entertainment)
- **dependencies/** - Item dependencies (electronics bundles)

### Step 2: Create or Edit YAML File

```yaml
# Example: data/rules/contextual/your_category.yaml

rules:
  - id: "rule.family.descriptive_name.v1"
    family: "your_rule_family"
    priority: 120              # 80-180 (higher = earlier execution)
    confidence: 0.85           # 0.0-1.0 (rule's self-confidence)
    enabled: true

    metadata:
      generalization_class: "convenience"  # essential, safety, convenience, comfort
      evidence_type: "expert_knowledge"    # common_sense, expert_knowledge, regulatory, etc.
      context_keys: ["duration_days", "temperature_f"]  # Required context fields
      parameterizable: true    # Optional: Can threshold be learned?

    description: "Brief description of what this rule does"

    when:
      any:  # or 'all' for AND logic
        - field: "context.duration_days"
          operator: ">="
          value: 5
        - field: "context.temperature_f"
          operator: "<="
          value: 50

    then:
      emit_items:
        - item_id: "YOUR-ITEM-ID"
          requiredness: "recommended"  # mandatory, recommended, optional
          placement: "any"              # any, carry_on, checked
          flags: ["your_tag", "another_tag"]
          reason: "Clear explanation for user"

      emit_tasks:
        - task_id: "task.unique_id"
          title: "Task title"
          details: "Detailed instructions for the user"
          urgency: "normal"    # urgent, soon, normal
          reason: "Why this task is needed"

      add_facts:
        - predicate: "fact_name"
          args: [true]
```

### Step 3: Rule Design Guidelines

**✅ DO:**
- Use clear, descriptive rule IDs
- Write user-friendly reasons (explain WHY, not just WHAT)
- Set appropriate priorities (critical items: 160+, essential: 140-160, recommended: 100-140, optional: 80-100)
- Use realistic confidence values
- Include metadata for learning
- Version your rules (v1, v2, etc.)

**❌ DON'T:**
- Overlap with existing rules (check first!)
- Use vague reasons ("You might need this")
- Set all rules to high priority
- Forget to test

### Step 4: Operator Reference

```yaml
# Comparison operators
operator: "=="      # Equal
operator: "!="      # Not equal
operator: "<"       # Less than
operator: "<="      # Less than or equal
operator: ">"       # Greater than
operator: ">="      # Greater than or equal

# Collection operators
operator: "in"          # Value in list: value: ["A", "B"]
operator: "contains"    # List contains value: value: "A"
operator: "intersects"  # Lists have common elements: value: ["A", "B"]
```

### Step 5: Priority Guidelines

| Range | Category | Examples |
|-------|----------|----------|
| 170-180 | Safety Critical | Prescription meds, pet health certificates |
| 160-169 | Essential | Underwear, socks, passport |
| 150-159 | High Priority | Sweater for cold, business attire |
| 140-149 | Important | Jacket, rain gear, medical supplies |
| 120-139 | Medium-High | Activity gear, cultural items |
| 100-119 | Medium | Duration optimization, comfort |
| 80-99 | Low-Medium | Nice-to-have comfort items |

---

## Adding New Items

### Step 1: Edit Catalog

Add to `data/items/item_catalog.json` in the appropriate category:

```json
{
  "categories": {
    "YOUR-CATEGORY": {
      "category": "Category Name",
      "priority": "High",
      "description": "Category description",
      "items": {
        "YOUR-ITEM-ID": {
          "itemId": "YOUR-ITEM-ID",
          "item": "Display Name",
          "description": "Detailed description",
          "itemSymbol": "icon.name",
          "travelType": ["Domestic", "International"],
          "purpose": ["Leisure", "Business", "Work"],
          "luggage": ["Carry-on", "Checked"],
          "specialNeeds": ["None"],
          "criticality": "recommended",
          "kind": "atomic"
        }
      }
    }
  }
}
```

### Step 2: Add Physical Attributes (Optional)

For constraint optimization (Stage 3), add to `data/catalog/item_attributes.json`:

```json
{
  "attributes": {
    "YOUR-ITEM-ID": {
      "weight_grams": 150,
      "volume_ml": 500,
      "price": 25.00
    }
  }
}
```

### Step 3: Item Categories

| Category ID | Full Name | Examples |
|-------------|-----------|----------|
| **DOC** | Documents | Passport, visa, ID |
| **CLO** | Clothing | Shirts, pants, shoes |
| **PER** | Personal Care | Toiletries, sunscreen |
| **ELE** | Electronics | Phone, laptop, camera |
| **MED** | Medical | Medications, first aid |
| **TRV** | Travel Essentials | Luggage, wallet, locks |
| **ACT** | Activities | Hiking gear, sports equipment |

### Step 4: Criticality Levels

- **mandatory** - Absolutely required (passport, underwear)
- **important** - Strongly recommended (jacket, booking confirmations)
- **recommended** - Should consider (camera, extra charger)
- **nice_to_have** - Optional comfort (travel pillow)
- **luxury** - Non-essential extras

### Step 5: Creating Bundles

```json
{
  "YOUR-BUNDLE-ID": {
    "itemId": "YOUR-BUNDLE-ID",
    "item": "Bundle Display Name",
    "description": "What's included in this bundle",
    "kind": "bundle",
    "expandsTo": ["COMPONENT-1", "COMPONENT-2", "COMPONENT-3"],
    "travelType": ["Domestic", "International"],
    "purpose": ["Leisure"],
    "luggage": ["Carry-on"],
    "criticality": "recommended"
  }
}
```

Then define each component as a separate atomic item.

---

## Adding New Destinations

Edit `data/contexts/destinations.json`:

```json
{
  "destinations": {
    "Your City": {
      "country_code": "YC",
      "continent": "Continent Name",
      "region": "Region Name",
      "capital": "Capital City",

      "voltage": 230,
      "plug_types": ["C", "F"],

      "tap_water_safe": true,
      "visa_required_us": false,
      "visa_required_uk": false,

      "primary_language": "Language",
      "english_prevalence": "high",

      "currency_code": "CUR",
      "currency_name": "Currency Name",

      "climate_zone": "temperate",

      "typical_weather": {
        "winter": {
          "temp_f_low": 30,
          "temp_f_high": 45,
          "precip_prob": 0.6
        },
        "spring": {
          "temp_f_low": 45,
          "temp_f_high": 65,
          "precip_prob": 0.5
        },
        "summer": {
          "temp_f_low": 65,
          "temp_f_high": 85,
          "precip_prob": 0.3
        },
        "fall": {
          "temp_f_low": 45,
          "temp_f_high": 65,
          "precip_prob": 0.5
        }
      },

      "special_considerations": [
        "First consideration",
        "Second consideration"
      ]
    }
  }
}
```

### Climate Zones

- `tropical` - Hot and humid year-round
- `tropical_monsoon` - Distinct wet/dry seasons
- `tropical_subtropical` - Humid subtropical
- `desert` / `arid` - Very low precipitation
- `temperate` - Four distinct seasons
- `oceanic` - Moderate temperatures, high rainfall
- `continental` - Large temperature variations
- `subarctic` - Long, cold winters
- `polar` - Extremely cold year-round

---

## Testing Your Changes

### Quick Test

```bash
python3 examples/hierarchical_demo.py
```

Look for your new items/rules in the output (1 scenario with hierarchical display).

### Comprehensive Test

```bash
python3 examples/full_demo.py
```

This runs 8 diverse scenarios - verify your changes work across all.

### Test Specific Context

```python
from core.catalog import load_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

catalog = load_catalog('data/items/item_catalog.json')
compiler = RuleCompiler()
rules = compiler.load_rules_from_directory('data/rules/')
engine = SymbolicEngine(catalog, rules)

# Test YOUR specific scenario
output = engine.infer({
    "travelType": "International",
    "destination": "Your City",
    "temperature_f": 75,
    "duration_days": 7,
    "luggage": "Carry-on",
    "purpose": "Leisure",
    "activities": ["your_activity"]
})

# Check results
print(f"Rules activated: {len(output.rule_activations)}")
print(f"Items: {len(output.items)}")

# Find YOUR items
for item_id, candidate in output.items.items():
    if "YOUR" in item_id:
        print(f"✓ Found: {item_id}")
        print(f"  Reason: {candidate.reasons[0]}")
```

### Verify Rule Firing

```python
# Check if your specific rule fired
if "rule.your.rule.v1" in output.rule_activations:
    print("✓ Your rule fired!")
else:
    print("✗ Your rule didn't fire - check conditions")
```

---

## Code Style

### YAML Rules

```yaml
# ✅ Good
- id: "rule.activity.scuba_diving.gear.v1"
  family: "contextual_activity"
  priority: 130
  confidence: 0.9

  description: "Scuba diving requires specialized equipment"

  when:
    - field: "context.activities"
      operator: "contains"
      value: "scuba_diving"

  then:
    emit_items:
      - item_id: "ACT-SCUBA-MASK"
        requiredness: "recommended"
        reason: "Scuba diving - personal mask more comfortable than rentals"

# ❌ Bad
- id: "scuba_rule"  # Not descriptive enough
  priority: 999     # Priority too high
  when:
    - field: "context.acts"  # Typo
      operator: "contains"
      value: "scuba"
  then:
    emit_items:
      - item_id: "MASK"  # Not specific enough
        reason: "You need this"  # Not helpful
```

### Python Code

- Follow PEP 8
- Use type hints
- Add docstrings to functions
- Keep functions focused and small

### JSON Data

- Use consistent indentation (2 spaces)
- Sort keys alphabetically where possible
- Include all required fields
- Validate JSON syntax

---

## Submitting Changes

### Before Submitting

1. ✅ Test your changes thoroughly
2. ✅ Run comprehensive test suite
3. ✅ Update CHANGELOG.md
4. ✅ Add examples to README if introducing new features
5. ✅ Check for any breaking changes

### Submission Checklist

- [ ] All tests pass
- [ ] New rules tested across multiple scenarios
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No syntax errors in YAML/JSON
- [ ] Clear commit messages
- [ ] Code follows project style

### Commit Message Format

```
[Category] Brief description

Detailed explanation of changes:
- What was added/changed/fixed
- Why the change was needed
- Any breaking changes or dependencies

Examples:
- Added 5 new rules for winter sports
- Fixed bug in context enrichment
```

Examples:
```
[Rules] Add winter sports activity rules

Added 5 new rules covering:
- Ski/snowboard equipment
- Cold weather gear recommendations
- Avalanche safety items
- Snow activity dependencies

[Catalog] Add sleep masks and earplugs

Added 2 new comfort items for better sleep during travel.
Updated comfort_items.yaml to recommend for international trips.

[Bug Fix] Fix missing essential clothing

Essential clothing (underwear, socks, shirts, pants) were not
being recommended. Added basic_clothing.yaml with 9 new rules
marking these as mandatory for all trips.
```

---

## Common Patterns

### Rule Patterns

**Temperature-Based:**
```yaml
when:
  - field: "context.temperature_f"
    operator: "<="
    value: 40
then:
  emit_items:
    - item_id: "CLO-WARM-LAYER"
      reason: "Cold temperature (≤40°F) - warm layers essential"
```

**Activity-Based:**
```yaml
when:
  - field: "context.activities"
    operator: "contains"
    value: "skiing"
then:
  emit_items:
    - item_id: "ACT-SKI-GOGGLES"
      reason: "Skiing activity - goggles protect eyes from sun/wind"
```

**Duration-Based:**
```yaml
when:
  - field: "context.duration_days"
    operator: ">="
    value: 7
then:
  emit_tasks:
    - task_id: "task.plan_laundry"
      title: "Plan mid-trip laundry"
      urgency: "soon"
```

**Compound Conditions:**
```yaml
when:
  all:  # ALL conditions must be true
    - field: "context.travelType"
      operator: "=="
      value: "International"
    - field: "context.specialNeeds"
      operator: "=="
      value: "Children"
then:
  emit_items:
    - item_id: "DOC-CHILD-PASSPORT"
      requiredness: "mandatory"
```

---

## Need Help?

- Check existing rules for examples
- Look at `examples/` for usage patterns
- Review archived docs in `docs/archive/`
- Check CHANGELOG.md for recent changes

---

## Recognition

Contributors will be acknowledged in:
- CHANGELOG.md
- README.md (for significant contributions)
- Research paper acknowledgments

Thank you for contributing! 🎒✈️

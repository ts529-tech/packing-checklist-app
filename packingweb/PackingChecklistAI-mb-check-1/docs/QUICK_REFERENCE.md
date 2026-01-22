# Quick Reference Card

Fast lookup for common tasks and system information.

---

## 🚀 Quick Commands

```bash
# Run full demo (8 diverse scenarios)
python3 examples/full_demo.py

# Run hierarchical display demo (1 scenario with fancy UI)
python3 examples/hierarchical_demo.py
```

---

## 📊 System Stats (v1.0.0)

```
Rules:        98 across 12 families
Items:        91 across 7 categories
Bundles:      4 (11 components)
Destinations: 11 with rich metadata
Test Scenarios: 8 (all passing)
```

---

## 📁 Key Files

```
data/items/item_catalog.json              # 91 items
data/items/item_attributes.json           # Weights, volumes, prices
data/contexts/destinations.json            # 11 destinations

data/rules/essentials/basic_clothing.yaml     # 9 rules
data/rules/safety/documents.yaml              # 3 rules
data/rules/safety/medical.yaml                # 11 rules
data/rules/safety/special_needs.yaml          # 10 rules
data/rules/regulatory/tsa_liquids.yaml        # 3 rules
data/rules/contextual/weather_rules.yaml      # 5 rules
data/rules/contextual/activity_rules.yaml     # 16 rules
data/rules/contextual/duration_rules.yaml     # 12 rules
data/rules/contextual/destination_rules.yaml  # 17 rules
data/rules/preferences/comfort_items.yaml     # 17 rules
data/rules/dependencies/electronics_bundles.yaml  # 7 rules

src/core/data_model.py         # Data structures
src/core/catalog.py            # Catalog loading
src/core/display.py            # Hierarchical display
src/engine/inference.py        # Forward-chaining engine
src/engine/context_enricher.py # Context expansion
src/rules/compiler.py          # YAML → Python
```

---

## 🔧 Basic Usage

```python
from core.catalog import load_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

# Load
catalog = load_catalog('data/items/item_catalog.json')
compiler = RuleCompiler()
rules = compiler.load_rules_from_directory('data/rules/')
engine = SymbolicEngine(catalog, rules)

# Infer
output = engine.infer({
    "travelType": "International",
    "destination": "Iceland",
    "temperature_f": 42,
    "duration_days": 5,
    "luggage": "Carry-on",
    "purpose": "Leisure",
    "activities": ["photography", "hiking"]
})

# Display
from core.display import HierarchicalDisplay
display = HierarchicalDisplay(catalog)
display.print_hierarchical_items(output.items)
```

---

## 📝 Add a Rule (Fast)

```yaml
# data/rules/your_category/your_file.yaml
rules:
  - id: "rule.family.name.v1"
    family: "your_family"
    priority: 120
    confidence: 0.85
    description: "What this rule does"
    when:
      - field: "context.your_field"
        operator: ">="
        value: 5
    then:
      emit_items:
        - item_id: "YOUR-ITEM-ID"
          requiredness: "recommended"
          reason: "Why user needs this"
```

---

## 🎯 Priorities

```
170-180: Safety Critical (pets, prescriptions)
160-169: Essential (underwear, passport)
150-159: High (sweater, business attire)
140-149: Important (jacket, medical)
120-139: Medium-High (activities, culture)
100-119: Medium (duration, comfort)
80-99:   Low (nice-to-have)
```

---

## 🔑 Context Fields

```python
# Core
travelType        # "Domestic" | "International"
destination       # "Iceland", "Japan", etc.
duration_days     # 1, 3, 7, 14, etc.
luggage           # "Personal" | "Carry-on" | "Checked"
purpose           # "Leisure" | "Business" | "Work"
activities        # ["hiking", "beach", "photography"]
specialNeeds      # "None" | "Children" | "Pet" | "Medical" | "Pregnant"

# Weather
temperature_f     # Degrees Fahrenheit
precip_prob       # 0.0-1.0 (probability of rain)

# Derived (from enricher)
temp_category     # "freezing" | "cold" | "mild" | "warm" | "hot"
duration_category # "overnight" | "weekend" | "week" | "long" | "extended"
climate_zone      # "tropical" | "temperate" | "arctic" | etc.
destination_voltage  # 100, 120, 230, etc.
tap_water_safe    # true | false
visa_required     # true | false
```

---

## 🏷️ Item Categories

```
DOC - Documents (6)
CLO - Clothing (18)
PER - Personal Care (16)
ELE - Electronics (18)
MED - Medical (8)
TRV - Travel Essentials (16)
ACT - Activities (9)
```

---

## 📦 Requiredness Levels

```
mandatory    # Must pack (passport, underwear)
recommended  # Should pack (jacket, charger)
optional     # Nice to have (pillow, books)
```

---

## ⚡ Operators

```yaml
operator: "=="         # Equal
operator: "!="         # Not equal
operator: "<"          # Less than
operator: "<="         # Less than or equal
operator: ">"          # Greater than
operator: ">="         # Greater than or equal
operator: "in"         # Value in list
operator: "contains"   # List contains value
operator: "intersects" # Lists overlap
```

---

## 📋 Rule Families

```
essentials_clothing        (9)  - Basic clothes
safety_special_needs      (10) - Children, pets, pregnancy
safety_medical            (11) - Health, prescriptions
regulatory_documents       (3) - Passport, visa, ID
regulatory_tsa             (3) - TSA compliance
contextual_weather         (5) - Temperature-based
contextual_activity       (16) - Hiking, beach, business
contextual_duration       (12) - Trip length
contextual_destination    (17) - Cultural, power, language
preferences_comfort       (17) - Pillows, entertainment
dependency_electronics     (7) - Camera, laptop bundles
activity_inference         (1) - Inferred activities
```

---

## 🧪 Test Specific Context

```python
output = engine.infer({
    "travelType": "International",
    "destination": "Japan",
    "temperature_f": 40,
    "duration_days": 5,
    "luggage": "Carry-on",
    "purpose": "Business",
    "activities": ["meetings"]
})

# Check YOUR rule
if "rule.your.rule.v1" in output.rule_activations:
    print("✓ Fired!")

# Check YOUR item
if "YOUR-ITEM-ID" in output.items:
    item = output.items["YOUR-ITEM-ID"]
    print(f"✓ Recommended: {item.reasons[0]}")
```

---

## 🐛 Debug Tips

```python
# See all activated rules
for rule_id, count in output.rule_activations.items():
    print(f"{rule_id}: {count}")

# See all recommended items
for item_id, candidate in output.items.items():
    print(f"{item_id}: {candidate.requiredness}")
    print(f"  Rules: {candidate.origin_rules}")
    print(f"  Reason: {candidate.reasons[0] if candidate.reasons else 'N/A'}")

# See derived properties
print(output.derived)

# See inferred facts
for fact in output.facts:
    print(fact)
```

---

## 📈 Typical Output

```
Rules activated: 40-70
Items recommended: 30-50
  Mandatory: 3-7
  Recommended: 25-35
  Optional: 10-15
Tasks generated: 40-50
  Urgent: 5-15
  Soon: 15-25
  Normal: 15-25
```

---

## 🔍 Find Examples

```bash
# Find all rules that recommend an item
grep -r "YOUR-ITEM-ID" data/rules/

# Find all rules in a family
grep -r "family_name" data/rules/

# Find temperature-based rules
grep -r "temperature_f" data/rules/

# Find all mandatory items
grep -r "requiredness: \"mandatory\"" data/rules/
```

---

## 📚 Documentation

```
README.md          - Complete system documentation
CHANGELOG.md       - Version history
CONTRIBUTING.md    - How to contribute
PROJECT_STATUS.md  - Current status and metrics
QUICK_REFERENCE.md - This file
docs/archive/      - Historical documentation
```

---

## ⚙️ Performance

```
Inference:        <100ms
Memory:           <50MB
Rule compilation: <200ms
Catalog loading:  <50ms
```

---

## 🎓 Research Context

```
Stage 1: Seed Generator        ✅ COMPLETE
Stage 2: Preference Learning   ⏳ PLANNED
Stage 3: Constraint Optimizer  ⏳ PLANNED
```

---

## 🆘 Common Issues

**Issue:** Rule not firing
**Fix:** Check `when` conditions match your test context

**Issue:** Item not showing
**Fix:** Check item exists in item_catalog.json

**Issue:** Wrong bundle expansion
**Fix:** Check `expandsTo` field and component item IDs

**Issue:** Test failing
**Fix:** Run `python3 examples/full_demo.py` to see details

---

## 📞 Help

See full documentation in:
- README.md (comprehensive guide)
- CONTRIBUTING.md (adding features)
- docs/archive/ (detailed historical docs)

---

**Version:** 1.0.0 | **Stage:** Seed Generator Complete ✅

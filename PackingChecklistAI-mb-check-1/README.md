# Packing Checklist Algorithms

**A symbolic AI system for intelligent, personalized travel packing recommendations**

The core of this system is a **forward-chaining inference engine** that encodes expert travel knowledge as declarative YAML rules. This symbolic AI approach provides:

- **Explainable Reasoning**: Every recommendation traces back to explicit rules with human-readable justifications
- **Knowledge Representation**: 227 hand-crafted rules encode travel expertise across essentials, safety, regulations (TSA/FAA), destinations, activities, demographics, and preferences
- **Priority-Based Execution**: Rules fire in order of priority (80-200), with regulatory rules (175-200) executing first
- **Cascading Logic**: Rules can emit facts into working memory, enabling multi-step inference chains (e.g., "selecting camera → infers photography activity → triggers memory cards")
- **Context-Aware Reasoning**: Rules evaluate user context (destination, weather, activities, special needs, demographics) to make targeted recommendations
- **Provenance Tracking**: Each item recommendation includes confidence scores, rule support counts, and triggering rule families
- **Centralized Catalogs**: Both items (378) and tasks (134) use centralized JSON catalogs for maintainability and extensibility
- **Multi-Select Inputs**: Supports multiple special needs and activities simultaneously with fact-based rule evaluation
- **Global Destination Coverage**: 285 cities across 42 countries with accurate climate and electrical data

---

## Key Features

- **227 Production-Ready Rules** across 7 rule categories, organized in consolidated catalog files
- **378-Item Catalog** across 7 categories with full metadata and TSA compliance flags
- **134-Task Catalog** organized into 9 categories with tags for filtering and search
- **285 Global Destinations** with 8-attribute schema (climate, electrical, geographic data)
- **Complete TSA Compliance** - 54 rules covering all major TSA/FAA regulations
- **14 User Inputs** with auto-derivation of travel type and weather
- **Multi-Select Support** for special needs and activities
- **Hierarchical Item Display** with display grouping
- **Context Enrichment** from minimal user input (city names → country, climate, weather)
- **Forward-Chaining Inference** with priority-based rule execution (80-200)
- **Hybrid Task System** supports both catalog references and inline dynamic tasks
- **Comprehensive Testing** across 8 diverse travel scenarios

---

## Quick Start

### Installation

```bash
# Clone repository
cd PackingChecklistAlgorithms

# Install dependencies (if any)
# No external dependencies required - uses Python standard library
```

### Run Examples

```bash
# Full demo - 8 diverse travel scenarios
python3 examples/full_demo.py

# Hierarchical display demo - 1 scenario with fancy UI
python3 examples/hierarchical_demo.py
```

### Basic Usage

```python
from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

# Load data
catalog = load_catalog('data/items/item_catalog.json')
task_catalog = load_task_catalog('data/tasks/task_catalog.json')

# Compile rules with task catalog
compiler = RuleCompiler(task_catalog=task_catalog)
rules = compiler.load_rules_from_catalogs('data/rules/')

# Create engine
engine = SymbolicEngine(catalog, rules)

# Generate checklist (NEW INPUT SCHEMA)
output = engine.infer({
    "origin": "New York",              # City name (auto-derives travelType)
    "destination": "Tokyo",            # City name (auto-derives weather, voltage)
    "travel_date": "2026-06-15",       # Auto-derives weather from destination + date
    "duration_days": 5,
    "luggage": "Carry-On",             # User-friendly values
    "purpose": "Leisure Trip",         # User-friendly values
    "activities": ["Hiking", "Photography"],  # Multi-select
    "gender": "Male",                  # Demographics
    "age": 35,                         # Demographics
    "accommodation": "Hotel or Resort" # Accommodation type
})

# Results
print(f"Items: {len(output.items)}")      # ~60-70 items
print(f"Tasks: {len(output.tasks)}")      # ~30-40 tasks
print(f"Rules activated: {len(output.rule_activations)}")  # ~80-100 rules
```

---

## Architecture

### System Design

```
User Input (14 fields, user-friendly)
    ↓
Input Normalizer (map user values → internal format)
    ↓
Context Enricher (derive travelType, weather from inputs)
    ↓
Forward-Chaining Inference (227 rules, priority 80-200)
    ├─→ Item Catalog Lookup (378 items)
    └─→ Task Catalog Lookup (134 tasks)
    ↓
TSA Compliance Validation (54 TSA/FAA rules)
    ↓
Candidate Merging & Deduplication
    ↓
Hierarchical Display (grouped by display_group)
    ↓
Personalized Checklist (Items + Tasks + TSA Warnings)
```

### User Input Schema

**14 User Inputs:**

| Field | Type | Example Values | Description |
|-------|------|----------------|-------------|
| `origin` | string | "New York", "London" | Origin city (for travel type derivation) |
| `destination` | string | "Japan", "France" | Destination city/country |
| `travel_date` | ISO date | "2026-06-15" | Travel date (for weather derivation) |
| `duration_days` | integer | 5 | Trip duration in days |
| `purpose` | string | "Leisure Trip", "Business Trip", "Family Visit", "Adventure Trip" | Trip purpose |
| `luggage` | string | "Personal Item", "Carry-On", "Checked Baggage" | Luggage type |
| `special_needs` | array | ["Medical Needs", "With Infant", "Athlete Equipment"] | Multi-select special needs (9 options) |
| `activities` | array | ["Hiking", "Water Sports", "Business Events"] | Multi-select activities (9 categories) |
| `accommodation` | string | "Hotel or Resort", "Short-Term Rental", "With Family or Friends" | Accommodation type |
| `gender` | string | "Male", "Female" | Gender (optional) |
| `age` | integer | 35 | Age in years (optional) |

**Auto-Derived Fields:**
- `travelType`: "International" or "Domestic" (from origin + destination country codes)
- `temperature_f`: Average temperature (from travel_date + destination seasonal data)
- `precip_prob`: Precipitation probability (from travel_date + destination)

**Special Needs Options (Multi-Select):**
- Medical Needs
- Accessibility Needs
- Pregnancy Needs
- With Infant
- With Child
- With Pet
- Athlete Equipment
- Service Animal
- Senior Citizen

**Activity Categories (Multi-Select):**
- Hiking
- Camping
- Snow Sports
- Water Sports
- Business Events
- Fitness Activities
- Photography
- Weddings or Ceremonies
- Wildlife & Nature

### Directory Structure

```
PackingChecklistAlgorithms/
├── data/
│   ├── items/
│   │   ├── item_catalog.json             # 378 items, 7 categories
│   │   └── item_attributes.json          # Physical properties (for Stage 3)
│   ├── tasks/
│   │   └── task_catalog.json             # 134 tasks, 9 categories
│   ├── rules/                            # 227 declarative rules (7 catalog files)
│   │   ├── regulatory_catalog.yaml       # 54 rules - TSA/FAA compliance & documents
│   │   ├── wellbeing_catalog.yaml        # 47 rules - Health, safety & accessibility
│   │   ├── essential_catalog.yaml        # 24 rules - Universal needs (clothing, care)
│   │   ├── contextual_catalog.yaml       # 37 rules - Weather, destination, duration
│   │   ├── activities_catalog.yaml       # 28 rules - Activity-specific gear
│   │   ├── traveler_catalog.yaml         # 30 rules - Demographics & preferences
│   │   ├── dependencies_catalog.yaml     # 7 rules - Item bundling (electronics)
│   │   ├── rule_overview.txt             # Human-readable rule guide
│   │   ├── RULES_INDEX.txt               # Detailed rule documentation
│   │   └── _archive_legacy_files/        # Original 48 rule files (archived)
│   └── contexts/
│       └── destinations.json             # 285 destinations with 8-attribute schema
│
├── src/
│   ├── core/
│   │   ├── data_model.py                 # Data structures (Item, Candidate, Task)
│   │   ├── catalog.py                    # Catalog loading utilities
│   │   └── display.py                    # Hierarchical display with grouping
│   ├── engine/
│   │   ├── inference.py                  # Forward-chaining inference engine
│   │   ├── context_enricher.py           # Weather/travelType derivation
│   │   └── input_normalizer.py           # User-friendly → internal mapping
│   ├── rules/
│   │   └── compiler.py                   # YAML → Python rule compiler
│   └── utils/
│       ├── eligibility.py                # Item filtering utilities
│       └── fact_helpers.py               # Fact manipulation helpers
│
├── examples/
│   ├── full_demo.py                      # Comprehensive demo (8 scenarios)
│   └── hierarchical_demo.py              # UI demo with grouped display
│
└── docs/
    ├── QUICK_REFERENCE.md                # Quick lookup guide
    ├── CONTRIBUTING.md                   # Contribution guidelines
    └── archive/                          # Historical documentation
```

---

## Data Assets

### Item Catalog (378 Items)

**Categories:**
- **DOC** (21 items): Passport, Visa, ID, Insurance, Vaccination records, Booking confirmations, Emergency contacts, Global Entry/TSA PreCheck card, Dive certification, Medical history, etc.
- **CLO** (44 items): Underwear, Socks, Shirts, Pants, Jackets, Shoes, Weather gear, Sleepwear, Compression socks, Dress clothes, Formal wear, Water shoes, Wetsuit, Rash guard, etc.
- **PER** (45 items): Toiletries, Sunscreen, Contacts, Deodorant, Dental care, Grooming (gender-specific), Skincare, Makeup, Hair care, Orthopedic insoles, Mask defogger, etc.
- **ELE** (48 items): Phone, Laptop, Camera, Chargers, Adapters, Power banks, Battery case, Headphones, Portable speakers, E-readers, CPAP, Glucose monitor, Nebulizer, Dive computer, Baby monitor, Breast pump, Assistive listening devices, etc.
- **MED** (54 items): Prescriptions, OTC meds, First aid, Masks, Sanitizer, Vitamins, Baby formula, Thermometer, Accessibility aids, EpiPen, Insulin cooler, Pet medications, Prenatal vitamins, Baby sunscreen, Wheelchair repair kit, Adaptive utensils, Communication cards, etc.
- **TRV** (86 items): Luggage, Wallet, Cash, Locks, TSA quart bag, Packing cubes, Toiletry bag, Reusable bags, Host gift, Travel pillow, Pet supplies (food, bed, toys, records, cooling vest), Baby supplies (bottles, diapers, changing pad, nail clipper, teething toys), Pregnancy pillow, etc.
- **ACT** (78 items): Hiking gear, Camping equipment (tent, sleeping bag, stove), Snow sports gear, Water sports equipment (snorkel, swim goggles), Gym clothes, Wedding attire, Photography equipment, Athlete training gear, Safari supplies, etc.

**Item Properties (16 attributes):**
- Core identity (4): item_id, name, description, category_id
- Display (3): item_symbol (SF symbols), price, display_group
- Regulatory/safety (2): flags, placement
- Optimization - Stage 3 (3): weight_grams, volume_ml, criticality
- Learning - Stage 2 (4): usage_frequency, personalization_axis, substitute_group, multi_purpose

**Criticality Levels (3-level system):**
- **mandatory** (🔴🧳): Critical items you must bring
- **recommended** (🟡🧳): Strongly suggested items
- **optional** (🟢🧳): Nice-to-have comfort items

**Design:**
- All items are atomic (no bundles)
- Hierarchical display using display_group metadata
- Consistent snake_case naming throughout
- Criticality defaults in catalog, rules can override per context
- Consistent 3-level criticality system across catalog, rules, engine, and display layer

### Task Catalog (134 Tasks)

**Categories:**
- **tsa_compliance** (38 tasks): TSA 3-1-1 rule, electronics screening, sharp objects, firearms, food restrictions
- **documents** (4 tasks): Visa verification, vaccination requirements, emergency contacts, international travel documentation
- **medical** (9 tasks): Prescription verification, health insurance, vaccinations, water safety, malaria prophylaxis, senior medical clearance
- **weather** (3 tasks): Cold weather prep, hot weather clothing
- **cultural** (2 tasks): Cultural dress codes, easy-remove shoes for temples
- **clothing** (8 tasks): Extra clothes for long trips, layering strategies, laundry planning
- **duration** (1 task): Duration-specific packing optimization
- **special_needs** (6 tasks): Children, pets, pregnancy, mobility, dietary restrictions
- **other** (33 tasks): Power adapters, translation apps, currency exchange, altitude preparation, hotel amenities, rental check-in, etc.

**Task Properties:**
- **task_id**: Unique identifier (e.g., "task.tsa_3_1_1")
- **title**: Short task description
- **details**: Detailed instructions
- **urgency**: "urgent" | "soon" | "normal"
- **reason**: Explanation for why task is needed
- **category**: Task category for filtering
- **tags**: Array of tags for search and filtering

**Urgency Levels (3-level system):**
- **urgent** (🔴📋): Complete immediately before trip
- **soon** (🟡📋): Complete within a week of trip
- **normal** (🟢📋): Complete when convenient

**Architecture:**
- **Centralized catalog** - Single source of truth for all task content
- **Hybrid system** - Rules can reference catalog tasks OR define inline dynamic tasks
- **Rich metadata** - Categories and tags enable filtering, search, and preference learning
- **Stage 2 ready** - Structured data supports user preference tracking and task completion analytics
- **Consistent 3-level urgency system** across catalog, rules, engine, and display layer

### Rules (227 Active Rules)

**Rule Categories (Input-Driven Organization):**

| Category | Rules | Priority | Triggered By |
|----------|-------|----------|--------------|
| **regulatory** | 54 | 175-200 | luggage, origin/destination |
| **wellbeing** | 47 | 125-185 | special_needs (multi-select) |
| **essential** | 24 | 140-165 | duration_days > 0 |
| **contextual** | 37 | 105-195 | destination, travel_date, duration, accommodation |
| **activities** | 28 | 120-145 | activities (multi-select) |
| **traveler** | 30 | 105-125 | gender, age, special_needs |
| **dependencies** | 7 | 80-100 | other items |

**Detailed Breakdown:**

**Regulatory (54 rules)** - Legal and TSA/FAA compliance
- TSA Liquids (5), Sharp Objects (3), Sports Equipment (3), Powders (2)
- TSA Aerosols (4), Electronics (5), Firearms (5), Food (6)
- TSA PreCheck (4), Travel Documents (8)

**Wellbeing (47 rules)** - Health, safety, special needs
- Basic Medical (13), Critical Medical Conditions (5), Medical Comfort (1)
- Accessibility (3), Service Animal (6)
- Children Care (2), Infant Care (4), Pregnancy (1), Pet Travel (3)

**Essential (24 rules)** - Everyone needs, every trip
- Basic Clothing (11), Personal Care (5), Travel Essentials (8)

**Contextual (37 rules)** - Trip-specific context
- Weather: Hot (1), Cold (3), Rainy (1)
- Destination: International (10)
- Duration: Short (2), Medium (5), Long (2)
- Accommodation: Hotel (4), Rental (4), Family/Friends (2)

**Activities (28 rules)** - Activity-specific gear
- Outdoor: Hiking (1), Camping (3), Water Sports (7), Snow Sports (3), Wildlife (1)
- Fitness: Gym (2), Athlete Equipment (5)
- Events: Business (2), Weddings (3), Photography (1)

**Traveler (30 rules)** - Demographics and preferences
- Gender: Men's Grooming (3), Women's Grooming (1)
- Age Groups: Infant (1), Child (1), Teen/Young Adult (2), Adult (1), Senior (3)
- Preferences: Comfort Items (18)

**Dependencies (7 rules)** - Item bundling logic
- Electronics Bundles (7)

**Rule Distribution by Priority:**
- **175-200** (Regulatory): 54 rules - TSA compliance, travel documents
- **160-185** (Safety Critical): 47 rules - Medical, special needs, infant care, accessibility
- **140-165** (High): 24 rules - Essential clothing, personal care
- **120-145** (Medium-High): 65 rules - Weather, destinations, activities
- **105-125** (Medium): 30 rules - Demographics, preferences, comfort
- **80-100** (Low): 7 rules - Dependencies

**Rule Coverage:**
- 70% of catalog items (263/378) covered by rules
- All critical essentials (phone, wallet, passport, underwear) have rules
- Complete TSA/FAA regulatory compliance across 54 rules
- Comprehensive medical coverage (CPAP, diabetes, respiratory, allergies)
- Complete special needs coverage (pet, pregnancy, infant, accessibility, service animals)
- Full water sports coverage (scuba diving, swimming, beach activities)

### Destinations (285)

**Simplified 8-Attribute Schema:**
- **city**: City name (e.g., "Tokyo", "New York")
- **region**: State/prefecture/region (e.g., "Kanto", "New York")
- **country**: Country name (e.g., "Japan", "United States")
- **climate_zone**: Climate classification (tropical, temperate, arid, continental, polar)
- **typical_weather**: Seasonal temperature (F) and precipitation probability (winter/spring/summer/fall)
- **voltage**: Electrical voltage (100-240V)
- **frequency_hz**: Electrical frequency (50/60 Hz)
- **plug_types**: Electrical plug types (A, B, C, D, E, F, G, etc.)

**Coverage:**
- **United States**: 243 cities across all 50 states
- **International**: 42 cities across 41 countries (all continents)
- **Climate Zones**: All major climate zones represented (tropical, temperate, arid, continental, polar)
- **Electrical Standards**: Complete voltage and plug type data for accurate adapter recommendations

---

## Input Processing Pipeline

### 1. Input Normalization

User-friendly values are mapped to internal representations:

```python
# User provides
{
    "purpose": "Business Trip",           # User-friendly
    "luggage": "Carry-On",                # User-friendly
    "special_needs": ["With Infant", "Medical Needs"],  # Multi-select
    "activities": ["Water Sports"]        # Multi-select category
}

# System normalizes to
{
    "purpose": "Business",                # Internal value
    "luggage": "Carry-on",                # Internal value
    "specialNeeds": "Medical",            # Primary (highest priority)
    "all_special_needs": ["Infant", "Medical"],  # All selections stored
    "activities": ["swimming", "snorkeling", "diving", "kayaking", "surfing"]  # Expanded
}

# Facts emitted
has_special_need("Infant")
has_special_need("Medical")
```

### 2. Context Enrichment

Auto-derive fields from user inputs:

```python
# User provides
{
    "origin": "New York",
    "destination": "Tokyo",
    "travel_date": "2026-02-15"
}

# System derives
{
    "travelType": "International",        # From origin/destination country codes
    "temperature_f": 43,                  # From travel_date + destination (Feb = winter in Japan)
    "precip_prob": 0.3                    # From seasonal weather data
}
```

### 3. Multi-Select Fact-Based Rules

Rules check for facts instead of single context values:

```yaml
# OLD (single special need)
when:
  - field: "context.specialNeeds"
    operator: "=="
    value: "Children"

# NEW (multi-select via facts)
when:
  - field: "facts"
    operator: "contains_fact"
    value:
      predicate: "has_special_need"
      args: ["Children"]
```

---

## Usage Examples

### Example 1: New Input Schema

```python
output = engine.infer({
    "origin": "Los Angeles",               # NEW: Origin city
    "destination": "Miami",
    "travel_date": "2026-07-20",           # NEW: Auto-derives weather
    "duration_days": 3,
    "luggage": "Carry-On",                 # User-friendly value
    "purpose": "Leisure Trip",             # User-friendly value
    "accommodation": "Hotel or Resort",    # NEW: Accommodation type
    "gender": "Female",                    # NEW: Demographics
    "age": 28                              # NEW: Demographics
})

# travelType auto-derived: "Domestic"
# temperature_f auto-derived: ~82°F (Miami summer)
# Result: ~65 items, 30 tasks
# Includes: Swimwear, sunscreen, light clothing, women's grooming items
```

### Example 2: Multi-Select Special Needs

```python
output = engine.infer({
    "origin": "New York",
    "destination": "Tokyo",
    "travel_date": "2026-02-15",
    "duration_days": 10,
    "luggage": "Checked Baggage",
    "purpose": "Family Visit",
    "special_needs": [                     # Multi-select
        "With Infant",
        "With Child",
        "Medical Needs"
    ],
    "activities": ["Business Events"],     # Multi-select
    "accommodation": "With Family or Friends",
    "gender": "Male",
    "age": 35
})

# Result: ~70 items, 40 tasks
# Triggers: Infant rules (formula, diapers), Children rules (snacks, entertainment),
#           Medical rules (prescriptions), Host gift rule, Business attire rules
```

### Example 3: Multi-Select Activities

```python
output = engine.infer({
    "origin": "Denver",
    "destination": "Oslo",
    "travel_date": "2026-06-15",
    "duration_days": 7,
    "luggage": "Checked Baggage",
    "purpose": "Adventure Trip",
    "activities": [                        # Multi-select categories
        "Hiking",
        "Photography",
        "Wildlife & Nature"
    ],
    "accommodation": "Short-Term Rental",
    "age": 42
})

# activities expanded to: ["hiking", "trekking", "photography", "safari", "wildlife", "birdwatching"]
# Result: ~70 items, 35 tasks
# Includes: Hiking boots, camera equipment, binoculars, trail snacks,
#           rental check-in tasks, reusable grocery bags
```

### Example 4: Hierarchical Display with Compound Emojis

```python
from core.display import HierarchicalDisplay

display = HierarchicalDisplay(catalog)
display.print_hierarchical_items(output.items, "PACKING LIST")

# Output shows items grouped by criticality with compound emojis:
# 🔴🧳 MANDATORY Items (15):
#     ✓ Passport (DOC-PASSPORT)
#     ✓ Government ID (DOC-ID)
#     ✓ Underwear (CLO-UNDERWEAR)
#
# 🟡🧳 RECOMMENDED Items (35):
#     ✓ Toothbrush (PER-TOOTHBRUSH)
#     ✓ Phone Charger (ELE-CHARGER-PHONE)
#
# 🟢🧳 OPTIONAL Items (10):
#     ✓ Travel Pillow (TRV-PILLOW-TRAVEL)
#
# 🔴📋 URGENT Tasks (8):
#     • Follow TSA 3-1-1 liquids rule
#     • Verify prescription medications
#
# 🟡📋 SOON Tasks (12):
#     • Check vaccination requirements
#     • Currency exchange
```

---

## Rule Format

Rules are written in declarative YAML for human readability and maintainability.

### Example Rule (Fact-Based)

```yaml
- id: "rule.special.infant.essentials.v1"
  family: "wellbeing"
  priority: 175
  confidence: 0.98
  enabled: true

  metadata:
    generalization_class: "safety_critical"
    evidence_type: "expert_knowledge"
    context_keys: ["specialNeeds"]

  description: "Infants require specialized items and preparation"

  when:
    - field: "facts"                      # Check facts instead of context
      operator: "contains_fact"
      value:
        predicate: "has_special_need"
        args: ["Infant"]

  then:
    emit_items:
      - item_id: "MED-INFANT-FORMULA"
        criticality: "recommended"
        placement: "carry_on"
        flags: ["infant", "medical", "essential"]
        reason: "Traveling with infant - formula/baby food essential"

      - item_id: "CLO-DIAPERS"
        criticality: "mandatory"
        placement: "any"
        flags: ["infant", "essential"]
        reason: "Traveling with infant - diapers mandatory (pack extras)"

    emit_tasks:
      - "task.infant_travel_docs"
      - "task.infant_airline_notification"
```

### Rule Components

**When Conditions:**
- `field`: Context field or "facts" to check
- `operator`: Comparison (==, !=, <, <=, >, >=, in, contains, intersects, contains_fact)
- `value`: Value to compare against (or fact predicate for contains_fact)
- Combinators: `all`, `any` for compound conditions

**Then Actions:**
- `emit_items`: Recommend items (item_id, criticality, placement, reason)
  - **Criticality** can be specified per rule (override) or inherited from catalog (default)
  - Values: "mandatory" | "recommended" | "optional" (3-level system)
  - Display: 🔴🧳 (mandatory), 🟡🧳 (recommended), 🟢🧳 (optional)
- `emit_tasks`: Generate pre-trip tasks - Two formats supported:
  - **Catalog reference** (recommended): `- "task.tsa_3_1_1"`
  - **Inline definition** (for dynamic content): `{task_id, title, details, urgency}`
  - **Urgency** levels: "urgent" | "soon" | "normal" (3-level system)
  - Display: 🔴📋 (urgent), 🟡📋 (soon), 🟢📋 (normal)
- `emit_facts`: Add facts to working memory (for cascading rules and multi-select support)

**Metadata:**
- `family`: Rule grouping for learning
- `priority`: 80-200 (higher = earlier execution)
- `confidence`: 0.0-1.0 (rule's self-confidence)
- `generalization_class`: Category for learning patterns
- `context_keys`: Required context fields

### Human-Readable Rule Guide

All 190 enabled rules are documented in a simple "When X, pack Y" format:

```bash
# Generate/update the guide
python3 scripts/generate_rule_overview.py

# View the guide
cat data/rules/rule_overview.txt
```

**Format:**
- Items: "When [condition], pack [item] ([criticality])"
- Tasks: "When [condition], [task description]"
- Organized by 7 rule categories with rule counts and descriptions
- Includes emojis for visual clarity (🔴🧳 mandatory, 🟡🧳 recommended, 🟢🧳 optional, 📋 tasks)

**Example Output:**
```
🔴🧳 When traveling internationally, pack passport (mandatory)
🟡🧳 When trip is 3+ days, pack toothbrush (recommended)
📋 When packing liquids, follow TSA 3-1-1 liquids rule
```

---

## Testing

### Comprehensive Test Suite

```bash
python3 examples/full_demo.py
```

**8 Demo Scenarios:**
1. Business Trip to Tokyo (Winter) - 78 rules, 61 items, 31 tasks
2. Beach Vacation to Bangkok (Summer) - 82 rules, 65 items
3. Hiking Trip to Oslo (Spring) - 92 rules, 68 items
4. Weekend Domestic Trip (Carry-on) - 62 rules, 57 items
5. Family Trip with Children to Cancún - 79 rules, 64 items
6. Medical Special Needs - Long International Trip to Paris - 79 rules, 63 items
7. Overnight Business Trip - 41 rules, 31 items
8. Wildlife Adventure in Sydney - 65 rules, 56 items

**Test Results:**
- Average 65-85 rules activated per scenario (including TSA compliance rules)
- Average 55-65 items recommended
- Average 30-40 tasks generated (including TSA guidance tasks)
- All 190 enabled rules tested and functional

---

## Development

### Adding New Rules

1. **Choose appropriate category** based on input trigger:
   - Triggered by luggage/documents? → `regulatory_catalog.yaml`
   - Triggered by special_needs? → `wellbeing_catalog.yaml`
   - Triggered by duration_days only? → `essential_catalog.yaml`
   - Triggered by weather/destination/accommodation? → `contextual_catalog.yaml`
   - Triggered by activities? → `activities_catalog.yaml`
   - Triggered by gender/age? → `traveler_catalog.yaml`
   - Triggered by other items? → `dependencies_catalog.yaml`

2. **Add rule to appropriate catalog file** in `data/rules/`:
   ```yaml
   # data/rules/your_category_catalog.yaml
   rules:
     - id: "rule.family.name.v1"
       family: "your_category"
       priority: 120
       confidence: 0.85
       enabled: true
       description: "Brief description of what this rule does"
       when:
         - field: "facts"
           operator: "contains_fact"
           value:
             predicate: "has_special_need"
             args: ["YourNeed"]
       then:
         emit_items:
           - item_id: "ITEM-ID"
             criticality: "recommended"  # mandatory | recommended | optional
             reason: "Your reason here"
   ```

3. **Test the rule:**
   ```bash
   python3 examples/full_demo.py
   ```

4. **Update rule_overview.txt** (optional):
   ```bash
   python3 scripts/generate_rule_overview.py
   ```

5. **Rule fires automatically** - no code changes needed!

### Adding New Items

1. **Edit item_catalog.json:**
   ```json
   "YOUR-ITEM-ID": {
     "item_id": "YOUR-ITEM-ID",
     "item": "Item Display Name",
     "description": "Item description",
     "item_symbol": "icon.name",
     "criticality": "recommended",  // mandatory | recommended | optional
     "priority": 120,
     "display_group": "optional_group_name",
     "flags": ["tag1", "tag2"],
     "placement": "any"
   }
   ```

2. **Add to appropriate category** in catalog structure
3. **Use 3-level criticality system**: mandatory, recommended, or optional

### Adding New Tasks

Add to `data/tasks/task_catalog.json`:

```json
"task.your_task_id": {
  "task_id": "task.your_task_id",
  "title": "Short task title",
  "details": "Detailed instructions here",
  "urgency": "normal",  // urgent | soon | normal
  "reason": "Why this task is needed",
  "category": "other",
  "tags": ["tag1", "tag2"]
}
```

**Use 3-level urgency system**: urgent, soon, or normal

---

## Output Structure

### SeedOutput Object

```python
@dataclass
class SeedOutput:
    # Core outputs
    items: Dict[str, Candidate]          # Recommended items
    tasks: Dict[str, Task]                # Pre-trip tasks
    facts: Set[Fact]                      # Inferred facts

    # Derived properties
    derived: Dict[str, Any]               # docs_ready, tsa_compliant, etc.

    # For learning (Stage 2)
    context_features: Dict[str, float]    # Engineered features
    rule_activations: Dict[str, float]    # Which rules fired

    # For optimization (Stage 3)
    constraints: List[Dict]               # TSA, placement constraints
    mandatory_items: Set[str]             # Must-pack items
    item_dependencies: Dict[str, Set]     # Item relationships
```

### Candidate Object

```python
@dataclass
class Candidate:
    item_id: str
    criticality: str                      # "mandatory" | "recommended" | "optional"
    placement: str                        # "carry_on" | "checked" | "any"

    # Provenance
    reasons: Tuple[str]                   # Human-readable explanations
    origin_rules: Tuple[str]              # Which rules recommended this

    # Learning signals
    confidence: float                     # 0.0-1.0
    rule_support_count: int               # How many rules support this
    context_match_score: float            # How well context matches
    triggered_by_rule_families: Tuple[str]  # Rule families involved
```

---

## Performance & Statistics

### System Metrics

- **Total Rules:** 227 active rules across 7 categories
- **Total Items:** 378 across 7 categories (all atomic)
- **Total Tasks:** 134 across 9 categories (centralized catalog)
- **Total Destinations:** 285 destinations (243 US cities, 42 international cities)
- **Rule Organization:** 7 consolidated catalog files (regulatory, wellbeing, essential, contextual, activities, traveler, dependencies)
- **Rule Coverage:** 70% of items (263/378) have dedicated rules
- **TSA Compliance:** 54 rules + 38 tasks covering all major TSA/FAA regulations
- **Medical Coverage:** 19 rules covering critical conditions (CPAP, diabetes, respiratory, allergies, comfort meds, accessibility)
- **Special Needs Coverage:** 15 rules for pet, pregnancy, infant care, service animals, children
- **Activity Coverage:** 28 rules including scuba diving, water sports, hiking, camping, snow sports
- **SF Symbols:** 378 (100% coverage)
- **Display System:** Compound emojis (🔴🧳🟡🧳🟢🧳 for items, 🔴📋🟡📋🟢📋 for tasks)

### Typical Performance

| Metric | Value |
|--------|-------|
| Rules activated per scenario | 60-100 |
| Items recommended | 55-70 |
| Tasks generated | 30-45 |
| Inference time | <100ms |
| Memory usage | <50MB |
| Catalog load time | <50ms |

### Coverage Statistics

- **100%** Essential clothing coverage
- **100%** Document requirements coverage
- **100%** TSA/FAA regulatory compliance
- **100%** Critical medical conditions (CPAP, diabetes, respiratory, allergies)
- **100%** Special needs coverage (pet, pregnancy, infant, accessibility)
- **100%** Water sports coverage (scuba diving, swimming, beach protection)
- **95%** Activity-specific gear coverage
- **90%** Comfort and convenience items
- **85%** Destination-specific coverage
- **80%** Demographic coverage (gender, age groups)
- **75%** Accommodation-specific coverage

---

## Research Context

This is the **Seed Generator (Stage 1)** of a three-stage personalized packing system:

### Stage 1: Seed Generator (✅ COMPLETE)
**Goal:** High-recall, comprehensive recommendations with learning signals

**Approach:** Symbolic AI with declarative rules
- 227 hand-crafted rules encoding travel expertise and TSA/FAA compliance
- Forward-chaining inference with priority-based execution (80-200)
- User-friendly input schema with 14 fields
- Multi-select support for special needs and activities
- Auto-derivation of travel type and weather from user inputs
- Input normalization layer for user-friendly values
- Fact-based rule evaluation for multi-select inputs
- Context enrichment from minimal user input
- Pure atomic item design with hierarchical display
- Centralized catalogs for both items (378) and tasks (134)
- Hybrid task system supporting catalog references + inline dynamic tasks
- Rich metadata for learning and optimization
- Complete TSA compliance coverage (54 rules + 38 tasks across 11 regulation categories)
- Comprehensive medical coverage (19 rules: CPAP, diabetes, respiratory, allergies, comfort, accessibility)
- Complete special needs coverage (15 rules: pet travel, pregnancy, infant care, service animals, children)
- Full water sports coverage (3 rules: scuba diving, protective equipment)
- Consolidated rule organization (7 catalog files by category)
- Standardized 3-level criticality system (mandatory, recommended, optional)
- Standardized 3-level urgency system (urgent, soon, normal)
- Compound emoji display system (🔴🧳🟡🧳🟢🧳 for items, 🔴📋🟡📋🟢📋 for tasks)

**Output:**
- Over-generates (~60-75 items, ~30-45 tasks for typical trip)
- Provides confidence scores, rule provenance
- Generates pre-trip tasks from catalog with rich metadata
- Includes learning signals for Stage 2
- Supports 285 global destinations with simplified 8-attribute schema

### Stage 2: Preference Learning (⏳ PLANNED)
**Goal:** Personalize recommendations based on user behavior

**Approach:** Learn from user edits to seed output
- Track which items users keep/remove
- Learn rule family utility per user
- Adjust confidence thresholds
- Discover personal preferences
- Build user profiles

**Techniques:**
- Logistic regression on rule families
- Collaborative filtering for similar travelers
- Context-aware preference modeling

### Stage 3: Constraint Optimization (⏳ PLANNED)
**Goal:** Feasible checklist under weight/volume constraints

**Approach:** Constraint satisfaction with item attributes
- Respect luggage capacity limits
- Optimize for value/necessity
- Handle TSA placement constraints
- Consider item dependencies
- Multi-objective optimization

**Techniques:**
- Integer linear programming
- Knapsack optimization variants
- Constraint propagation

---

## Research Contributions

1. **Hybrid Symbolic-ML Architecture** - Combines interpretable rules with learning
2. **User-Friendly Input Schema** - 14 intuitive fields with auto-derivation
3. **Multi-Select Support** - Fact-based evaluation for multiple special needs and activities
4. **Consolidated Rule Organization** - 7 catalog files mapping to user input categories for maintainability
5. **Hierarchical Item Representation** - Pure atomic items with flexible display grouping
6. **Centralized Catalog Architecture** - Both items and tasks use catalog pattern for consistency
7. **Hybrid Task System** - Supports both static catalog references and dynamic inline tasks
8. **Standardized 3-Level Systems** - Consistent criticality (items) and urgency (tasks) levels across entire system
9. **Compound Emoji Display** - Visual clarity with category-specific emoji pairs (🔴🧳 vs 🔴📋)
10. **Rich Learning Signals** - Confidence, provenance, context match scores, task metadata
11. **Declarative Rule System** - Human-editable, versioned, auditable with "When X, pack Y" documentation
12. **Context Enrichment Pipeline** - Minimal input → rich feature vectors
13. **Multi-Stage Design** - Separates concerns: recall → precision → feasibility

---

### Research Extensions
- **Active learning** - Which questions most reduce uncertainty?
- **Explanation generation** - Why was X recommended?
- **Task completion tracking** - Learn which tasks users actually complete
- **Multi-language support** - Leverage task catalog categories for translation
- **Multi-user optimization** - Family/group travel
- **Temporal modeling** - Learn seasonal patterns
- **Cross-cultural adaptation** - Region-specific rules
- **Integration with booking systems** - Auto-populate from itinerary

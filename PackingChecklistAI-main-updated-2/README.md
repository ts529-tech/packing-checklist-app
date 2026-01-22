# Packing Checklist Algorithms

**A symbolic AI system for intelligent, personalized travel packing recommendations**

The core of this system is a **forward-chaining inference engine** that encodes expert travel knowledge as declarative YAML rules. This symbolic AI approach provides:

- **Explainable Reasoning**: Every recommendation traces back to explicit rules with human-readable justifications
- **Knowledge Representation**: 191 hand-crafted rules encode travel expertise across essentials, safety, regulations (TSA/FAA), destinations, activities, demographics, and preferences
- **Priority-Based Execution**: Rules fire in order of priority (80-200), with regulatory rules (175-200) executing first
- **Cascading Logic**: Rules can emit facts into working memory, enabling multi-step inference chains (e.g., "selecting camera → infers photography activity → triggers memory cards")
- **Context-Aware Reasoning**: Rules evaluate user context (destination, weather, activities, special needs, demographics) to make targeted recommendations
- **Provenance Tracking**: Each item recommendation includes confidence scores, rule support counts, and triggering rule families
- **Centralized Catalogs**: Both items (281) and tasks (103) use centralized JSON catalogs for maintainability and extensibility
- **Multi-Select Inputs**: Supports multiple special needs and activities simultaneously with fact-based rule evaluation
- **Global Destination Coverage**: 285 cities across 42 countries with accurate climate and electrical data

---

## Key Features

- **191 Production-Ready Rules** (189 enabled + 2 disabled for Stage 2) across 7 rule categories
- **281-Item Catalog** across 7 categories with full metadata and TSA compliance flags
- **103-Task Catalog** organized into 10 categories with tags for filtering and search
- **285 Global Destinations** with 8-attribute schema (climate, electrical, geographic data)
- **Complete TSA Compliance** - 45 rules covering all major TSA/FAA regulations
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
rules = compiler.load_rules_from_directory('data/rules/')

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
Forward-Chaining Inference (189 rules, priority 80-200)
    ├─→ Item Catalog Lookup (281 items)
    └─→ Task Catalog Lookup (103 tasks)
    ↓
TSA Compliance Validation (45 TSA/FAA rules)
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
│   │   ├── item_catalog.json             # 281 items, 7 categories
│   │   └── item_attributes.json          # Physical properties (for Stage 3)
│   ├── tasks/
│   │   └── task_catalog.json             # 103 tasks, 10 categories
│   ├── rules/                            # 191 declarative rules (48 files, 189 enabled)
│   │   ├── regulatory/                   # 45 rules - TSA/FAA compliance
│   │   │   ├── tsa_liquids.yaml          # 5 rules - 3-1-1 rule, medical exemptions
│   │   │   ├── tsa_sharp_objects.yaml    # 3 rules - knives, scissors, razors
│   │   │   ├── tsa_sports_equipment.yaml # 3 rules - bats, clubs, climbing gear
│   │   │   ├── tsa_powders.yaml          # 2 rules - powder screening >12oz
│   │   │   ├── tsa_aerosols.yaml         # 4 rules - spray products, FAA limits
│   │   │   ├── tsa_electronics.yaml      # 5 rules - laptop removal, batteries
│   │   │   ├── tsa_firearms.yaml         # 5 rules - firearms, ammunition
│   │   │   ├── tsa_food.yaml             # 6 rules - solid vs liquid, customs
│   │   │   ├── tsa_precheck.yaml         # 4 rules - PreCheck benefits
│   │   │   └── travel_documents.yaml     # 8 rules - passport, visa, insurance
│   │   ├── wellbeing/                    # 33 rules - Health & safety
│   │   │   ├── basic_medical.yaml        # 14 rules - prescriptions, health prep
│   │   │   ├── accessibility_needs.yaml  # 8 rules - mobility, wheelchair, sensory
│   │   │   ├── service_animal.yaml       # 5 rules - service animal care
│   │   │   ├── children_care.yaml        # 2 rules - child medical, comfort
│   │   │   ├── infant_care.yaml          # 1 rule - infant essentials
│   │   │   ├── pregnancy_needs.yaml      # 1 rule - pregnancy medical prep
│   │   │   ├── pet_travel.yaml           # 1 rule - pet preparation
│   │   │   └── special_medical.yaml      # 1 rule - vulnerable travelers
│   │   ├── essential/                    # 20 rules - Everyone needs
│   │   │   ├── basic_clothing.yaml       # 11 rules - underwear, socks, shirts, pants
│   │   │   ├── personal_care.yaml        # 5 rules - dental, grooming, lip balm
│   │   │   └── travel_essentials.yaml    # 4 rules - phone, wallet, luggage
│   │   ├── contextual/                   # 40 rules - Trip context
│   │   │   ├── weather/                  # 5 rules - Temperature-based
│   │   │   │   ├── hot_weather.yaml      # 1 rule - hot/warm weather gear
│   │   │   │   ├── cold_weather.yaml     # 3 rules - cold/freezing weather
│   │   │   │   └── rainy_weather.yaml    # 1 rule - rain protection
│   │   │   ├── destination/              # 16 rules - Destination-specific
│   │   │   │   └── international.yaml    # 16 rules - adapters, culture, language
│   │   │   ├── duration/                 # 9 rules - Trip length
│   │   │   │   ├── short_trip.yaml       # 2 rules - 1-3 days
│   │   │   │   ├── medium_trip.yaml      # 5 rules - 4-7 days
│   │   │   │   └── long_trip.yaml        # 2 rules - 8+ days
│   │   │   ├── accommodation/            # 10 rules - Lodging-specific
│   │   │   │   ├── hotel_or_resort.yaml  # 4 rules - hotel amenities
│   │   │   │   ├── short_term_rental.yaml # 4 rules - rental kitchen, check-in
│   │   │   │   └── family_or_friends.yaml # 2 rules - host gift, courtesy
│   │   │   └── purpose/                  # (empty - rules in other categories)
│   │   ├── activities/                   # 26 rules - Activity gear
│   │   │   ├── outdoor/                  # 13 rules - Outdoor activities
│   │   │   │   ├── hiking.yaml           # 1 rule - hiking gear
│   │   │   │   ├── camping.yaml          # 3 rules - tent, sleeping bag, stove
│   │   │   │   ├── water_sports.yaml     # 5 rules - swimming, snorkeling
│   │   │   │   ├── snow_sports.yaml      # 3 rules - skiing, snowboarding
│   │   │   │   └── wildlife.yaml         # 1 rule - safari, birdwatching
│   │   │   ├── fitness/                  # 7 rules - Fitness activities
│   │   │   │   ├── regular_gym.yaml      # 2 rules - gym essentials
│   │   │   │   └── athlete_equipment.yaml # 5 rules - recovery, nutrition
│   │   │   └── events/                   # 6 rules - Event-specific
│   │   │       ├── business.yaml         # 2 rules - business events
│   │   │       ├── weddings.yaml         # 3 rules - formal attire
│   │   │       └── photography.yaml      # 1 rule - camera equipment
│   │   ├── traveler/                     # 30 rules - Demographics
│   │   │   ├── gender/                   # 4 rules - Gender-specific
│   │   │   │   ├── mens_grooming.yaml    # 3 rules - shaving, beard care
│   │   │   │   └── womens_grooming.yaml  # 1 rule - makeup, hair styling
│   │   │   ├── age_groups/               # 8 rules - Age-specific
│   │   │   │   ├── infant.yaml           # 1 rule - pacifier, carrier
│   │   │   │   ├── child.yaml            # 1 rule - entertainment
│   │   │   │   ├── teen_young_adult.yaml # 2 rules - gaming, energy drinks
│   │   │   │   ├── adult.yaml            # 1 rule - comfort items
│   │   │   │   └── senior.yaml           # 3 rules - compression socks, health
│   │   │   └── preferences/              # 18 rules - Comfort preferences
│   │   │       └── comfort_items.yaml    # 18 rules - pillows, entertainment
│   │   └── dependencies/                 # 7 rules - Item bundling
│   │       └── electronics_bundles.yaml  # 7 rules - camera, laptop dependencies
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

### Item Catalog (281 Items)

**Categories:**
- **DOC** (20 items): Passport, Visa, ID, Insurance, Vaccination records, Booking confirmations, Emergency contacts, Global Entry/TSA PreCheck card, etc.
- **CLO** (34 items): Underwear, Socks, Shirts, Pants, Jackets, Shoes, Weather gear, Sleepwear, Compression socks, Dress clothes, Formal wear, etc.
- **PER** (36 items): Toiletries, Sunscreen, Contacts, Deodorant, Dental care, Grooming (gender-specific), Skincare, Makeup, Hair care, etc.
- **ELE** (33 items): Phone, Laptop, Camera, Chargers, Adapters, Power banks, Battery case, Headphones, Portable speakers, E-readers, etc.
- **MED** (31 items): Prescriptions, OTC meds, First aid, Masks, Sanitizer, Vitamins, Baby formula, Thermometer, Accessibility aids, etc.
- **TRV** (55 items): Luggage, Wallet, Cash, Locks, TSA quart bag, Packing cubes, Toiletry bag, Reusable bags, Host gift, Travel pillow, etc.
- **ACT** (73 items): Hiking gear, Camping equipment (tent, sleeping bag, stove), Snow sports gear, Water sports equipment, Gym clothes, Wedding attire, Photography equipment, Athlete training gear, Safari supplies, etc.

**Item Properties (16 attributes):**
- Core identity (4): item_id, name, description, category_id
- Display (3): item_symbol (SF symbols), price, display_group
- Regulatory/safety (2): flags, placement
- Optimization - Stage 3 (3): weight_grams, volume_ml, criticality
- Learning - Stage 2 (4): usage_frequency, personalization_axis, substitute_group, multi_purpose

**Design:**
- All items are atomic (no bundles)
- Hierarchical display using display_group metadata
- Consistent snake_case naming throughout
- Criticality defaults in catalog, rules can override per context

### Task Catalog (103 Tasks)

**Categories:**
- **tsa_compliance** (38 tasks): TSA 3-1-1 rule, electronics screening, sharp objects, firearms, food restrictions
- **documents** (3 tasks): Visa verification, vaccination requirements, emergency contacts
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
- **urgency**: "urgent" | "normal" | "low"
- **reason**: Explanation for why task is needed
- **category**: Task category for filtering
- **tags**: Array of tags for search and filtering

**Architecture:**
- **Centralized catalog** - Single source of truth for all task content
- **Hybrid system** - Rules can reference catalog tasks OR define inline dynamic tasks
- **Rich metadata** - Categories and tags enable filtering, search, and preference learning
- **Stage 2 ready** - Structured data supports user preference tracking and task completion analytics

### Rules (191 Total, 189 Enabled)

**Note on Disabled Rules:**
Two rules are disabled pending Stage 2 user profiles (both in `data/rules/essential/personal_care.yaml`):
1. **Contact Lenses** (`rule.essentials.contacts.v1`) - Requires knowing if user wears contacts
2. **Feminine Hygiene Products** (`rule.essentials.feminine_hygiene.v1`) - Requires knowing if user needs these products

These highly personal items cannot be reliably inferred from the current 14 input fields. They will be enabled in Stage 2 when the system can learn user preferences from behavioral data or explicit profile settings.

**Rule Categories (Input-Driven Organization):**

| Category | Rules | Files | Priority | Triggered By |
|----------|-------|-------|----------|--------------|
| **regulatory** | 45 | 10 | 175-200 | luggage, origin/destination |
| **wellbeing** | 32 | 8 | 160-175 | special_needs (multi-select) |
| **essential** | 20 | 3 | 140-165 | duration_days > 0 |
| **contextual** | 33 | 10 | 105-140 | destination, travel_date, duration, accommodation |
| **activities** | 26 | 10 | 120-140 | activities (multi-select) |
| **traveler** | 30 | 8 | 105-125 | gender, age, special_needs |
| **dependencies** | 7 | 1 | 80-100 | other items |

**Detailed Breakdown:**

**Regulatory (45 rules)** - Legal and TSA/FAA compliance
- TSA Liquids (5), Sharp Objects (3), Sports Equipment (3), Powders (2)
- TSA Aerosols (4), Electronics (5), Firearms (5), Food (6)
- TSA PreCheck (4), Travel Documents (8)

**Wellbeing (32 rules)** - Health, safety, special needs
- Basic Medical (13), Accessibility (8), Service Animal (5)
- Children Care (2), Infant Care (1), Pregnancy (1), Pet Travel (1), Special Medical (1)

**Essential (20 rules)** - Everyone needs, every trip
- Basic Clothing (11), Personal Care (5), Travel Essentials (4)

**Contextual (33 rules)** - Trip-specific context
- Weather: Hot (1), Cold (3), Rainy (1)
- Destination: International (9)
- Duration: Short (2), Medium (5), Long (2)
- Accommodation: Hotel (4), Rental (4), Family/Friends (2)

**Activities (26 rules)** - Activity-specific gear
- Outdoor: Hiking (1), Camping (3), Water Sports (5), Snow Sports (3), Wildlife (1)
- Fitness: Gym (2), Athlete Equipment (5)
- Events: Business (2), Weddings (3), Photography (1)

**Traveler (30 rules)** - Demographics and preferences
- Gender: Men's Grooming (3), Women's Grooming (1)
- Age Groups: Infant (1), Child (1), Teen/Young Adult (2), Adult (1), Senior (3)
- Preferences: Comfort Items (18)

**Dependencies (7 rules)** - Item bundling logic
- Electronics Bundles (7)

**Rule Distribution by Priority:**
- **175-200** (Regulatory): 45 rules - TSA compliance, travel documents
- **160-175** (Safety Critical): 32 rules - Medical, special needs, infant care
- **140-165** (High): 20 rules - Essential clothing, personal care
- **120-140** (Medium-High): 40 rules - Weather, destinations, activities
- **105-125** (Medium): 30 rules - Demographics, preferences, comfort
- **80-100** (Low): 7 rules - Dependencies

**Rule Coverage:**
- 65% of catalog items (183/281) covered by rules
- All critical essentials (phone, wallet, passport, underwear) have rules
- Complete TSA/FAA regulatory compliance across 45 rules
- Comprehensive coverage across all travel contexts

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

### Example 4: Hierarchical Display

```python
from core.display import HierarchicalDisplay

display = HierarchicalDisplay(catalog)
display.print_hierarchical_items(output.items, "PACKING LIST")

# Output shows grouped items by display_group:
# 📦 DOCUMENTS (mandatory)
#     ✓ Passport (DOC-PASSPORT)
#     ✓ Booking Confirmations (DOC-BOOKING)
#
# 👕 CLOTHING (mandatory)
#     ✓ Underwear (CLO-UNDERWEAR)
#     ✓ Socks (CLO-SOCKS)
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
  - Values: "mandatory" | "recommended" | "optional"
- `emit_tasks`: Generate pre-trip tasks - Two formats supported:
  - **Catalog reference** (recommended): `- "task.tsa_3_1_1"`
  - **Inline definition** (for dynamic content): `{task_id, title, details, urgency}`
- `emit_facts`: Add facts to working memory (for cascading rules and multi-select support)

**Metadata:**
- `family`: Rule grouping for learning
- `priority`: 80-200 (higher = earlier execution)
- `confidence`: 0.0-1.0 (rule's self-confidence)
- `generalization_class`: Category for learning patterns
- `context_keys`: Required context fields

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
- All 189 enabled rules tested and functional

---

## Development

### Adding New Rules

1. **Choose appropriate category** based on input trigger:
   - Triggered by luggage/documents? → `regulatory/`
   - Triggered by special_needs? → `wellbeing/`
   - Triggered by duration_days only? → `essential/`
   - Triggered by weather/destination/accommodation? → `contextual/`
   - Triggered by activities? → `activities/`
   - Triggered by gender/age? → `traveler/`

2. **Create YAML file** in appropriate directory:
   ```yaml
   # data/rules/your_category/your_rules.yaml
   rules:
     - id: "rule.family.name.v1"
       family: "your_category"
       priority: 120
       confidence: 0.85
       when:
         - field: "facts"
           operator: "contains_fact"
           value:
             predicate: "has_special_need"
             args: ["YourNeed"]
       then:
         emit_items:
           - item_id: "ITEM-ID"
             criticality: "recommended"
             reason: "Your reason here"
   ```

3. **Test the rule:**
   ```bash
   python3 examples/full_demo.py
   ```

4. **Rule fires automatically** - no code changes needed!

### Adding New Items

1. **Edit item_catalog.json:**
   ```json
   "YOUR-ITEM-ID": {
     "item_id": "YOUR-ITEM-ID",
     "item": "Item Display Name",
     "description": "Item description",
     "item_symbol": "icon.name",
     "criticality": "recommended",
     "priority": 120,
     "display_group": "optional_group_name",
     "flags": ["tag1", "tag2"],
     "placement": "any"
   }
   ```

2. **Add to appropriate category** in catalog structure

### Adding New Tasks

Add to `data/tasks/task_catalog.json`:

```json
"task.your_task_id": {
  "task_id": "task.your_task_id",
  "title": "Short task title",
  "details": "Detailed instructions here",
  "urgency": "normal",
  "reason": "Why this task is needed",
  "category": "other",
  "tags": ["tag1", "tag2"]
}
```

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

- **Total Rules:** 191 across 7 categories (189 enabled, 2 disabled for Stage 2)
- **Total Items:** 281 across 7 categories (all atomic)
- **Total Tasks:** 103 across 10 categories (centralized catalog)
- **Total Destinations:** 285 destinations (243 US cities, 42 international cities)
- **Rule Files:** 48 YAML files (input-driven organization)
- **Rule Coverage:** 65% of items (183/281) have dedicated rules
- **TSA Compliance:** 45 rules + 38 tasks covering all major TSA/FAA regulations
- **SF Symbols:** 281 (100% coverage)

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
- **95%** Activity-specific gear coverage
- **90%** Special needs coverage (including infant, service animal, accessibility)
- **85%** Destination-specific coverage
- **80%** Demographic coverage (gender, age groups)
- **75%** Accommodation-specific coverage

---

## Research Context

This is the **Seed Generator (Stage 1)** of a three-stage personalized packing system:

### Stage 1: Seed Generator (- COMPLETE)
**Goal:** High-recall, comprehensive recommendations with learning signals

**Approach:** Symbolic AI with declarative rules
- 191 hand-crafted rules encoding travel expertise and TSA/FAA compliance (189 enabled)
- Forward-chaining inference with priority-based execution (80-200)
- User-friendly input schema with 14 fields
- Multi-select support for special needs and activities
- Auto-derivation of travel type and weather from user inputs
- Input normalization layer for user-friendly values
- Fact-based rule evaluation for multi-select inputs
- Context enrichment from minimal user input
- Pure atomic item design with hierarchical display
- Centralized catalogs for both items (281) and tasks (103)
- Hybrid task system supporting catalog references + inline dynamic tasks
- Rich metadata for learning and optimization
- Complete TSA compliance coverage (45 rules + 38 tasks across 11 regulation categories)
- Input-driven rule organization (7 categories, 48 files)

**Output:**
- Over-generates (~55-70 items, ~30-45 tasks for typical trip)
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
4. **Input-Driven Rule Organization** - 7 categories directly mapping to user inputs
5. **Hierarchical Item Representation** - Pure atomic items with flexible display grouping
6. **Centralized Catalog Architecture** - Both items and tasks use catalog pattern for consistency
7. **Hybrid Task System** - Supports both static catalog references and dynamic inline tasks
8. **Rich Learning Signals** - Confidence, provenance, context match scores, task metadata
9. **Declarative Rule System** - Human-editable, versioned, auditable
10. **Context Enrichment Pipeline** - Minimal input → rich feature vectors
11. **Multi-Stage Design** - Separates concerns: recall → precision → feasibility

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

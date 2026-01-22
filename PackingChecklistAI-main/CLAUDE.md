# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Running Examples and Tests
```bash
# First, activate the virtual environment
source ../packingweb_env/bin/activate

# Run comprehensive demo with 8 travel scenarios
python3 examples/full_demo.py

# Run hierarchical display demo  
python3 examples/hierarchical_demo.py
```

### Basic Usage Pattern
```python
from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler  
from engine.inference import SymbolicEngine

# Load data
catalog = load_catalog('data/items/item_catalog.json')
task_catalog = load_task_catalog('data/tasks/task_catalog.json')

# Compile rules
compiler = RuleCompiler(task_catalog=task_catalog)
rules = compiler.load_rules_from_directory('data/rules/')

# Create inference engine
engine = SymbolicEngine(catalog, rules)
```

## Architecture Overview

**Packing Checklist AI** is a symbolic AI system for personalized travel packing recommendations using forward-chaining inference.

### Core System Design
```
User Input → Context Enricher → Forward-Chaining Inference → Personalized Checklist
    ↓              ↓                      ↓                        ↓
Minimal context → Rich features → 158 rules → Items + Tasks + TSA warnings
```

### Key Components

**Inference Engine** (`src/engine/inference.py`):
- Forward-chaining inference with priority-based rule execution (1-180)
- Processes 158 declarative YAML rules across 6 categories
- Produces rich metadata for learning and optimization

**Data Models** (`src/core/data_model.py`):
- `Item`: 212 travel items across 7 categories with TSA compliance flags
- `Task`: 91 pre-trip tasks from centralized catalog
- `Candidate`: Recommended items with confidence scores and provenance
- `Context`: Travel context with automatic enrichment

**Rule System** (`src/rules/compiler.py`):
- Declarative YAML rules compiled to Python
- Priority-based execution (safety-critical rules: 170-180)
- Support for cascading logic and working memory facts

**Catalogs** (`src/core/catalog.py`):
- Item catalog: 212 items with metadata, TSA flags, display groups
- Task catalog: 91 tasks organized by categories and tags
- Destination data: 11 destinations with voltage/climate/visa info

### Directory Structure
- `data/rules/`: 158 YAML rules across 6 categories (essentials, safety, regulatory, contextual, preferences, dependencies)
- `data/items/`: Item and task catalogs with metadata
- `data/contexts/`: Destination metadata for context enrichment
- `src/core/`: Data models and catalog utilities
- `src/engine/`: Inference engine and context enricher
- `src/rules/`: YAML rule compiler
- `examples/`: Demo scripts

## Rule Development

### Adding New Rules
1. Create YAML file in appropriate `data/rules/` subdirectory
2. Follow the rule format with `when` conditions and `then` actions
3. Test with `python3 examples/full_demo.py` - rules auto-compile

### Rule Format Example
```yaml
- id: "rule.family.name.v1"
  family: "rule_family"
  priority: 120
  confidence: 0.85
  when:
    - field: "context.field_name"
      operator: "=="
      value: target_value
  then:
    emit_items:
      - item_id: "ITEM-ID"
        criticality: "recommended"
        reason: "Explanation"
    emit_tasks:
      - "task.catalog.reference"
```

## Data Assets

**Rules**: 158 total across families:
- Safety-critical (170-180): Medical, pregnancy, pet travel
- Essentials (140-169): Clothing, documents, travel basics
- Contextual (95-149): Activities, weather, destination, duration
- Regulatory (145-180): Complete TSA/FAA compliance (46 rules)

**Items**: 212 items in 7 categories (DOC, CLO, PER, ELE, MED, TRV, ACT)
- All items atomic with hierarchical display via `display_group`
- TSA compliance flags and placement constraints
- Rich metadata for learning and optimization

**Tasks**: 91 pre-trip tasks in 9 categories
- Centralized catalog with categories and tags
- TSA compliance guidance (38 tasks)
- Medical, cultural, and logistical preparation

## Development Workflow

### Testing Changes
```bash
# First, activate the virtual environment
source ../packingweb_env/bin/activate

# Quick test - single scenario with hierarchical display
python3 examples/hierarchical_demo.py

# Comprehensive test - 8 diverse travel scenarios  
python3 examples/full_demo.py

# Custom test - create specific scenarios programmatically
# See examples/ directory for patterns
```

### Rule Priorities
- **170-180** (Safety Critical): Medical needs, pet travel, pregnancy
- **160-169** (Essential): Underwear, socks, passport
- **150-159** (High Priority): Sweater for cold, business attire
- **140-149** (Important): Jacket, rain gear, medical supplies
- **120-139** (Medium-High): Activity gear, cultural items
- **100-119** (Medium): Duration optimization, comfort
- **80-99** (Low-Medium): Nice-to-have comfort items

### Development Notes
- Rules auto-compile when examples run - no build step needed
- All items use atomic design with hierarchical display via `display_group`
- Task system supports both catalog references (`"task.catalog.reference"`) and inline definitions
- Rule families enable preference learning in future stages

## System Requirements

- **Python 3.13** 
- **Virtual environment**: Use `../packingweb_env/` (located in parent directory)
- Uses standard library only - no external dependencies

### Setup
```bash
# Activate the virtual environment (from project root)
source ../packingweb_env/bin/activate

# Run examples
python3 examples/full_demo.py
python3 examples/hierarchical_demo.py
```
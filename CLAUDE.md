# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Reference

### Essential Commands
```bash
# Start both services for development
cd ItineraryEvaluationTool-main && python manage.py runserver 0.0.0.0:8080 &
cd packingweb && source ../packingweb_env/bin/activate && python manage.py runserver 0.0.0.0:8081

# Run tests (ensure servers are running first)
python test_deployed_app.py
python test_browser_comprehensive.py

# Code formatting before commits
cd ItineraryEvaluationTool-main && black .
cd packingweb && black .

# Deploy packing web to App Engine
chmod +x deploy_packing_to_appengine.sh
./deploy_packing_to_appengine.sh [PROJECT_ID]
```

### Project Structure
- **ItineraryEvaluationTool-main/**: Trip planning API (port 8080)
- **PackingChecklistAI-mb-check-1/**: Core AI engine (updated version)
- **packingweb/**: Web application for packing lists (port 8081)
- **Root directory**: Integration tests and utilities

## Repository Overview

This repository contains three distinct but related projects for travel planning and packing assistance:

1. **ItineraryEvaluationTool-main**: Django REST API for multi-day trip itinerary generation
2. **PackingChecklistAI-mb-check-1**: Updated symbolic AI system for intelligent packing recommendations (227 rules, 378 items, 285 destinations)
3. **packingweb**: Django web application that wraps PackingChecklistAI with a user interface

## Development Commands

### ItineraryEvaluationTool (Trip Planning)
```bash
cd ItineraryEvaluationTool-main
python manage.py runserver 0.0.0.0:8080

# Code formatting (important to run before commits)
python -m black .
black .
```

**Testing:**
```bash
cd tests
python3 test_api_client.py
python3 test_api_client.py 3 GREEDY PACKED
python3 test_api_client.py 1 DP RELAXED
python3 show_destination_ids.py

# Additional test scripts
python3 test_category_matching.py
python3 test_consistency.py
python3 test_multiday_adapter.py
```

### PackingChecklistAI (Core Engine - Updated Version)
```bash
cd PackingChecklistAI-mb-check-1
source ../packingweb_env/bin/activate
python3 examples/full_demo.py
python3 examples/hierarchical_demo.py
```

### PackingWeb (Web Application)  
```bash
cd packingweb
source ../packingweb_env/bin/activate
python manage.py runserver 0.0.0.0:8081
python test_packing_api.py

# Django management commands
python manage.py migrate
python manage.py collectstatic
python manage.py createsuperuser

# Production mode (with BigQuery integration)
ENV=production python manage.py runserver 0.0.0.0:8081
```

## Architecture Overview

### ItineraryEvaluationTool - Trip Itinerary Generation
A Django REST API service for generating optimized multi-day trip itineraries using planning algorithms.

**Core Architecture:**
```
API Layer (views/) → Adapter Layer (adapters/) → Algorithm Layer (trip_planning/algorithms/) → Data Layer (dao/)
```

**Key Algorithms:**
- **Greedy Heuristic** (`algorithms/greedy_heuristic.py`): O(days × POIs²), fast constructive approach
- **Dynamic Programming** (`algorithms/dynamic_programming.py`): Resource-bounded DP with Pareto pruning

**Design Patterns:**
- **Adapter Pattern**: Bridges Django models ↔ Algorithm dataclasses
- **DAO Pattern**: Encapsulates Google Cloud Storage, BigQuery access
- **Strategy Pattern**: Multiple algorithm implementations

**Data Transformations:**
- `zone: int` ↔ `zone: str`
- `duration_min: int` ↔ `duration: timedelta`
- `categories: List[str]` ↔ `categories: Set[str]`

**Environment Configuration:**
- Development: Local JSON files, `settings/config.json`
- Production: Google Cloud Storage, `ENV=production`

**API Endpoints:**
- `/single_algo/`: Generate itinerary with single algorithm
- `/all_algos/`: Generate with multiple algorithms for comparison
- `/single_algo_rating/`: User study rating interface

### PackingChecklistAI - Core Recommendation Engine (Updated)
An enhanced symbolic AI system using forward-chaining inference with 227 declarative YAML rules.

**Core Architecture:**
```
User Input → Context Enricher → Forward-Chaining Inference (227 rules) → Items + Tasks + TSA warnings
```

**Key Components:**
- **Inference Engine** (`src/engine/inference.py`): Priority-based rule execution (80-200)
- **Rule System** (`src/rules/compiler.py`): YAML rules compiled to Python with new `load_rules_from_catalogs()` method
- **Catalogs** (`src/core/catalog.py`): 378 items, 134 tasks, 285 destinations
- **Context Enricher** (`src/engine/context_enricher.py`): Enhanced context derivation from city names

**Data Assets (Significantly Enhanced):**
- **227 Rules** across 7 categories (69 new rules added)
- **378 Items** in 7 categories (166 new items added)
- **134 Tasks** in 9 categories with enhanced TSA compliance guidance (43 new tasks)
- **285 Destinations** with comprehensive global coverage (274 new destinations)

**Rule Priorities (Updated Range):**
- **175-200** (Regulatory Critical): TSA/FAA compliance, safety regulations
- **150-174** (Safety Critical): Medical, pregnancy, pet travel
- **120-149** (Essential): Clothing, documents, travel basics  
- **100-119** (Medium-High): Activities, destinations, medical
- **80-99** (Low-Medium): Comfort preferences

**New Input Schema:**
The updated engine uses a simplified dictionary format:
```python
{
    "origin": "New York",              # City name (auto-derives travel type)
    "destination": "Tokyo",            # City name (auto-derives weather, voltage)
    "travel_date": "2026-06-15",       # Auto-derives weather from destination + date
    "duration_days": 5,
    "luggage": "Carry-On",             # User-friendly values
    "purpose": "Leisure Trip",         # User-friendly values
    "activities": ["Hiking", "Photography"],  # Multi-select support
    "gender": "Male",                  # Demographics
    "age": 35,                         # Demographics
    "accommodation": "Hotel or Resort" # Accommodation type
}
```

### PackingWeb - Web Application Layer
Django web application that wraps PackingChecklistAI with user-friendly interface.

**Architecture:**
```
Web Interface (Django) ↔ Adapter Layer ↔ PackingChecklistAI Core
                              ↓
                        BigQuery Analytics
```

**Key Features:**
- Interactive checklist editing (add/remove/adjust quantities)
- **Drag-and-drop interface** for item selection and priority reordering
- 1-10 scale rating system across 4 dimensions
- BigQuery integration for analytics
- Item search from 378-item catalog (updated engine)
- Real-time form validation

## Development Patterns

### Environment Setup
```bash
# Virtual environment is shared across projects
source packingweb_env/bin/activate  # From root directory
```

### Testing Workflow
```bash
# Test itinerary generation
cd ItineraryEvaluationTool-main/tests
python3 test_api_client.py

# Test packing AI core
cd PackingChecklistAI-mb-check-1  
python3 examples/full_demo.py

# Test web application
cd packingweb
python test_packing_api.py

# Integration testing (from root directory)
python test_deployed_app.py
python test_form_comprehensive.py
python test_specific_scenarios.py
python test_with_debugging.py
```

### Adding New Features

**New Packing Rules:**
```bash
cd PackingChecklistAI-mb-check-1/data/rules/
# Add YAML file with rule format, auto-compiles on next run
```

**New Trip Planning Algorithms:**
```bash
cd ItineraryEvaluationTool-main/djangobackend/trip_planning/algorithms/
# Add algorithm file, update adapter layer
```

**New Web Features:**
```bash
cd packingweb/packing_checklist/
# Follow adapter pattern, update views/serializers/templates
```

### Common File Patterns

**Settings Configuration:**
- ItineraryEvaluationTool: `djangobackend/settings/__init__.py` (environment-based)
- PackingWeb: `packingweb/settings/` (standard Django)

**Data Models:**
- Two-model pattern: Django models for API + Algorithm dataclasses for logic
- Adapter layer handles conversion between model types

**Testing:**
- API client tools in `tests/` directories
- Comprehensive scenario testing with diverse travel contexts

## Key Configuration Files

### ItineraryEvaluationTool
- `trip_planning/constants.py`: Schedule budgets, time windows, travel matrices
- `settings/local.py` / `settings/production.py`: Environment configurations
- `dao/poi_loader.py`: POI data management (GCS vs local)

### PackingChecklistAI (Updated Engine - PackingChecklistAI-mb-check-1)
- `data/rules/`: 227 YAML rules across 7 categories  
- `data/items/item_catalog.json`: 378-item catalog with metadata
- `data/contexts/destinations.json`: 285 destinations with comprehensive global coverage

### PackingWeb
- `packingweb/settings/`: Django configuration
- `packing_checklist/adapters/`: Bridge to PackingChecklistAI-mb-check-1 (updated)
- `packing_checklist/dao/bigquery_client.py`: Analytics integration
- `packing_checklist/views.py`: Form handling and API endpoints
- `packing_checklist/serializers.py`: Data serialization for API
- `packing_checklist/models.py`: Django data models
- `PackingChecklistAI-mb-check-1/`: Updated AI engine with enhanced capabilities

## AI Engine Update (January 2026)

### Major Enhancements in PackingChecklistAI-mb-check-1

**Scale Improvements:**
- Rules: 158 → 227 (+69 new rules, +44% increase)
- Items: 212 → 378 (+166 new items, +78% increase)  
- Tasks: 91 → 134 (+43 new tasks, +47% increase)
- Destinations: 11 → 285 (+274 new destinations, +2500% increase)

**API Changes:**
- `load_rules_from_directory()` → `load_rules_from_catalogs()`
- Priority range: 1-180 → 80-200
- Input schema: Complex dataclass → Simple dictionary format
- Enhanced context auto-derivation from city names

**Integration Updates:**
- `packingweb` now uses `PackingChecklistAI-mb-check-1` as the AI engine
- Adapter layer updated to handle new input schema and API
- All catalog paths point to the updated engine
- Maintained backward compatibility for web interface

**Testing Updates:**
- All existing drag-and-drop tests continue to work
- New engine generates more comprehensive checklists (60-80 items typical)
- Enhanced TSA compliance with 54 rules covering all major regulations

## Development Notes

- **No Build Step**: Rules and configurations auto-compile on startup
- **Atomic Design**: All items atomic with hierarchical display via `display_group`
- **Environment Switching**: Development uses local files, production uses cloud storage
- **Adapter Pattern**: Clean separation between web layer and core algorithms
- **BigQuery Integration**: Consistent pattern across both Django applications
- **AI Engine Path**: PackingWeb integrates with `PackingChecklistAI-mb-check-1/` for enhanced capabilities
- **Virtual Environment**: All projects share `packingweb_env` from root directory
- **Code Formatting**: Use `black .` for Python code formatting before commits
- **Testing Strategy**: Both unit tests in individual project directories and integration tests in root directory
- **Deployment**: Use `deploy_packing_to_appengine.sh` for App Engine deployment with automatic versioning

## Dependencies

**ItineraryEvaluationTool:**
- Django==6.0, djangorestframework==3.15.2
- google-cloud-bigquery==3.28.0, PyYAML==6.0.1

**PackingChecklistAI:**
- Python standard library only (no external dependencies)

**PackingWeb:**
- Django==6.0, djangorestframework==3.15.2
- google-cloud-bigquery==3.28.0, PyYAML==6.0.1
- Shared virtual environment with other projects

**Root Directory Test Scripts:**
- Python standard library only
- Uses requests for HTTP testing

**Browser Testing:**
- selenium (for automated browser testing)
- ChromeDriver (install via `./install_chromedriver.sh`)

## API Usage Examples

**Trip Planning:**
```bash
curl -X POST http://127.0.0.1:8000/single_algo/ -H "Content-Type: application/json" -d '{
  "days": 2,
  "destination_id": "Los_Angeles|California|United_States", 
  "experiences": ["CULTURE", "MUSEUM"],
  "schedule": "BALANCED",
  "algorithm": "GREEDY"
}'
```

**Packing Generation:**
```bash
curl -X POST http://localhost:8081/packing_checklist/generate/ -H "Content-Type: application/json" -d '{
  "travel_type": "International",
  "destination": "Japan",
  "duration_days": 5,
  "purpose": "Leisure",
  "activities": ["sightseeing", "photography"]
}'
```

## Drag-and-Drop Interface

PackingWeb features a sophisticated drag-and-drop interface for interactive packing list creation:

### **User Interface Flow**
1. **Generate Checklist**: Fill form and generate items using PackingChecklistAI
2. **Drag Items**: Drag items from "Generated Items" to "My Packing List"
3. **Reorder**: Drag items within "My Packing List" to set priority order
4. **Customize**: Adjust quantities, mark items as packed, remove unwanted items
5. **Submit**: Save selections with priority order preserved

### **Technical Implementation**
- **HTML5 Drag API**: Native drag-and-drop using `draggable="true"` and drag event handlers
- **Priority System**: Items maintain order via `priority` field (1, 2, 3...)
- **Visual Feedback**: Drop zones highlight, dragged items become semi-transparent
- **Real-time Updates**: UI updates immediately when items are moved or modified

### **Key Components**
- `initializeDragAndDrop()`: Main initialization function in packing_form.html
- Drag handles with Font Awesome grip icons (`fa-grip-vertical`)
- Drop zones with visual feedback (`drop-zone-active` class)
- Priority-based sorting and reordering logic
- Selected items Map() for managing user selections

### **Testing Drag-and-Drop Interface**
```bash
# Test drag-and-drop functionality
python test_drag_drop_interface.py

# Test production drag-and-drop behavior
python test_production_drag_drop.py

# Test drag-and-drop order preservation
python test_drag_drop_order_preservation.py
```

### **Data Submission Format**
When users submit via drag-and-drop, the data includes:
```json
{
  "submission_type": "drag_drop_selection",
  "interface_type": "drag_and_drop_v2",
  "selected_items": [
    {
      "item_id": "CLO-UNDERWEAR",
      "name": "Underwear",
      "priority": 1,
      "quantity": 7,
      "packed": false,
      "reasons": "Essential clothing item"
    }
  ]
}
```

## Root Directory Testing Scripts

The root directory contains comprehensive integration test scripts for validating the deployed applications:

### **Core Integration Tests**
- `test_deployed_app.py`: Main integration testing for deployed services
- `test_form_comprehensive.py`: Form validation and submission testing
- `test_specific_scenarios.py`: Scenario-based testing with different travel contexts
- `test_with_debugging.py`: Enhanced testing with debug output

### **Drag-and-Drop Specific Tests**
- `test_drag_drop_interface.py`: Full drag-and-drop workflow testing
- `test_production_drag_drop.py`: Production environment drag-and-drop testing
- `test_drag_drop_order_preservation.py`: Priority order preservation testing
- `test_reshuffling_preservation.py`: Reordering behavior validation

### **Other Specialized Tests**
- `test_404_issue.py`: Specific issue reproduction and testing
- `test_second_submission_issue.py`: Form resubmission testing
- `test_redirect_flow.py`: Navigation flow testing
- `test_bigquery_priority_order.py`: BigQuery data consistency for priority ordering

### **P0 Set Operations Testing**
- `test_p0_set_operations.py`: Core set intersection and minus logic validation
- `test_p0_browser_simulation.py`: Browser-based P0 workflow testing
- `test_p0_intersection_logic.py`: Set intersection algorithm verification
- `test_p0_visual_display.py`: P0 panel visual display testing

### **Performance and Optimization Testing**
- `test_performance_optimization_suite.py`: Comprehensive performance testing
- `test_large_list_drag_drop.py`: Large checklist drag-drop performance
- `test_virtual_scrolling_optimization.py`: Virtual scrolling performance
- `test_throttling_optimization.py`: UI throttling and debouncing
- `test_event_delegation_optimization.py`: Event delegation performance

### **Custom Item Feature Testing**
- `test_add_custom_item_complete.py`: Complete custom item workflow
- `test_auto_add_custom_item.py`: Automatic custom item addition
- `test_custom_item_drag_drop.py`: Custom item drag-drop integration
- `test_manual_custom_item.py`: Manual custom item addition flow

**Running Integration Tests:**
```bash
# Ensure both services are running first:
# Terminal 1: cd ItineraryEvaluationTool-main && python manage.py runserver 0.0.0.0:8080
# Terminal 2: cd packingweb && source ../packingweb_env/bin/activate && python manage.py runserver 0.0.0.0:8081

# Then run tests from root directory:
python test_deployed_app.py
python test_form_comprehensive.py
python test_specific_scenarios.py

# Test drag-and-drop functionality:
python test_drag_drop_interface.py
python test_production_drag_drop.py
python test_drag_drop_order_preservation.py

# Test P0 set operations:
python test_p0_set_operations.py
python test_p0_browser_simulation.py
python test_p0_intersection_logic.py

# Test performance optimizations:
python test_performance_optimization_suite.py
python test_large_list_drag_drop.py

# Test custom item functionality:
python test_add_custom_item_complete.py
python test_custom_item_drag_drop.py

# Browser-based testing (requires ChromeDriver):
./install_chromedriver.sh  # Install ChromeDriver first
python test_browser_comprehensive.py
ENV=production python test_browser_p0.py
cd packingweb && python test_browser_p0.py
```

## Browser Testing

### **ChromeDriver Setup**
```bash
# Install ChromeDriver for your system
./install_chromedriver.sh
```

### **Browser Test Features**
- **Complete user workflow testing** (form submission → drag-and-drop → data persistence)
- **P0 logic verification** (set intersection and set minus operations)
- **Drag-and-drop interface validation** (priority ordering, quantity adjustments)
- **BigQuery data validation** (submission processing and analytics)
- **Cross-browser compatibility** (Chrome/Chromium support)

### **Key Browser Tests**
```bash
# Comprehensive browser workflow testing
python test_browser_comprehensive.py

# P0 logic and drag-drop validation  
python test_browser_p0.py
cd packingweb && python test_browser_p0.py

# Production environment browser testing
ENV=production python test_browser_p0.py
cd packingweb && ENV=production python test_browser_p0.py

# Performance optimization testing
python test_performance_optimization_suite.py
python test_large_list_drag_drop.py
python test_virtual_scrolling_optimization.py
```
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Running the Server
```bash
python manage.py runserver 0.0.0.0:8080
```

### Code Formatting
```bash
black .
```

### Testing
```bash
# Run the main API test tool (start server first)
cd tests
python3 test_api_client.py

# Test different configurations
python3 test_api_client.py 3 GREEDY PACKED
python3 test_api_client.py 1 DP RELAXED

# Run other test scripts
python3 test_category_matching.py
python3 test_consistency.py
python3 test_multiday_adapter.py

# Show available destination IDs
python3 show_destination_ids.py
```

## Architecture Overview

This is a Django REST API service for generating optimized multi-day trip itineraries using various planning algorithms. The codebase follows a layered architecture with clear separation of concerns:

### Core Layers

1. **API Layer** (`views/`) - Django REST Framework endpoints
2. **Adapter Layer** (`adapters/`) - Converts between Django models and algorithm dataclasses
3. **Algorithm Layer** (`trip_planning/algorithms/`) - Core optimization algorithms
4. **Data Access Layer** (`dao/`) - External data sources (Google Cloud Storage, BigQuery)

### Key Design Patterns

- **Adapter Pattern**: Bridges Django models ↔ Algorithm dataclasses
- **Data Access Object (DAO)**: Encapsulates external data sources  
- **Strategy Pattern**: Multiple algorithm implementations with common interface

### Environment Configuration

The app uses environment-based configuration via `djangobackend/settings/__init__.py`:

- **Development Mode** (default): Uses local JSON files and `config.json`
- **Production Mode** (`ENV=production`): Uses Google Cloud Storage for POI data and configuration

### Data Models

**Two separate data model systems:**

1. **Django Models** (`dao/poi.py`): JSON serialization, API compatibility
2. **Algorithm Dataclasses** (`trip_planning/entities.py`): Type safety, algorithm-friendly formats

The adapter layer handles conversion between these models, including:
- `zone: int` ↔ `zone: str`
- `duration_min: int` ↔ `duration: timedelta`  
- `categories: List[str]` ↔ `categories: Set[str]`

### Trip Planning Algorithms

**Greedy Heuristic** (`algorithms/greedy_heuristic.py`):
- Single-pass constructive approach
- Multi-objective scoring (popularity, travel time, diversity)
- O(days × POIs²) complexity

**Dynamic Programming** (`algorithms/dynamic_programming.py`):
- Resource-bounded DP over time-expanded DAG
- State space: `(elapsed_time, coverage_mask, visited_POIs)`
- Near-optimal solutions with Pareto pruning

### Key Configuration Files

- `trip_planning/constants.py`: Schedule budgets, time windows, travel time matrix
- `settings/local.py`: Development Django settings
- `settings/production.py`: Production Django settings
- `settings/app_config.py`: Application-specific configuration

### API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/single_algo/` | Generate itinerary with single algorithm |
| `/all_algos/` | Generate itineraries with multiple algorithms |
| `/single_algo_rating/` | User study rating interface |
| `/user_choice/` | User preference input form |

### Testing Structure

The `tests/` directory contains:
- `test_api_client.py`: Main API testing tool with configurable parameters
- Algorithm-specific tests for consistency and category matching
- Sample API response JSON files for reference
- Utility scripts for destination ID formatting
# Trip Planning Data Collection Service

A Django REST API service for generating optimized multi-day trip itineraries using various planning algorithms. This service supports multi-day trip planning with user preferences for experiences, schedule intensity, and budget constraints.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Core Modules](#core-modules)
- [Algorithms](#algorithms)
- [API Usage](#api-usage)
- [Development](#development)
- [Deployment](#deployment)

---

## Overview

The Trip Planning Data Collection Service generates optimized itineraries for tourists by:

- **Planning multi-day trips** (1-7 days) across destinations
- **Matching POIs** to user preferences (culture, museums, landmarks, etc.)
- **Optimizing schedules** based on travel intensity (relaxed, balanced, packed)
- **Respecting constraints** like POI opening hours, travel times, and user availability
- **Supporting multiple algorithms** (Greedy heuristic, Dynamic Programming)

### Key Features

- ✅ **Multi-day trip planning** with intelligent POI scheduling
- ✅ **Time-aware optimization** using hourly visit suitability scores
- ✅ **Category diversity** to maximize experience variety
- ✅ **No duplicate visits** across multiple days
- ✅ **RESTful API** with Django REST Framework
- ✅ **Google Cloud integration** for POI data and user study storage

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Django REST API                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Views (API Endpoints)                        │   │
│  │  - single_algo_view.py (single algorithm planning)   │   │
│  │  - all_algo_view.py (multi-algorithm comparison)     │   │
│  │  - single_algo_rating_view.py (user study rating)    │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Adapter Layer                           │   │
│  │  - Converts Django models ↔ Algorithm dataclasses    │   │
│  │  - Handles data format transformations               │   │
│  │  - Routes to appropriate algorithm                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Trip Planning Algorithms                     │   │
│  │  - Greedy Heuristic (fast, single-pass)              │   │
│  │  - Dynamic Programming (optimal, resource-bounded)   │   │
│  └──────────────────────────────────────────────────────┘   │
│                          ↓                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Data Access Layer (DAO)                 │   │
│  │  - POI data loading (Google Cloud Storage)           │   │
│  │  - BigQuery integration (user study data)            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Design Patterns

1. **Adapter Pattern**: `adapters/` module bridges Django models and algorithm dataclasses
2. **Data Access Object (DAO)**: `dao/` module encapsulates external data sources
3. **Strategy Pattern**: Multiple algorithm implementations (Greedy, DP) with common interface

---

## Project Structure

```
ItineraryEvaluationTool/
├── manage.py                     # Django management script
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container configuration
│
├── djangobackend/                # Main Django application
│   ├── settings/                 # Django settings
│   │   ├── __init__.py          # Environment-based config loader
│   │   ├── local.py             # Development settings
│   │   ├── production.py        # Production settings
│   │   ├── app_config.py        # App-specific configuration
│   │   └── config.json          # Local config (dev mode)
│   │
│   ├── trip_planning/            # Core planning algorithms
│   │   ├── entities.py          # POI and User dataclasses
│   │   ├── constants.py         # Scheduling constants (budgets, time windows)
│   │   ├── utils.py             # Shared utility functions
│   │   └── algorithms/
│   │       ├── greedy_heuristic.py       # Greedy algorithm
│   │       └── dynamic_programming.py    # DP algorithm
│   │
│   ├── adapters/                 # Django ↔ Algorithms bridge
│   │   ├── trip_planning_adapter.py  # Main adapter with conversion logic
│   │   └── planning_utils.py         # Helper functions
│   │
│   ├── views/                    # API endpoints
│   │   ├── single_algo_view.py          # Single algorithm planning
│   │   ├── all_algo_view.py             # Multi-algorithm comparison
│   │   ├── single_algo_rating_view.py   # User study rating interface
│   │   ├── user_choice_view.py          # User preference form
│   │   ├── prolific_id_input_view.py    # User study ID entry
│   │   └── exit_code_view.py            # Study completion
│   │
│   ├── serializers/              # Request/response validation
│   │   ├── single_algo_serializer.py
│   │   ├── all_algo_serializer.py
│   │   └── single_algo_rating_serializer.py
│   │
│   ├── dao/                      # Data Access Objects
│   │   ├── poi.py               # POI model definition
│   │   ├── poi_loader.py        # POI data loading (GCS/local)
│   │   ├── gcs_client.py        # Google Cloud Storage client
│   │   ├── bigquery_client.py   # BigQuery client (user study data)
│   │   └── city_id_converter.py # City name normalization
│   │
│   ├── entities/                 # Django models
│   │   └── input_entities.py    # Request/response models (Itinerary, etc.)
│   │
│   ├── utils/                    # Utility modules
│   │   └── enum_utils.py        # Enum conversion helpers
│   │
│   ├── templates/                # HTML templates (user study UI)
│   ├── static/                   # CSS, JS assets
│   ├── urls.py                   # URL routing
│   ├── wsgi.py                   # WSGI entry point
│   └── asgi.py                   # ASGI entry point
│
└── docs/                         # Documentation (archived)
    ├── MULTI_DAY_IMPLEMENTATION.md
    └── REFACTORING_SUMMARY.md
```

---

## Core Modules

### 1. Trip Planning (`trip_planning/`)

The core algorithm implementation for generating optimized itineraries.

#### **entities.py** - Data Models

```python
@dataclass
class POI:
    """Point of Interest with scheduling metadata"""
    id: int
    name: str
    zone: str                          # Geographic zone for travel time
    opening_time: time
    closing_time: time
    duration: timedelta                # Visit duration
    popularity: float                  # Base popularity score (1-5)
    categories: Set[str]               # Experience types
    cost_category: str                 # Budget level ($, $$, $$$)
    holidays: Set[str]                 # Closure dates
    hourly_visit_suitability: Dict[str, float]  # Time-of-day scores

@dataclass
class User:
    """User preferences and trip configuration"""
    days: int                          # Trip length
    experiences: Set[str]              # Desired experience types
    schedule: str                      # "Relaxed", "Balanced", or "Packed"
    budget: str                        # "$", "$$", or "$$$"
    availability: List[Tuple[time, time]]  # Available time windows
```

#### **constants.py** - Scheduling Parameters

```python
# Daily schedule budgets (elapsed time from day start to last visit end)
SCHEDULE_BUDGET = {
    "Relaxed": timedelta(hours=5),   # Finish by 14:00
    "Balanced": timedelta(hours=7),  # Finish by 16:00
    "Packed": timedelta(hours=9),    # Finish by 18:00
}

# Daily time windows
DAY_START = datetime.strptime("09:00", "%H:%M")
DAY_END = datetime.strptime("20:00", "%H:%M")

# Inter-zone travel time matrix (minutes)
T_zone = {
    1: {1: 10, 2: 15, 3: 20, ...},
    2: {1: 15, 2: 10, 3: 15, ...},
    ...
}
```

#### **utils.py** - Helper Functions

Key utility functions:
- `filter_by_experience_and_budget()` - POI filtering
- `is_open()` - Check POI availability
- `fits_user_availability()` - Validate time windows
- `get_time_adjusted_popularity()` - Time-aware scoring
- `travel()` - Calculate travel time between POIs
- `next_available_time()` - Earliest feasible visit time

### 2. Algorithms (`trip_planning/algorithms/`)

#### **greedy_heuristic.py** - Greedy Algorithm

**Approach**: Single-pass constructive heuristic

**Complexity**: O(days × POIs²)

**Scoring Function**:
```python
score = w_pop × popularity
      - w_travel × travel_time
      - w_wait × wait_time
      + w_urgency × urgency
      + w_div × diversity_bonus
```

**Features**:
- Fast execution
- Always produces valid plans
- Multi-objective optimization
- Category diversity tracking

#### **dynamic_programming.py** - Dynamic Programming Algorithm

**Approach**: Resource-bounded DP over time-expanded DAG

**Complexity**: O(days × POIs × anchors × states)

**State Space**: `(elapsed_time, coverage_mask, visited_POIs)`

**Features**:
- Near-optimal solutions
- Pareto pruning for efficiency
- Explicit resource tracking
- Anchor-based time discretization

### 3. Adapters (`adapters/`)

#### **trip_planning_adapter.py** - Data Transformation Layer

**Key Functions**:

```python
def convert_poi_to_trip_planning(dao_poi: DAO_POI) -> TP_POI:
    """Convert Django POI model → Algorithm dataclass"""

def convert_to_user(days, experiences, schedule, budget) -> User:
    """Convert API parameters → User dataclass"""

def convert_zone_matrix(T_zone_int) -> T_zone_str:
    """Convert integer zones → string zones"""

def plan_multiday_trip_greedy(...) -> Itinerary:
    """Main entry point for Greedy multi-day planning"""

def plan_multiday_trip_dp(...) -> Itinerary:
    """Main entry point for DP multi-day planning"""
```

**Data Transformations**:

| Django Model | Algorithm Dataclass |
|-------------|---------------------|
| `zone: int` | `zone: str` |
| `duration_min: int` | `duration: timedelta` |
| `categories: List[str]` | `categories: Set[str]` |
| `timestamp_sec: int` | `datetime` |

### 4. Data Access (`dao/`)

#### **poi_loader.py** - POI Data Management

```python
ALL_POIS_BY_DESTINATION = {
    "Los_Angeles|California|United_States": [POI(...), ...],
    ...
}
```

**Features**:
- Environment-aware loading (GCS in production, local JSON in dev)
- Caches POIs in memory for performance
- Supports multiple destinations

#### **gcs_client.py** - Google Cloud Storage

```python
def get_app_config() -> str:
    """Load app configuration from GCS"""

def get_pois_file() -> str:
    """Load POI data from GCS"""
```

#### **bigquery_client.py** - User Study Data

```python
def insert_itinerary_rating(data: dict):
    """Store user ratings for itineraries"""

def get_num_of_itinerary_rating(prolific_id: str) -> int:
    """Count ratings submitted by user"""
```

### 5. Views (`views/`)

#### **single_algo_view.py** - Single Algorithm Planning

**Endpoint**: `POST /single_algo/`

**Request**:
```json
{
  "days": 2,
  "destination_id": "Los_Angeles|California|United_States",
  "experiences": ["CULTURE", "MUSEUM"],
  "transportations": ["CAR"],
  "schedule": "BALANCED",
  "algorithm": "GREEDY",
  "include_meal": false
}
```

**Response**:
```json
{
  "itinerary_id": "uuid-here",
  "places": [
    {
      "place_id": "griffith_observatory",
      "place_name": "Griffith Observatory",
      "from_timestamp_sec": 1736960400,
      "to_timestamp_sec": 1736974800,
      "place_category": ["museum", "culture", "landmark"]
    },
    ...
  ],
  "planning_algo": "GREEDY",
  "algo_version": "0.5-multiday-adapted",
  "trip_start_date": "2025-01-15T09:00:00",
  "days_requested": 2,
  "note": "Trip planning with 2 day(s)"
}
```

#### **all_algo_view.py** - Multi-Algorithm Comparison

**Endpoint**: `POST /all_algos/`

**Purpose**: Generate itineraries with multiple algorithms for A/B testing

**Request**: Same as single_algo, but with:
```json
{
  "algorithms": ["GREEDY", "DP"]
}
```

**Response**: Returns multiple itineraries (one per algorithm)

---

## Algorithms

### Greedy Heuristic

**Algorithm Type**: Constructive heuristic

**How It Works**:

1. **Initialize**: Start at day 1, 9:00 AM
2. **Greedy Selection**: At each step, choose the highest-scoring feasible POI
3. **State Update**: Add POI to plan, advance time, mark as visited
4. **Repeat**: Continue until no more POIs fit in the day
5. **Next Day**: Reset time window, continue with unvisited POIs

**Scoring Factors**:
- **Popularity**: Base attraction quality (weighted by time-of-day suitability)
- **Travel Time**: Penalty for distance from current location
- **Wait Time**: Penalty for early arrival (before opening)
- **Urgency**: Bonus for POIs closing soon
- **Diversity**: Bonus for underrepresented categories

**Pros**: Fast, always produces valid plans, good results
**Cons**: Not guaranteed optimal, greedy choices may miss better sequences

### Dynamic Programming

**Algorithm Type**: Exact optimization with Pareto pruning

**How It Works**:

1. **Build DAG**: Create time-anchored candidate visits (nodes) with feasibility edges
2. **State Space**: Track `(elapsed_time, coverage_mask, visited_POIs)` at each node
3. **Forward DP**: Propagate states through DAG in topological order
4. **Resource Budget**: Enforce total elapsed time ≤ SCHEDULE_BUDGET
5. **Pareto Prune**: Keep only non-dominated states at each node
6. **Backtrack**: Recover optimal path from terminal node

**State Representation**:
```python
(r, m, v) where:
  r = elapsed minutes from day start (bucketed)
  m = 8-bit category coverage mask
  v = bitmask of visited POI IDs
```

**Pros**: Near-optimal solutions, handles complex constraints
**Cons**: Slower than greedy, state space can grow large

---

## API Usage

### Quick Start

1. **Start the server**:
   ```bash
   python manage.py runserver
   ```

2. **Plan a 2-day trip**:
   ```bash
   curl -X POST http://127.0.0.1:8000/single_algo/ \
     -H "Content-Type: application/json" \
     -d '{
       "days": 2,
       "destination_id": "Los_Angeles|California|United_States",
       "experiences": ["CULTURE", "MUSEUM", "LANDMARK"],
       "transportations": ["CAR"],
       "schedule": "BALANCED",
       "algorithm": "GREEDY",
       "include_meal": false
     }'
   ```

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/single_algo/` | POST | Generate itinerary with single algorithm |
| `/all_algos/` | POST | Generate itineraries with multiple algorithms |
| `/single_algo_rating/` | GET/POST | User study rating interface |
| `/user_choice/` | GET/POST | User preference input form |
| `/prolific_id/` | GET/POST | User study ID entry |
| `/exit_code/` | GET | Study completion redirect |

### Request Parameters

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `days` | int | 1-7 | Trip duration |
| `destination_id` | string | `"Los_Angeles\|California\|United_States"` | Destination identifier |
| `experiences` | array | `["CULTURE", "MUSEUM", "LANDMARK", ...]` | Desired experience types |
| `transportations` | array | `["CAR", "BUS", "TRAIN", ...]` | Transportation modes (not used yet) |
| `schedule` | string | `"RELAXED"`, `"BALANCED"`, `"PACKED"` | Travel intensity |
| `algorithm` | string | `"GREEDY"`, `"DP"` | Planning algorithm |
| `include_meal` | boolean | `true`, `false` | Include meal planning (not used yet) |

### Experience Types

Available experience categories:
- `AMUSEMENT` - Theme parks, entertainment venues
- `BEACH` - Coastal attractions
- `CULTURE` - Cultural sites, theaters
- `HISTORY` - Historical landmarks
- `LANDMARK` - Notable points of interest
- `MOUNTAIN` - Mountain attractions
- `MUSEUM` - Museums, galleries
- `PARK` - Parks, gardens
- `OTHERS` - Other attractions

### Schedule Types

| Schedule | Daily Budget | Typical End Time |
|----------|--------------|------------------|
| `RELAXED` | 5 hours | 14:00 (2 PM) |
| `BALANCED` | 7 hours | 16:00 (4 PM) |
| `PACKED` | 9 hours | 18:00 (6 PM) |

---

## Development

### Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment** (development mode):
   ```bash
   # No environment variable needed - defaults to local mode
   # Loads POIs from djangobackend/dao/sample_poi_data.json
   # Uses djangobackend/settings/config.json
   ```

3. **Run server**:
   ```bash
   python manage.py runserver 0.0.0.0:8080
   ```

4. **Format code** (before committing):
   ```bash
   black .
   ```

### Environment Modes

The application uses environment-based configuration:

```python
# settings/__init__.py
def is_production() -> bool:
    return os.environ.get("ENV") == "production"
```

**Development Mode** (default):
- POIs loaded from local JSON file
- Config loaded from `settings/config.json`
- Debug mode enabled

**Production Mode** (`ENV=production`):
- POIs loaded from Google Cloud Storage
- Config loaded from GCS
- Debug mode disabled
- Requires GCP credentials

### Adding New Algorithms

1. **Create algorithm file** in `trip_planning/algorithms/`:
   ```python
   # trip_planning/algorithms/my_algorithm.py
   from ..entities import POI, User

   def plan_trip_my_algorithm(
       user: User,
       pois: List[POI],
       T_zone: Dict,
       params: MyParams
   ) -> Dict[int, List[Tuple[POI, datetime, datetime]]]:
       # Implementation here
       pass
   ```

2. **Add adapter function** in `adapters/trip_planning_adapter.py`:
   ```python
   def plan_multiday_trip_my_algo(...):
       # Convert inputs
       # Call algorithm
       # Convert outputs
       return itinerary
   ```

3. **Update views** to call new adapter function

4. **Add to PlanningAlgo enum** in `entities/input_entities.py`:
   ```python
   class PlanningAlgo(Enum):
       ALGO_MY_ALGO = "MY_ALGO"
   ```

### Testing

**Manual API Testing**:
```bash
# Test 1-day trip
curl -X POST http://127.0.0.1:8000/single_algo/ \
  -H "Content-Type: application/json" \
  -d @test_1day.json

# Test 2-day trip
curl -X POST http://127.0.0.1:8000/single_algo/ \
  -H "Content-Type: application/json" \
  -d @test_2day.json
```

**Check Server Logs**:
The server prints debug information:
```
================================================================================
API REQUEST DEBUG
================================================================================
Request data: {...}

Looking for destination_id: 'Los_Angeles|California|United_States'
Available destination_ids: ['Los_Angeles|California|United_States']
✓ Found 30 POIs

Using TripPlanningAlgorithms adapter for 2 day(s)
```

### Troubleshooting

**Empty Places Array**:
- Check destination ID format: `"Los_Angeles|California|United_States"`
- Try adding more experience types
- Check server console for "✓ Found N POIs"

**Import Errors**:
- Ensure all `__init__.py` files exist
- Check relative import paths (`.`, `..`, `...`)
- Restart server after code changes

**GCS Authentication Errors** (production mode):
```bash
gcloud auth application-default login
```

---

## Deployment

### Local Docker

**Build and run** (development):
```bash
gcloud auth application-default login
docker build -t backend:latest .
docker run -it -p 8080:8080 \
    -v $HOME/.config/gcloud:/root/.config/gcloud \
    backend:latest
```

**Run** (production):
```bash
docker run -it -p 8080:8080 \
    -v $HOME/.config/gcloud:/root/.config/gcloud \
    -e SECRET_KEY="your-secret-key" \
    -e ENV="production" \
    backend:latest
```

### Google Cloud Run

**Publish to Artifact Registry**:
```bash
# Build for multiple architectures
docker buildx build --platform linux/amd64,linux/arm64 -t ItineraryEvaluationTool .

# Tag for Artifact Registry
docker tag ItineraryEvaluationTool \
  us-central1-docker.pkg.dev/flyenjoy-1052d/cloud-run/planning-data-collection:1.0

# Configure Docker auth
gcloud auth configure-docker us-central1-docker.pkg.dev

# Push to registry
docker push \
  us-central1-docker.pkg.dev/flyenjoy-1052d/cloud-run/planning-data-collection:1.0
```

**Deploy to Cloud Run**:
- Image: `us-central1-docker.pkg.dev/flyenjoy-1052d/cloud-run/planning-data-collection:1.0`
- Environment variables:
  - `ENV=production`
  - `SECRET_KEY=<django-secret>`

---

## Architecture Decisions

### Why Adapter Pattern?

**Problem**: Django models differ from algorithm dataclasses
- Different field names (`duration_min` vs `duration`)
- Different types (`int` vs `timedelta`, `str` vs `Set[str]`)
- Different zone representations (`int` vs `str`)

**Solution**: Adapter layer translates between the two
- Single source of truth for algorithms
- Django layer handles API concerns
- Clean separation of concerns

### Why Local Algorithm Copy?

**Previous**: External TripPlanningAlgorithms repository via sys.path
**Current**: Local `trip_planning/` module

**Benefits**:
- No external dependency
- Simpler deployment
- Easier debugging
- Version control in single repo

### Why Two Data Models?

**Django Models** (`dao/poi.py`):
- JSON serialization
- Database compatibility
- API request/response format

**Algorithm Dataclasses** (`trip_planning/entities.py`):
- Type safety
- Immutability
- Algorithm-friendly format (timedelta, Set, etc.)

---

## License

[Add license information]

## Contributors

[Add contributor information]

## Contact

[Add contact information]

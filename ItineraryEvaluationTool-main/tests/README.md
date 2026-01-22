# Test Scripts and Utilities

This folder contains test scripts and utilities for the trip planning API.

## Utility Scripts

### `show_destination_ids.py`
Shows how to format destination IDs for API requests.

**Usage:**
```bash
python3 show_destination_ids.py
```

**Output:**
- Lists available cities from POI data
- Shows the correct `destination_id` format for API requests
- Example: "Los Angeles, California, United States" → `"Los_Angeles|California|United_States"`

---

## Test Scripts

### `test_api_client.py` ⭐ **Main Testing Tool**
Tests the trip planning API with different parameters.

**Usage:**
```bash
# Default: 2-day trip, GREEDY algorithm, BALANCED schedule
python3 test_api_client.py

# Custom parameters
python3 test_api_client.py [days] [algorithm] [schedule]

# Examples:
python3 test_api_client.py 3 GREEDY PACKED
python3 test_api_client.py 1 DP RELAXED
```

**Parameters:**
- `days`: 1-7 (default: 2)
- `algorithm`: GREEDY, DP, DUMMY (default: GREEDY)
- `schedule`: RELAXED, BALANCED, PACKED (default: BALANCED)

**What it does:**
- Sends POST requests to `/single_algo/` endpoint
- Displays formatted itinerary results
- Saves responses to `trip_*days_*algorithm_*schedule.json` files

**⚠️ Note:** Currently uses old API parameters (`transportations`, `include_meal`). Needs updating to use `budget` and `availability` instead.

---

### `test_category_matching.py`
Tests that POI categories match user experience preferences.

**Usage:**
```bash
python3 test_category_matching.py
```

**What it tests:**
- Category alias matching (e.g., "culture" matches "cultural")
- The `intersects()` function from planning utilities

---

### `test_consistency.py`
Validates that POI categories are consistent with API enums.

**Usage:**
```bash
python3 test_consistency.py
```

**What it checks:**
- POI categories in the JSON data
- Comparison with `Experience` enum values
- Reports any mismatches or inconsistencies

---

### `test_multiday_adapter.py`
Tests the multi-day trip planning adapter layer.

**Usage:**
```bash
python3 test_multiday_adapter.py
```

**What it tests:**
- Data conversion between Django models and algorithm dataclasses
- Adapter layer functionality
- Multi-day trip planning integration

---

## Sample Output Files

These JSON files contain example API responses saved by `test_api_client.py`:

- **`trip_1days_greedy_balanced.json`** - 1-day trip, GREEDY algorithm, BALANCED schedule
- **`trip_2days_greedy_balanced.json`** - 2-day trip, GREEDY algorithm, BALANCED schedule
- **`trip_2days_dp_balanced.json`** - 2-day trip, DP algorithm, BALANCED schedule

### Example Structure:
```json
{
  "itinerary_id": "uuid",
  "places": [
    {
      "place_id": "LosAngeles-CA-US-3",
      "place_name": "Santa Monica Pier",
      "from_timestamp_sec": 1736960400,
      "to_timestamp_sec": 1736967600,
      "place_category": ["amusement", "landmark", "beach"]
    }
  ],
  "planning_algo": "GREEDY",
  "algo_version": "0.5-multiday-adapted",
  "trip_start_date": "2025-01-15T09:00:00",
  "days_requested": 1,
  "note": "Single-day trip planning"
}
```

---

## Running Tests

Make sure the Django server is running before running API tests:

```bash
# From the ItineraryEvaluationTool directory
python3 manage.py runserver 0.0.0.0:8080
```

Then in another terminal:
```bash
cd tests
python3 test_api_client.py
```

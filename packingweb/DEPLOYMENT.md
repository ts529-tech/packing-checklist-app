# Packing Checklist App - Deployment Configuration

## 🏗️ **Same GCP Project as Itinerary Tool + Data Isolation**

### **Configuration Overview**
- **GCP Project**: `flyenjoy-1052d` (same as ItineraryEvaluationTool)
- **Dataset**: `planning_data` (shared with itinerary tool)
- **Tables**: Isolated packing-specific tables

### **Data Isolation Strategy**

```
GCP Project: flyenjoy-1052d
└── Dataset: planning_data
    ├── Itinerary Tables:
    │   ├── prolific_user_feedback_2025_08
    │   └── prolific_user_feedback_staging
    │
    └── Packing Tables (NEW):
        ├── packing_user_feedback_2025
        ├── packing_user_feedback_staging
        ├── packing_generation_events_2025
        └── packing_generation_events_staging
```

## 🔧 **Environment Configuration**

### **Development Mode** (Default)
```bash
# No environment variable needed - defaults to development
cd "/Users/tanmoysen/Downloads/Packing Checklist App/packingweb"
source ../packingweb_env/bin/activate
python manage.py runserver 0.0.0.0:8081
```

**Behavior:**
- ✅ All features work (generation, rating, editing)
- ❌ No BigQuery insertions (prints debug messages)
- ✅ Uses local SQLite database
- ✅ Uses in-memory cache

### **Production Mode**
```bash
# Set environment variable
export ENV=production

# Make sure GCP credentials are configured (same as itinerary tool)
# Should already be set if itinerary tool works

cd "/Users/tanmoysen/Downloads/Packing Checklist App/packingweb"
source ../packingweb_env/bin/activate
python manage.py runserver 0.0.0.0:8081
```

**Behavior:**
- ✅ All features work
- ✅ All ratings/events sent to BigQuery
- ✅ Uses production database settings
- ✅ Full analytics data collection

## 📊 **BigQuery Schema**

### **User Feedback Table** (`packing_user_feedback_2025`)
```sql
CREATE TABLE `flyenjoy-1052d.planning_data.packing_user_feedback_2025` (
  timestamp TIMESTAMP,
  user_id STRING,
  checklist_id STRING,
  algorithm STRING,
  checklist_details STRING,
  overall_rating INT64,
  completeness_rating INT64,
  relevance_rating INT64,
  practicality_rating INT64,
  user_comments STRING,
  items_added_count INT64,
  items_removed_count INT64,
  items_modified_count INT64,
  context_details STRING
);
```

### **Generation Events Table** (`packing_generation_events_2025`)
```sql
CREATE TABLE `flyenjoy-1052d.planning_data.packing_generation_events_2025` (
  timestamp TIMESTAMP,
  user_id STRING,
  checklist_id STRING,
  algorithm STRING,
  context_details STRING,
  items_count INT64,
  tasks_count INT64,
  rules_activated INT64
);
```

## 🔐 **Authentication Requirements**

**For Production Mode:**
- Uses same GCP credentials as ItineraryEvaluationTool
- No additional setup required if itinerary tool works
- Service account needs BigQuery access to `flyenjoy-1052d.planning_data`

## 🚀 **Testing Both Modes**

### **Test Development Mode:**
```bash
# Default - no ENV variable
python test_packing_api.py
# Look for: "Development mode: BigQuery ... insertion skipped"
```

### **Test Production Mode:**
```bash
export ENV=production
python test_packing_api.py
# Look for actual BigQuery insertions (no skip messages)
```

## 📈 **Data Analytics**

### **Query Examples**

**Packing Checklist Usage:**
```sql
SELECT 
  COUNT(*) as total_checklists,
  AVG(overall_rating) as avg_rating,
  AVG(items_added_count) as avg_items_added
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY);
```

**Compare Itinerary vs Packing Usage:**
```sql
-- Itinerary data
SELECT 'itinerary' as tool, COUNT(*) as usage 
FROM `flyenjoy-1052d.planning_data.prolific_user_feedback_2025_08`

UNION ALL

-- Packing data  
SELECT 'packing' as tool, COUNT(*) as usage
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`;
```

## 🎯 **Current Status**

### ✅ **What's Working:**
- **Same GCP project** as itinerary tool (`flyenjoy-1052d`)
- **Isolated data tables** for packing vs itinerary 
- **Environment-based switching** (dev/prod)
- **Full feature compatibility** in both modes
- **Consistent authentication** with itinerary tool

### 🔧 **To Enable Production Mode:**
1. Ensure GCP credentials are configured (same as itinerary tool)
2. Run: `export ENV=production`
3. Restart server
4. BigQuery insertions will automatically start

### 📱 **Access Points:**
- **Web Interface:** http://localhost:8081/
- **API Endpoints:** http://localhost:8081/packing_checklist/
- **Test Suite:** `python test_packing_api.py`

**The packing checklist app now shares the same GCP infrastructure as the itinerary tool while maintaining complete data isolation!** 🎉
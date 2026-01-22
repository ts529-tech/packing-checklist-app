-- COMPREHENSIVE BIGQUERY ANALYSIS FOR PACKING CHECKLIST DATA
-- This query provides extensive analysis of all data inserted into BigQuery
-- Project: flyenjoy-1052d, Dataset: planning_data

-- ========================================
-- 1. USER FEEDBACK/RATINGS TABLE ANALYSIS
-- ========================================

-- Table: packing_user_feedback_2025 (production) / packing_user_feedback_staging (development)

-- 1.1 Overall Summary of User Feedback
SELECT 
  'USER_FEEDBACK_SUMMARY' as analysis_type,
  COUNT(*) as total_ratings,
  COUNT(DISTINCT user_id) as unique_users,
  COUNT(DISTINCT checklist_id) as unique_checklists,
  MIN(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as earliest_rating,
  MAX(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as latest_rating,
  AVG(overall_rating) as avg_overall_rating,
  AVG(completeness_rating) as avg_completeness_rating,
  AVG(relevance_rating) as avg_relevance_rating,
  AVG(practicality_rating) as avg_practicality_rating
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`

UNION ALL

-- 1.2 Rating Distribution Analysis
SELECT 
  'RATING_DISTRIBUTION' as analysis_type,
  overall_rating as metric_value,
  COUNT(*) as count,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage,
  NULL as avg_value,
  NULL as avg_value2,
  NULL as avg_value3,
  NULL as avg_value4
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
GROUP BY overall_rating
ORDER BY overall_rating

UNION ALL

-- 1.3 Most Active Users by Ratings
SELECT 
  'TOP_USERS_BY_RATINGS' as analysis_type,
  user_id as metric_value,
  COUNT(*) as count,
  AVG(overall_rating) as avg_overall_rating,
  AVG(completeness_rating) as avg_completeness_rating,
  AVG(relevance_rating) as avg_relevance_rating,
  AVG(practicality_rating) as avg_practicality_rating,
  NULL as avg_value4
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
GROUP BY user_id
HAVING COUNT(*) > 1
ORDER BY count DESC
LIMIT 10;

-- ========================================
-- 2. DETAILED USER FEEDBACK RECORDS
-- ========================================

-- 2.1 All User Feedback Records with Parsed Details
SELECT 
  timestamp,
  user_id,
  checklist_id,
  algorithm,
  overall_rating,
  completeness_rating,
  relevance_rating,
  practicality_rating,
  user_comments,
  items_added_count,
  items_removed_count,
  items_modified_count,
  -- Parse context details to extract travel information
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.travel_type') as travel_type,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64) as duration_days,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.luggage_type') as luggage_type,
  JSON_EXTRACT(PARSE_JSON(context_details), '$.activities') as activities,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.accommodation') as accommodation,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.gender') as gender,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.age') AS INT64) as age,
  -- Parse checklist details to extract item information
  JSON_EXTRACT(PARSE_JSON(checklist_details), '$.items') as items_json,
  ARRAY_LENGTH(JSON_EXTRACT_ARRAY(PARSE_JSON(checklist_details), '$.items')) as total_items_in_checklist
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
ORDER BY PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) DESC
LIMIT 50;

-- ========================================
-- 3. GENERATION EVENTS TABLE ANALYSIS
-- ========================================

-- Table: packing_generation_events_2025 (production) / packing_generation_events_staging (development)

-- 3.1 Overall Summary of Generation Events
SELECT 
  'GENERATION_EVENTS_SUMMARY' as analysis_type,
  COUNT(*) as total_generations,
  COUNT(DISTINCT user_id) as unique_users,
  COUNT(DISTINCT checklist_id) as unique_checklists,
  MIN(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as earliest_generation,
  MAX(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as latest_generation,
  AVG(items_count) as avg_items_count,
  AVG(tasks_count) as avg_tasks_count,
  AVG(rules_activated) as avg_rules_activated
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`

UNION ALL

-- 3.2 Algorithm Usage Analysis
SELECT 
  'ALGORITHM_USAGE' as analysis_type,
  algorithm as metric_value,
  COUNT(*) as count,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage,
  AVG(items_count) as avg_items,
  AVG(tasks_count) as avg_tasks,
  AVG(rules_activated) as avg_rules,
  NULL as avg_value4
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY algorithm

UNION ALL

-- 3.3 Most Active Generation Users
SELECT 
  'TOP_USERS_BY_GENERATIONS' as analysis_type,
  user_id as metric_value,
  COUNT(*) as count,
  AVG(items_count) as avg_items,
  AVG(tasks_count) as avg_tasks,
  AVG(rules_activated) as avg_rules,
  NULL as avg_value3,
  NULL as avg_value4
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY user_id
ORDER BY count DESC
LIMIT 10;

-- ========================================
-- 4. DETAILED GENERATION EVENTS RECORDS
-- ========================================

-- 4.1 All Generation Events with Parsed Context
SELECT 
  timestamp,
  user_id,
  checklist_id,
  algorithm,
  items_count,
  tasks_count,
  rules_activated,
  -- Parse context details for travel information
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.travel_type') as travel_type,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64) as duration_days,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.luggage_type') as luggage_type,
  JSON_EXTRACT(PARSE_JSON(context_details), '$.activities') as activities,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.accommodation') as accommodation,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.gender') as gender,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.age') AS INT64) as age,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.source') as source,
  context_details as full_context_json
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
ORDER BY PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) DESC
LIMIT 50;

-- ========================================
-- 5. TRAVEL PATTERNS ANALYSIS
-- ========================================

-- 5.1 Most Popular Destinations
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items_for_destination,
  AVG(tasks_count) as avg_tasks_for_destination
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') IS NOT NULL
GROUP BY destination
ORDER BY generation_count DESC
LIMIT 20;

-- 5.2 Travel Purpose Distribution
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items_for_purpose,
  AVG(tasks_count) as avg_tasks_for_purpose,
  AVG(rules_activated) as avg_rules_for_purpose
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') IS NOT NULL
GROUP BY purpose
ORDER BY generation_count DESC;

-- 5.3 Duration Analysis
SELECT 
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64) as duration_days,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items_for_duration,
  AVG(tasks_count) as avg_tasks_for_duration
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') IS NOT NULL
GROUP BY duration_days
ORDER BY duration_days;

-- ========================================
-- 6. ACTIVITIES AND SPECIAL NEEDS ANALYSIS
-- ========================================

-- 6.1 Most Common Activities
WITH activities_expanded AS (
  SELECT 
    JSON_EXTRACT_SCALAR(activity) as activity_name,
    items_count,
    tasks_count,
    rules_activated
  FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`,
  UNNEST(JSON_EXTRACT_ARRAY(PARSE_JSON(context_details), '$.activities')) as activity
  WHERE JSON_EXTRACT(PARSE_JSON(context_details), '$.activities') IS NOT NULL
)
SELECT 
  activity_name,
  COUNT(*) as activity_count,
  AVG(items_count) as avg_items_for_activity,
  AVG(tasks_count) as avg_tasks_for_activity,
  AVG(rules_activated) as avg_rules_for_activity
FROM activities_expanded
WHERE activity_name IS NOT NULL
GROUP BY activity_name
ORDER BY activity_count DESC;

-- 6.2 Special Needs Impact Analysis
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items_for_special_needs,
  AVG(tasks_count) as avg_tasks_for_special_needs,
  AVG(rules_activated) as avg_rules_for_special_needs
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') IS NOT NULL
  AND JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') != 'None'
GROUP BY special_needs
ORDER BY generation_count DESC;

-- ========================================
-- 7. USER BEHAVIOR AND ENGAGEMENT ANALYSIS
-- ========================================

-- 7.1 User Journey from Generation to Rating
SELECT 
  g.user_id,
  g.checklist_id,
  g.timestamp as generation_time,
  f.timestamp as rating_time,
  TIMESTAMP_DIFF(
    PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', f.timestamp),
    PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', g.timestamp),
    MINUTE
  ) as minutes_to_rating,
  g.items_count,
  f.overall_rating,
  f.items_added_count,
  f.items_removed_count,
  f.items_modified_count
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id
WHERE f.checklist_id IS NOT NULL
ORDER BY PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', g.timestamp) DESC;

-- 7.2 Conversion Rate (Generation to Rating)
SELECT 
  COUNT(DISTINCT g.checklist_id) as total_generations,
  COUNT(DISTINCT f.checklist_id) as rated_checklists,
  ROUND(COUNT(DISTINCT f.checklist_id) * 100.0 / COUNT(DISTINCT g.checklist_id), 2) as conversion_rate_percentage
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id;

-- ========================================
-- 8. TIME-BASED ANALYSIS
-- ========================================

-- 8.1 Usage Patterns by Day of Week
SELECT 
  EXTRACT(DAYOFWEEK FROM PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as day_of_week,
  CASE EXTRACT(DAYOFWEEK FROM PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp))
    WHEN 1 THEN 'Sunday'
    WHEN 2 THEN 'Monday'
    WHEN 3 THEN 'Tuesday'
    WHEN 4 THEN 'Wednesday'
    WHEN 5 THEN 'Thursday'
    WHEN 6 THEN 'Friday'
    WHEN 7 THEN 'Saturday'
  END as day_name,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY day_of_week, day_name
ORDER BY day_of_week;

-- 8.2 Usage Patterns by Hour of Day
SELECT 
  EXTRACT(HOUR FROM PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as hour_of_day,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- ========================================
-- 9. PERFORMANCE AND QUALITY METRICS
-- ========================================

-- 9.1 Rule Activation Efficiency
SELECT 
  rules_activated,
  COUNT(*) as frequency,
  AVG(items_count) as avg_items_generated,
  AVG(items_count) / rules_activated as items_per_rule_ratio
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE rules_activated > 0
GROUP BY rules_activated
ORDER BY rules_activated;

-- 9.2 Items Count Distribution
SELECT 
  CASE 
    WHEN items_count BETWEEN 0 AND 20 THEN '0-20 items'
    WHEN items_count BETWEEN 21 AND 40 THEN '21-40 items'
    WHEN items_count BETWEEN 41 AND 60 THEN '41-60 items'
    WHEN items_count BETWEEN 61 AND 80 THEN '61-80 items'
    WHEN items_count > 80 THEN '80+ items'
  END as items_range,
  COUNT(*) as frequency,
  AVG(rules_activated) as avg_rules_for_range
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY items_range
ORDER BY MIN(items_count);

-- ========================================
-- 10. ERROR DETECTION AND DATA QUALITY
-- ========================================

-- 10.1 Check for Missing or Invalid Data
SELECT 
  'DATA_QUALITY_CHECKS' as check_type,
  'Missing user_id' as issue_description,
  COUNT(*) as count
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE user_id IS NULL OR user_id = ''

UNION ALL

SELECT 
  'DATA_QUALITY_CHECKS',
  'Invalid items_count (negative or zero)',
  COUNT(*)
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE items_count <= 0

UNION ALL

SELECT 
  'DATA_QUALITY_CHECKS',
  'Invalid timestamp format',
  COUNT(*)
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE SAFE.PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) IS NULL

UNION ALL

SELECT 
  'DATA_QUALITY_CHECKS',
  'Missing context_details',
  COUNT(*)
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE context_details IS NULL OR context_details = '';

-- Note: Replace table names with staging versions for development environment:
-- packing_user_feedback_2025 -> packing_user_feedback_staging
-- packing_generation_events_2025 -> packing_generation_events_staging
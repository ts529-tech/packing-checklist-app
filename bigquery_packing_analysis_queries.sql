-- COMPREHENSIVE BIGQUERY QUERIES FOR PACKING LIST DATA ANALYSIS
-- Project: flyenjoy-1052d
-- Dataset: planning_data
-- Tables: packing_generation_events_2025, packing_user_feedback_2025

-- ========================================
-- 1. RECENT GENERATION EVENTS (Last 24 Hours)
-- ========================================

-- 1.1 All recent generation events with parsed context
SELECT 
  timestamp,
  user_id,
  checklist_id,
  algorithm,
  items_count,
  tasks_count,
  rules_activated,
  -- Parse JSON context to extract travel details
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.travel_type') as travel_type,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64) as duration_days,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.luggage_type') as luggage_type,
  JSON_EXTRACT(PARSE_JSON(context_details), '$.activities') as activities,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.accommodation') as accommodation,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.gender') as gender,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.age') AS INT64) as age
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
ORDER BY timestamp DESC
LIMIT 50;

-- ========================================
-- 2. SPECIAL NEEDS ANALYSIS
-- ========================================

-- 2.1 Special needs usage patterns
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items,
  AVG(tasks_count) as avg_tasks,
  AVG(rules_activated) as avg_rules,
  MIN(timestamp) as earliest,
  MAX(timestamp) as latest
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') IS NOT NULL
  AND JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') != 'None'
GROUP BY special_needs
ORDER BY generation_count DESC;

-- 2.2 Medical needs specific analysis
SELECT 
  timestamp,
  user_id,
  items_count,
  tasks_count,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64) as duration_days
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') = 'Medical Needs'
ORDER BY timestamp DESC
LIMIT 20;

-- ========================================
-- 3. POPULAR DESTINATIONS AND PATTERNS
-- ========================================

-- 3.1 Most popular destinations
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items_for_destination,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64)) as avg_duration,
  COUNT(DISTINCT user_id) as unique_users
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') IS NOT NULL
GROUP BY destination
HAVING generation_count >= 3  -- Only destinations with 3+ generations
ORDER BY generation_count DESC
LIMIT 20;

-- 3.2 Travel purpose analysis
SELECT 
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') as purpose,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items,
  AVG(tasks_count) as avg_tasks,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64)) as avg_duration
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.purpose') IS NOT NULL
GROUP BY purpose
ORDER BY generation_count DESC;

-- ========================================
-- 4. ACTIVITY ANALYSIS
-- ========================================

-- 4.1 Activity popularity and impact on packing
WITH activities_expanded AS (
  SELECT 
    JSON_EXTRACT_SCALAR(activity) as activity_name,
    items_count,
    tasks_count,
    rules_activated,
    timestamp
  FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`,
  UNNEST(JSON_EXTRACT_ARRAY(PARSE_JSON(context_details), '$.activities')) as activity
  WHERE JSON_EXTRACT(PARSE_JSON(context_details), '$.activities') IS NOT NULL
    AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAYS)
)
SELECT 
  activity_name,
  COUNT(*) as activity_count,
  AVG(items_count) as avg_items_for_activity,
  AVG(tasks_count) as avg_tasks_for_activity,
  AVG(rules_activated) as avg_rules_for_activity
FROM activities_expanded
WHERE activity_name IS NOT NULL AND activity_name != 'null'
GROUP BY activity_name
ORDER BY activity_count DESC;

-- ========================================
-- 5. USER BEHAVIOR ANALYSIS
-- ========================================

-- 5.1 Most active users
SELECT 
  user_id,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items,
  COUNT(DISTINCT JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination')) as destinations_visited,
  MIN(timestamp) as first_use,
  MAX(timestamp) as last_use
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE user_id NOT LIKE '%test%'  -- Exclude test users
GROUP BY user_id
HAVING generation_count >= 2
ORDER BY generation_count DESC
LIMIT 20;

-- 5.2 User journey analysis (generation to feedback)
SELECT 
  g.user_id,
  g.checklist_id,
  g.timestamp as generation_time,
  g.items_count,
  f.timestamp as feedback_time,
  f.overall_rating,
  f.completeness_rating,
  f.relevance_rating,
  f.practicality_rating,
  TIMESTAMP_DIFF(
    PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', f.timestamp),
    g.timestamp,
    MINUTE
  ) as minutes_to_feedback
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id
WHERE g.timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAYS)
  AND f.checklist_id IS NOT NULL
ORDER BY g.timestamp DESC;

-- ========================================
-- 6. SYSTEM PERFORMANCE METRICS
-- ========================================

-- 6.1 Items generation patterns
SELECT 
  CASE 
    WHEN items_count <= 50 THEN '≤50 items'
    WHEN items_count <= 70 THEN '51-70 items'
    WHEN items_count <= 90 THEN '71-90 items'
    WHEN items_count > 90 THEN '>90 items'
  END as items_range,
  COUNT(*) as frequency,
  AVG(tasks_count) as avg_tasks,
  AVG(rules_activated) as avg_rules,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.duration_days') AS INT64)) as avg_duration
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY items_range
ORDER BY MIN(items_count);

-- 6.2 Rules activation efficiency
SELECT 
  rules_activated,
  COUNT(*) as frequency,
  AVG(items_count) as avg_items_generated,
  AVG(items_count) / rules_activated as items_per_rule_ratio
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE rules_activated > 0
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAYS)
GROUP BY rules_activated
ORDER BY rules_activated DESC
LIMIT 20;

-- ========================================
-- 7. USER FEEDBACK ANALYSIS
-- ========================================

-- 7.1 Overall feedback summary
SELECT 
  COUNT(*) as total_feedback,
  COUNT(DISTINCT user_id) as unique_users_with_feedback,
  AVG(overall_rating) as avg_overall_rating,
  AVG(completeness_rating) as avg_completeness,
  AVG(relevance_rating) as avg_relevance,
  AVG(practicality_rating) as avg_practicality,
  MIN(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as earliest_feedback,
  MAX(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as latest_feedback
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`;

-- 7.2 Detailed recent feedback
SELECT 
  timestamp,
  user_id,
  checklist_id,
  overall_rating,
  completeness_rating,
  relevance_rating,
  practicality_rating,
  user_comments,
  items_added_count,
  items_removed_count,
  items_modified_count
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
ORDER BY PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) DESC;

-- ========================================
-- 8. RECENT TEST DATA VERIFICATION
-- ========================================

-- 8.1 Find our recent test records
SELECT 
  timestamp,
  user_id,
  checklist_id,
  items_count,
  tasks_count,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') as special_needs,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.destination') as destination
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE user_id LIKE '%bigquery_test%' OR user_id LIKE '%deployed_test%' OR user_id LIKE '%production_test%'
ORDER BY timestamp DESC
LIMIT 10;

-- ========================================
-- 9. TIME-BASED USAGE PATTERNS
-- ========================================

-- 9.1 Usage by hour of day
SELECT 
  EXTRACT(HOUR FROM timestamp) as hour_of_day,
  COUNT(*) as generation_count,
  AVG(items_count) as avg_items
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAYS)
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- 9.2 Usage by day of week
SELECT 
  EXTRACT(DAYOFWEEK FROM timestamp) as day_of_week,
  CASE EXTRACT(DAYOFWEEK FROM timestamp)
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
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 14 DAYS)
GROUP BY day_of_week, day_name
ORDER BY day_of_week;

-- ========================================
-- 10. QUICK SUMMARY QUERY (MOST USEFUL)
-- ========================================

-- 10.1 Comprehensive recent activity summary
SELECT 
  'SUMMARY' as metric_type,
  'Total Generations (24h)' as metric_name,
  CAST(COUNT(*) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'SUMMARY' as metric_type,
  'Unique Users (24h)' as metric_name,
  CAST(COUNT(DISTINCT user_id) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'SUMMARY' as metric_type,
  'Avg Items per Checklist (24h)' as metric_name,
  CAST(ROUND(AVG(items_count), 1) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'SUMMARY' as metric_type,
  'Medical Needs Generations (24h)' as metric_name,
  CAST(COUNT(*) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
  AND JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.special_needs') = 'Medical Needs'

UNION ALL

SELECT 
  'SUMMARY' as metric_type,
  'Total Feedback Submissions (24h)' as metric_name,
  CAST(COUNT(*) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

ORDER BY metric_name;
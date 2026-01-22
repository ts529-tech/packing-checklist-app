-- BigQuery Queries for Packing Checklist App Analytics
-- ====================================================
-- 
-- These queries allow you to examine all data logged from the deployed
-- App Engine application to BigQuery tables in the flyenjoy-1052d project.
--
-- Project: flyenjoy-1052d
-- Dataset: planning_data
-- Tables: packing_generation_events_2025, packing_user_feedback_2025
--

-- =============================================================================
-- 1. CHECKLIST GENERATION EVENTS
-- =============================================================================
-- This table logs every time a user generates a packing checklist

-- View all generation events (most recent first)
SELECT 
    event_id,
    username,
    timestamp,
    source,
    destination,
    travel_type,
    purpose,
    duration_days,
    total_items_generated,
    checklist_id,
    activities,
    luggage_types,
    gender,
    age,
    accommodation,
    stage_info
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
ORDER BY timestamp DESC;

-- Count total generation events
SELECT COUNT(*) as total_generations
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`;

-- View recent generation events (last 24 hours)
SELECT 
    event_id,
    username,
    timestamp,
    source,
    destination,
    total_items_generated,
    stage_info
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
ORDER BY timestamp DESC;

-- Generation events by destination
SELECT 
    destination,
    COUNT(*) as generation_count,
    AVG(total_items_generated) as avg_items_generated,
    ARRAY_AGG(DISTINCT purpose IGNORE NULLS) as purposes
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY destination
ORDER BY generation_count DESC;

-- Generation events by travel type
SELECT 
    travel_type,
    COUNT(*) as count,
    AVG(duration_days) as avg_duration,
    AVG(total_items_generated) as avg_items
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
GROUP BY travel_type
ORDER BY count DESC;

-- Generation events by user demographics
SELECT 
    gender,
    AVG(age) as avg_age,
    COUNT(*) as count,
    AVG(total_items_generated) as avg_items_generated
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE gender IS NOT NULL AND age IS NOT NULL
GROUP BY gender;

-- View specific generation event details
SELECT *
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE checklist_id = 'YOUR_CHECKLIST_ID_HERE';

-- =============================================================================
-- 2. USER FEEDBACK & SUBMISSIONS
-- =============================================================================
-- This table logs every user submission with ratings and item selections

-- View all user submissions (most recent first)
SELECT 
    submission_id,
    username,
    timestamp,
    checklist_id,
    submission_type,
    interface_type,
    total_selected_items,
    ratings,
    comments,
    selected_items
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
ORDER BY timestamp DESC;

-- Count total submissions
SELECT COUNT(*) as total_submissions
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`;

-- View recent submissions (last 24 hours)
SELECT 
    submission_id,
    username,
    timestamp,
    total_selected_items,
    JSON_EXTRACT_SCALAR(ratings, '$.helpfulness') as helpfulness_rating,
    JSON_EXTRACT_SCALAR(ratings, '$.accuracy') as accuracy_rating,
    JSON_EXTRACT_SCALAR(ratings, '$.completeness') as completeness_rating,
    JSON_EXTRACT_SCALAR(ratings, '$.usability') as usability_rating
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
ORDER BY timestamp DESC;

-- Average ratings analysis
SELECT 
    AVG(CAST(JSON_EXTRACT_SCALAR(ratings, '$.helpfulness') AS INT64)) as avg_helpfulness,
    AVG(CAST(JSON_EXTRACT_SCALAR(ratings, '$.accuracy') AS INT64)) as avg_accuracy,
    AVG(CAST(JSON_EXTRACT_SCALAR(ratings, '$.completeness') AS INT64)) as avg_completeness,
    AVG(CAST(JSON_EXTRACT_SCALAR(ratings, '$.usability') AS INT64)) as avg_usability,
    COUNT(*) as total_ratings
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE ratings IS NOT NULL;

-- Submissions by interface type
SELECT 
    interface_type,
    submission_type,
    COUNT(*) as count,
    AVG(total_selected_items) as avg_items_selected
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
GROUP BY interface_type, submission_type
ORDER BY count DESC;

-- View selected items details (extract from JSON)
SELECT 
    submission_id,
    username,
    timestamp,
    total_selected_items,
    selected_items
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
ORDER BY timestamp DESC
LIMIT 10;

-- Most frequently selected items
WITH item_selections AS (
  SELECT 
    JSON_EXTRACT_SCALAR(item, '$.item_id') as item_id,
    JSON_EXTRACT_SCALAR(item, '$.name') as item_name,
    CAST(JSON_EXTRACT_SCALAR(item, '$.priority') AS INT64) as priority,
    CAST(JSON_EXTRACT_SCALAR(item, '$.quantity') AS INT64) as quantity
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`,
  UNNEST(JSON_EXTRACT_ARRAY(selected_items)) as item
)
SELECT 
    item_id,
    item_name,
    COUNT(*) as selection_count,
    AVG(priority) as avg_priority,
    SUM(quantity) as total_quantity
FROM item_selections
GROUP BY item_id, item_name
ORDER BY selection_count DESC
LIMIT 20;

-- =============================================================================
-- 3. COMBINED ANALYTICS
-- =============================================================================
-- Join generation events with user feedback for comprehensive analysis

-- Complete user journey (generation → feedback)
SELECT 
    g.event_id,
    g.username,
    g.timestamp as generation_time,
    f.timestamp as feedback_time,
    TIMESTAMP_DIFF(f.timestamp, g.timestamp, MINUTE) as minutes_to_feedback,
    g.source,
    g.destination,
    g.total_items_generated,
    f.total_selected_items,
    ROUND(f.total_selected_items / g.total_items_generated * 100, 2) as selection_rate_percent,
    JSON_EXTRACT_SCALAR(f.ratings, '$.helpfulness') as helpfulness_rating,
    f.comments
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id
ORDER BY g.timestamp DESC;

-- User activity summary
SELECT 
    username,
    COUNT(DISTINCT g.checklist_id) as checklists_generated,
    COUNT(DISTINCT f.submission_id) as submissions_made,
    AVG(g.total_items_generated) as avg_items_generated,
    AVG(f.total_selected_items) as avg_items_selected,
    AVG(CAST(JSON_EXTRACT_SCALAR(f.ratings, '$.helpfulness') AS INT64)) as avg_helpfulness_rating
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id
GROUP BY username
ORDER BY checklists_generated DESC;

-- Daily usage statistics
SELECT 
    DATE(g.timestamp) as date,
    COUNT(DISTINCT g.event_id) as generations,
    COUNT(DISTINCT f.submission_id) as submissions,
    COUNT(DISTINCT g.username) as unique_users,
    AVG(g.total_items_generated) as avg_items_generated,
    AVG(f.total_selected_items) as avg_items_selected
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id AND DATE(g.timestamp) = DATE(f.timestamp)
GROUP BY DATE(g.timestamp)
ORDER BY date DESC;

-- =============================================================================
-- 4. SPECIFIC DATA EXPLORATION QUERIES
-- =============================================================================

-- Find all test data (usernames containing 'test')
SELECT 'generation_events' as table_name, COUNT(*) as test_records
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE LOWER(username) LIKE '%test%'
UNION ALL
SELECT 'user_feedback' as table_name, COUNT(*) as test_records
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE LOWER(username) LIKE '%test%';

-- Recent App Engine deployment test data
SELECT 
    'generation_events' as source,
    username,
    timestamp,
    source,
    destination,
    total_items_generated
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
WHERE username LIKE '%appengine%' OR username LIKE '%browser%' OR username LIKE '%bq_test%'
UNION ALL
SELECT 
    'user_feedback' as source,
    username,
    timestamp,
    NULL as source,
    NULL as destination,
    total_selected_items as total_items_generated
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE username LIKE '%appengine%' OR username LIKE '%browser%' OR username LIKE '%bq_test%'
ORDER BY timestamp DESC;

-- Validation: Check data quality
SELECT 
    'Generation Events' as table_name,
    COUNT(*) as total_records,
    COUNT(DISTINCT username) as unique_users,
    COUNT(DISTINCT checklist_id) as unique_checklists,
    MIN(timestamp) as earliest_record,
    MAX(timestamp) as latest_record
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
UNION ALL
SELECT 
    'User Feedback' as table_name,
    COUNT(*) as total_records,
    COUNT(DISTINCT username) as unique_users,
    COUNT(DISTINCT checklist_id) as unique_checklists,
    MIN(timestamp) as earliest_record,
    MAX(timestamp) as latest_record
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`;

-- =============================================================================
-- 5. PERFORMANCE & MONITORING QUERIES
-- =============================================================================

-- Check for any missing data or orphaned records
SELECT 
    'Generations without feedback' as issue_type,
    COUNT(*) as count
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
LEFT JOIN `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
  ON g.checklist_id = f.checklist_id
WHERE f.checklist_id IS NULL
UNION ALL
SELECT 
    'Feedback without generation' as issue_type,
    COUNT(*) as count
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025` f
LEFT JOIN `flyenjoy-1052d.planning_data.packing_generation_events_2025` g
  ON f.checklist_id = g.checklist_id
WHERE g.checklist_id IS NULL;

-- Latest activity check
SELECT 
    'Latest Generation' as activity_type,
    MAX(timestamp) as latest_timestamp,
    COUNT(*) as total_records
FROM `flyenjoy-1052d.planning_data.packing_generation_events_2025`
UNION ALL
SELECT 
    'Latest Feedback' as activity_type,
    MAX(timestamp) as latest_timestamp,
    COUNT(*) as total_records
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`;

-- =============================================================================
-- USAGE INSTRUCTIONS:
-- =============================================================================
-- 
-- 1. Copy any query above and run it in the BigQuery console
-- 2. Access BigQuery at: https://console.cloud.google.com/bigquery
-- 3. Make sure you're in the flyenjoy-1052d project
-- 4. Navigate to planning_data dataset
-- 5. You can modify the queries to filter by specific dates, users, or criteria
--
-- Example filters to add to any query:
-- WHERE timestamp >= '2026-01-16'  -- Records after specific date
-- WHERE username = 'specific_user'  -- Specific user data
-- WHERE destination = 'Paris'       -- Specific destination
-- WHERE LOWER(username) NOT LIKE '%test%'  -- Exclude test data
--
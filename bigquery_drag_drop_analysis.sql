-- BIGQUERY QUERIES TO ANALYZE DRAG & DROP PACKING LIST DATA
-- Project: flyenjoy-1052d
-- Dataset: planning_data
-- Table: packing_user_feedback_2025 (contains drag & drop selections)

-- ========================================
-- 1. DRAG & DROP SUBMISSIONS OVERVIEW
-- ========================================

-- 1.1 All drag & drop submissions with selection details
SELECT 
  PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) as submission_time,
  user_id,
  checklist_id,
  user_comments,
  items_added_count,
  items_removed_count,  -- Items NOT selected by user
  items_modified_count, -- Items selected by user
  -- Parse context details to get selection statistics
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_generated_items') as total_generated_items,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') as total_selected_items,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') as selection_rate_percent,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.items_packed') as items_packed,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.packed_rate_percent') as packed_rate_percent,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') as interface_type
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE user_comments LIKE '%Drag-and-drop%' 
   OR JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
ORDER BY PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) DESC
LIMIT 50;

-- ========================================
-- 2. DETAILED SELECTED ITEMS ANALYSIS
-- ========================================

-- 2.1 What specific items users selected via drag & drop
SELECT 
  PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) as submission_time,
  checklist_id,
  user_id,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') as total_selected,
  -- Extract the selected items details array
  JSON_EXTRACT(PARSE_JSON(context_details), '$.selected_items_details') as selected_items_json
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
ORDER BY submission_time DESC;

-- 2.2 Most frequently selected items (flattened from JSON arrays)
WITH selected_items_flat AS (
  SELECT 
    checklist_id,
    JSON_EXTRACT_SCALAR(item, '$.item_id') as item_id,
    JSON_EXTRACT_SCALAR(item, '$.name') as item_name,
    JSON_EXTRACT_SCALAR(item, '$.category') as category,
    JSON_EXTRACT_SCALAR(item, '$.criticality') as criticality,
    CAST(JSON_EXTRACT_SCALAR(item, '$.packed') AS BOOL) as is_packed,
    CAST(JSON_EXTRACT_SCALAR(item, '$.quantity') AS INT64) as quantity
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`,
  UNNEST(JSON_EXTRACT_ARRAY(PARSE_JSON(context_details), '$.selected_items_details')) as item
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
    AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAYS)
)
SELECT 
  item_id,
  item_name,
  category,
  criticality,
  COUNT(*) as times_selected,
  SUM(CAST(is_packed AS INT64)) as times_packed,
  AVG(quantity) as avg_quantity,
  ROUND(COUNT(*) * 100.0 / (SELECT COUNT(DISTINCT checklist_id) FROM selected_items_flat), 2) as selection_percentage
FROM selected_items_flat
WHERE item_id IS NOT NULL
GROUP BY item_id, item_name, category, criticality
HAVING times_selected >= 2  -- Only items selected by multiple users
ORDER BY times_selected DESC, times_packed DESC
LIMIT 50;

-- ========================================
-- 3. USER BEHAVIOR PATTERNS
-- ========================================

-- 3.1 User selection behavior summary
SELECT 
  user_id,
  COUNT(*) as submission_count,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') AS INT64)) as avg_items_selected,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64)) as avg_selection_rate,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.items_packed') AS INT64)) as avg_items_packed,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.packed_rate_percent') AS FLOAT64)) as avg_packed_rate,
  MIN(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as first_submission,
  MAX(PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp)) as last_submission
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND user_id NOT LIKE '%test%'  -- Exclude test users
GROUP BY user_id
HAVING submission_count >= 1
ORDER BY submission_count DESC, avg_selection_rate DESC
LIMIT 20;

-- ========================================
-- 4. CRITICALITY ANALYSIS
-- ========================================

-- 4.1 How users select items by criticality level
SELECT 
  criticality_level,
  SUM(count) as total_selected,
  AVG(count) as avg_per_submission,
  COUNT(*) as submissions_with_this_criticality
FROM (
  SELECT 
    checklist_id,
    'mandatory' as criticality_level,
    CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.criticality_selection.mandatory') AS INT64) as count
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  
  UNION ALL
  
  SELECT 
    checklist_id,
    'important' as criticality_level,
    CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.criticality_selection.important') AS INT64) as count
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  
  UNION ALL
  
  SELECT 
    checklist_id,
    'recommended' as criticality_level,
    CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.criticality_selection.recommended') AS INT64) as count
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  
  UNION ALL
  
  SELECT 
    checklist_id,
    'optional' as criticality_level,
    CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.criticality_selection.optional') AS INT64) as count
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
)
WHERE count IS NOT NULL AND count > 0
GROUP BY criticality_level
ORDER BY total_selected DESC;

-- ========================================
-- 5. SELECTION RATE ANALYSIS
-- ========================================

-- 5.1 Distribution of how much users select from generated lists
SELECT 
  CASE 
    WHEN CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64) <= 25 THEN '≤25% (Selective)'
    WHEN CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64) <= 50 THEN '26-50% (Moderate)'
    WHEN CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64) <= 75 THEN '51-75% (Most items)'
    WHEN CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64) > 75 THEN '>75% (Nearly all)'
  END as selection_category,
  COUNT(*) as submission_count,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') AS INT64)) as avg_items_selected,
  AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.items_packed') AS INT64)) as avg_items_packed
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') IS NOT NULL
GROUP BY selection_category
ORDER BY AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64));

-- ========================================
-- 6. SPECIAL NEEDS ITEMS SELECTION
-- ========================================

-- 6.1 How well special needs items are selected via drag & drop
WITH special_needs_items AS (
  SELECT 
    checklist_id,
    JSON_EXTRACT_SCALAR(item, '$.item_id') as item_id,
    JSON_EXTRACT_SCALAR(item, '$.name') as item_name,
    CAST(JSON_EXTRACT_SCALAR(item, '$.packed') AS BOOL) as is_packed
  FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`,
  UNNEST(JSON_EXTRACT_ARRAY(PARSE_JSON(context_details), '$.selected_items_details')) as item
  WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
)
SELECT 
  CASE 
    WHEN item_id LIKE 'MED-EPIPEN%' OR item_id LIKE 'ELE-CPAP%' OR item_id LIKE 'ELE-OXYGEN%' OR item_id LIKE 'ELE-NEBULIZER%' THEN 'Medical Equipment'
    WHEN item_id LIKE 'MED-BABY%' OR item_id LIKE 'TRV-DIAPER%' OR item_id LIKE 'ELE-BABY%' OR item_id LIKE 'TRV-BABY%' THEN 'Infant Care'
    WHEN item_id LIKE 'PER-READING-GLASSES%' OR item_id LIKE 'ELE-LARGE-BUTTON%' OR item_id LIKE 'MED-WHEELCHAIR%' THEN 'Accessibility'
    ELSE 'Regular Items'
  END as item_type,
  COUNT(*) as times_selected,
  SUM(CAST(is_packed AS INT64)) as times_packed,
  ROUND(SUM(CAST(is_packed AS INT64)) * 100.0 / COUNT(*), 1) as packed_percentage
FROM special_needs_items
WHERE item_id IS NOT NULL
GROUP BY item_type
ORDER BY times_selected DESC;

-- ========================================
-- 7. RECENT ACTIVITY SUMMARY
-- ========================================

-- 7.1 Quick summary of recent drag & drop activity
SELECT 
  'DRAG_DROP_SUMMARY' as metric_type,
  'Total Submissions (24h)' as metric_name,
  CAST(COUNT(*) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'DRAG_DROP_SUMMARY' as metric_type,
  'Avg Items Selected (24h)' as metric_name,
  CAST(ROUND(AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') AS INT64)), 1) AS STRING) as value
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'DRAG_DROP_SUMMARY' as metric_type,
  'Avg Selection Rate (24h)' as metric_name,
  CAST(ROUND(AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') AS FLOAT64)), 1) AS STRING) || '%' as value
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

UNION ALL

SELECT 
  'DRAG_DROP_SUMMARY' as metric_type,
  'Avg Packed Rate (24h)' as metric_name,
  CAST(ROUND(AVG(CAST(JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.packed_rate_percent') AS FLOAT64)), 1) AS STRING) || '%' as value
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
  AND PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)

ORDER BY metric_name;

-- ========================================
-- 8. FIND YOUR TEST SUBMISSIONS
-- ========================================

-- 8.1 Your recent test drag & drop submissions
SELECT 
  PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%S.%fZ', timestamp) as submission_time,
  user_id,
  checklist_id,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.total_selected_items') as selected_items,
  JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.selection_rate_percent') || '%' as selection_rate,
  user_comments,
  -- Show some selected items
  JSON_EXTRACT(PARSE_JSON(context_details), '$.selected_items_details[0].name') as first_selected_item,
  JSON_EXTRACT(PARSE_JSON(context_details), '$.selected_items_details[1].name') as second_selected_item,
  JSON_EXTRACT(PARSE_JSON(context_details), '$.selected_items_details[2].name') as third_selected_item
FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`
WHERE (user_id LIKE '%test%' OR user_id = 'web_user')
  AND JSON_EXTRACT_SCALAR(PARSE_JSON(context_details), '$.interface_type') = 'drag_and_drop_v2'
ORDER BY submission_time DESC
LIMIT 10;
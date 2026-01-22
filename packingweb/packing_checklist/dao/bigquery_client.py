from datetime import datetime, timezone
from packingweb.settings import is_production

# Use same GCP project as itinerary tool but isolated tables for packing data
GCP_PROJECT_ID = "flyenjoy-1052d"  # Same project as itinerary tool
BQ_DATASET_ID = "planning_data"    # Same dataset as itinerary tool
BQ_TABLE_USER_FEEDBACK_PROD = "packing_user_feedback_2025"      # Isolated packing tables
BQ_TABLE_USER_FEEDBACK_STAGING = "packing_user_feedback_staging"
BQ_TABLE_GENERATION_EVENTS_PROD = "packing_generation_events_2025"
BQ_TABLE_GENERATION_EVENTS_STAGING = "packing_generation_events_staging"

BQ_TABLE_USER_FEEDBACK = (
    BQ_TABLE_USER_FEEDBACK_PROD if is_production() else BQ_TABLE_USER_FEEDBACK_STAGING
)

BQ_TABLE_GENERATION_EVENTS = (
    BQ_TABLE_GENERATION_EVENTS_PROD if is_production() else BQ_TABLE_GENERATION_EVENTS_STAGING
)

def _get_bq_client():
    """Get BigQuery client - only in production"""
    if is_production():
        from google.cloud import bigquery
        return bigquery.Client(project=GCP_PROJECT_ID)
    return None

BQ_QUERY_TEMPLATE_COUNT_USER_PACKING_RATING = """
SELECT
  COUNT(*) num_of_ratings
FROM
  `{project_id}.{dataset_id}.{table_name}`
WHERE
  user_id='{user_id}'
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
"""


def insert_packing_checklist_rating(
    user_id: str,
    checklist_id: str,
    algorithm: str,
    checklist_json: str,
    overall_rating: int,
    completeness_rating: int,
    relevance_rating: int,
    practicality_rating: int,
    user_comments: str,
    items_added_count: int,
    items_removed_count: int,
    items_modified_count: int,
    context_json: str,
):
    """Insert packing checklist rating into BigQuery following itinerary pattern"""
    bq_client = _get_bq_client()
    if not bq_client:
        print("Development mode: BigQuery packing rating insertion skipped")
        print(f"Rating data: user={user_id}, checklist={checklist_id}, overall={overall_rating}")
        return
        
    table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK}"
    rows_to_insert = [
        {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "user_id": user_id,
            "checklist_id": checklist_id,
            "algorithm": algorithm,
            "checklist_details": checklist_json,
            "overall_rating": overall_rating,
            "completeness_rating": completeness_rating,
            "relevance_rating": relevance_rating,
            "practicality_rating": practicality_rating,
            "user_comments": user_comments,
            "items_added_count": items_added_count,
            "items_removed_count": items_removed_count,
            "items_modified_count": items_modified_count,
            "context_details": context_json,
        }
    ]
    try:
        errors = bq_client.insert_rows_json(table_id, rows_to_insert)
        if errors:
            print(f"Error inserting packing rating: {errors} \n {rows_to_insert}")
    except Exception as e:
        print(f"Exception inserting packing rating: {e} \n {rows_to_insert}")


def get_num_of_packing_ratings(user_id: str) -> int:
    """Get number of recent packing ratings by user"""
    bq_client = _get_bq_client()
    if not bq_client:
        print("Development mode: BigQuery rating count returns 0")
        return 0
        
    query = BQ_QUERY_TEMPLATE_COUNT_USER_PACKING_RATING.format(
        project_id=GCP_PROJECT_ID,
        dataset_id=BQ_DATASET_ID,
        table_name=BQ_TABLE_USER_FEEDBACK, 
        user_id=user_id
    )
    rows = bq_client.query_and_wait(query)
    for row in rows:
        return row["num_of_ratings"]
    return 0


def insert_checklist_generation_event(
    user_id: str,
    checklist_id: str,
    algorithm: str,
    context_json: str,
    items_count: int,
    tasks_count: int,
    rules_activated: int,
):
    """Insert checklist generation event for analytics"""
    bq_client = _get_bq_client()
    if not bq_client:
        print("Development mode: BigQuery generation event insertion skipped")
        return
        
    table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}"
    rows_to_insert = [
        {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "user_id": user_id,
            "checklist_id": checklist_id,
            "algorithm": algorithm,
            "context_details": context_json,
            "items_count": items_count,
            "tasks_count": tasks_count,
            "rules_activated": rules_activated,
        }
    ]
    try:
        errors = bq_client.insert_rows_json(table_id, rows_to_insert)
        if errors:
            print(f"Error inserting generation event: {errors} \n {rows_to_insert}")
    except Exception as e:
        print(f"Exception inserting generation event: {e} \n {rows_to_insert}")
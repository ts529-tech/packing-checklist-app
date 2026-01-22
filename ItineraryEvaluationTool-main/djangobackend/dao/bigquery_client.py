from djangobackend.settings import is_production
from datetime import datetime, timezone

GCP_PROJECT_ID = "flyenjoy-1052d"
BQ_DATASET_ID = "planning_data"
BQ_TABLE_USER_FEEDBACK_PROD = "prolific_user_feedback_2025_08"
BQ_TABLE_USER_FEEDBACK_STAGING = "prolific_user_feedback_staging"
BQ_TABLE_USER_FEEDBACK = (
    BQ_TABLE_USER_FEEDBACK_PROD if is_production() else BQ_TABLE_USER_FEEDBACK_STAGING
)

def _get_bq_client():
    if is_production():
        from google.cloud import bigquery
        return bigquery.Client(project=GCP_PROJECT_ID)
    return None

BQ_QUERY_TEMPLATE_COUNT_USER_INTINERARY_RATING = """
SELECT
  COUNT(*) num_of_ratings
FROM
  `flyenjoy-1052d.planning_data.{table_name}`
WHERE
  user_prolific_id='{user_prolific_id}'
  AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
"""


def insert_itinerary_rating(
    user_prolific_id: str,
    algo_name: str,
    itinerary_json: str,
    user_rating: float,
    user_choice_json: str,
):
    bq_client = _get_bq_client()
    if not bq_client:
        print("Development mode: BigQuery rating insertion skipped")
        return
        
    table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK}"
    rows_to_insert = [
        {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "user_prolific_id": user_prolific_id,
            "algo_name": algo_name,
            "itinerary_details": itinerary_json,
            "user_rating": user_rating,
            "user_choice_details": user_choice_json,
        }
    ]
    try:
        errors = bq_client.insert_rows_json(table_id, rows_to_insert)
        if errors:
            print(f"Error inserting itinerary rating: {errors} \n {rows_to_insert}")
    except Exception as e:
        print(f"Exception inserting itinerary rating: {e} \n {rows_to_insert}")


def get_num_of_itinerary_rating(user_prolific_id: str) -> int:
    bq_client = _get_bq_client()
    if not bq_client:
        print("Development mode: BigQuery rating count returns 0")
        return 0
        
    query = BQ_QUERY_TEMPLATE_COUNT_USER_INTINERARY_RATING.format(
        table_name=BQ_TABLE_USER_FEEDBACK, user_prolific_id=user_prolific_id
    )
    rows = bq_client.query_and_wait(query)
    for row in rows:
        return row["num_of_ratings"]
    return 0

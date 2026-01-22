#!/usr/bin/env python3
"""
Setup BigQuery tables required for the packing checklist application
"""

from google.cloud import bigquery

# Configuration from bigquery_client.py
GCP_PROJECT_ID = "flyenjoy-1052d"
BQ_DATASET_ID = "planning_data"
BQ_TABLE_USER_FEEDBACK_PROD = "packing_user_feedback_2025"
BQ_TABLE_GENERATION_EVENTS_PROD = "packing_generation_events_2025"

def create_bigquery_tables():
    """Create the required BigQuery tables for packing application"""
    print("🔧 Setting up BigQuery tables for packing checklist application")
    print("=" * 70)
    
    client = bigquery.Client(project=GCP_PROJECT_ID)
    
    # Table 1: User Feedback Table
    print(f"\n1️⃣ Creating user feedback table: {BQ_TABLE_USER_FEEDBACK_PROD}")
    
    feedback_table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK_PROD}"
    
    feedback_schema = [
        bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("checklist_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("algorithm", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("checklist_details", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("overall_rating", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("completeness_rating", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("relevance_rating", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("practicality_rating", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("user_comments", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("items_added_count", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("items_removed_count", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("items_modified_count", "INTEGER", mode="NULLABLE"),
        bigquery.SchemaField("context_details", "STRING", mode="NULLABLE"),
    ]
    
    feedback_table = bigquery.Table(feedback_table_id, schema=feedback_schema)
    feedback_table.description = "User feedback and ratings for packing checklists"
    
    try:
        feedback_table = client.create_table(feedback_table)
        print(f"✅ Created table: {feedback_table.table_id}")
    except Exception as e:
        if "already exists" in str(e).lower():
            print(f"✅ Table already exists: {BQ_TABLE_USER_FEEDBACK_PROD}")
        else:
            print(f"❌ Error creating feedback table: {e}")
            return False
    
    # Table 2: Generation Events Table
    print(f"\n2️⃣ Creating generation events table: {BQ_TABLE_GENERATION_EVENTS_PROD}")
    
    events_table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS_PROD}"
    
    events_schema = [
        bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("checklist_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("algorithm", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("context_details", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("items_count", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("tasks_count", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("rules_activated", "INTEGER", mode="REQUIRED"),
    ]
    
    events_table = bigquery.Table(events_table_id, schema=events_schema)
    events_table.description = "Analytics data for packing checklist generation events"
    
    try:
        events_table = client.create_table(events_table)
        print(f"✅ Created table: {events_table.table_id}")
    except Exception as e:
        if "already exists" in str(e).lower():
            print(f"✅ Table already exists: {BQ_TABLE_GENERATION_EVENTS_PROD}")
        else:
            print(f"❌ Error creating events table: {e}")
            return False
    
    # Verify tables
    print(f"\n3️⃣ Verifying table creation...")
    
    try:
        # Check feedback table
        feedback_table = client.get_table(feedback_table_id)
        print(f"✅ Verified feedback table: {feedback_table.num_rows} rows, {len(feedback_table.schema)} columns")
        
        # Check events table  
        events_table = client.get_table(events_table_id)
        print(f"✅ Verified events table: {events_table.num_rows} rows, {len(events_table.schema)} columns")
        
    except Exception as e:
        print(f"❌ Error verifying tables: {e}")
        return False
    
    print(f"\n🎉 BigQuery setup complete!")
    print(f"Dataset: {GCP_PROJECT_ID}.{BQ_DATASET_ID}")
    print(f"Tables:")
    print(f"  • {BQ_TABLE_USER_FEEDBACK_PROD} (user feedback)")
    print(f"  • {BQ_TABLE_GENERATION_EVENTS_PROD} (generation analytics)")
    print("=" * 70)
    
    return True

if __name__ == "__main__":
    success = create_bigquery_tables()
    if not success:
        print("❌ BigQuery setup failed")
        exit(1)
    else:
        print("✅ BigQuery setup successful")
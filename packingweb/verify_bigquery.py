#!/usr/bin/env python3
"""
Verify BigQuery insertions are actually working by checking the data
"""
import os
import sys
from google.cloud import bigquery
from datetime import datetime, timedelta

# Set environment to production to enable BigQuery
os.environ['ENV'] = 'production'

# Add the Django project to Python path
sys.path.append('/Users/tanmoysen/Downloads/Packing Checklist App/packingweb')

# Configure Django
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings')
django.setup()

# Now import Django modules
from packing_checklist.dao.bigquery_client import GCP_PROJECT_ID, BQ_DATASET_ID, BQ_TABLE_USER_FEEDBACK, BQ_TABLE_GENERATION_EVENTS

def verify_bigquery_insertions():
    """Verify that our test data was actually inserted into BigQuery"""
    print("🔍 Verifying BigQuery Insertions")
    print("=" * 50)
    
    try:
        # Initialize BigQuery client
        client = bigquery.Client(project=GCP_PROJECT_ID)
        
        # Check recent submissions (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        # Query 1: Check generation events
        print(f"\n📊 Checking generation events in last hour...")
        generation_query = f"""
        SELECT 
            checklist_id,
            user_id,
            algorithm,
            items_count,
            tasks_count,
            timestamp
        FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}`
        WHERE timestamp >= '{one_hour_ago.isoformat()}'
        ORDER BY timestamp DESC
        LIMIT 10
        """
        
        generation_results = client.query(generation_query).result()
        generation_count = 0
        
        print("Recent checklist generations:")
        for row in generation_results:
            generation_count += 1
            print(f"  • {row.checklist_id[:8]}... | User: {row.user_id} | Items: {row.items_count} | Tasks: {row.tasks_count} | Time: {row.timestamp}")
        
        if generation_count == 0:
            print("  ❌ No generation events found in last hour")
        else:
            print(f"  ✅ Found {generation_count} generation events")
        
        # Query 2: Check submission/rating events  
        print(f"\n📤 Checking submission events in last hour...")
        submission_query = f"""
        SELECT 
            checklist_id,
            user_id,
            items_added_count,
            items_removed_count,
            items_modified_count,
            user_comments,
            timestamp
        FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK}`
        WHERE timestamp >= '{one_hour_ago.isoformat()}'
        ORDER BY timestamp DESC
        LIMIT 10
        """
        
        submission_results = client.query(submission_query).result()
        submission_count = 0
        
        print("Recent checklist submissions:")
        for row in submission_results:
            submission_count += 1
            comments = row.user_comments[:50] + "..." if len(row.user_comments) > 50 else row.user_comments
            print(f"  • {row.checklist_id[:8]}... | User: {row.user_id} | Added: {row.items_added_count} | Removed: {row.items_removed_count} | Modified: {row.items_modified_count}")
            print(f"    Comments: {comments}")
        
        if submission_count == 0:
            print("  ❌ No submission events found in last hour")
        else:
            print(f"  ✅ Found {submission_count} submission events")
        
        # Query 3: Check for our specific test data
        print(f"\n🧪 Looking for our test data...")
        test_data_query = f"""
        SELECT 
            checklist_id,
            user_id,
            items_added_count,
            user_comments,
            timestamp
        FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK}`
        WHERE user_id IN ('test_user_production', 'test_form_user', 'multi_item_test_user')
           OR user_comments LIKE '%Testing%'
           OR user_comments LIKE '%production mode%'
        ORDER BY timestamp DESC
        LIMIT 5
        """
        
        test_results = client.query(test_data_query).result()
        test_count = 0
        
        print("Our test submissions:")
        for row in test_results:
            test_count += 1
            print(f"  • {row.checklist_id[:8]}... | User: {row.user_id} | Added: {row.items_added_count} | Time: {row.timestamp}")
            print(f"    Comments: {row.user_comments}")
        
        if test_count == 0:
            print("  ⚠️  No test data found - this could mean data is being inserted but with different identifiers")
        else:
            print(f"  ✅ Found {test_count} test submissions")
        
        # Summary
        print(f"\n" + "=" * 50)
        print("📈 BigQuery Verification Summary:")
        print(f"  • Generation events: {generation_count}")
        print(f"  • Submission events: {submission_count}")  
        print(f"  • Test data found: {test_count}")
        
        if generation_count > 0 or submission_count > 0:
            print("✅ BigQuery integration is working correctly!")
            return True
        else:
            print("❌ No data found - BigQuery integration may have issues")
            return False
            
    except Exception as e:
        print(f"💥 Error verifying BigQuery: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    verify_bigquery_insertions()
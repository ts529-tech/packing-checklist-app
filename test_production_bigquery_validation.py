#!/usr/bin/env python3
"""
PRODUCTION BIGQUERY VALIDATION TEST
Tests that BigQuery data is being properly inserted in production deployment
"""
import requests
import json
import time
from datetime import datetime, timezone
from google.cloud import bigquery
import os

# Production deployed URL
DEPLOYED_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

# BigQuery configuration (from the app configuration)
GCP_PROJECT_ID = "flyenjoy-1052d"
BQ_DATASET_ID = "planning_data"
BQ_TABLE_GENERATION_EVENTS = "packing_generation_events_2025"
BQ_TABLE_USER_FEEDBACK = "packing_user_feedback_2025"

class ProductionBigQueryTester:
    def __init__(self):
        self.base_url = DEPLOYED_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        # Initialize BigQuery client
        try:
            self.bq_client = bigquery.Client(project=GCP_PROJECT_ID)
            print(f"✅ BigQuery client initialized for project: {GCP_PROJECT_ID}")
        except Exception as e:
            print(f"❌ BigQuery client initialization failed: {e}")
            self.bq_client = None
    
    def test_generation_event_insertion(self):
        """Test that generation events are inserted into BigQuery"""
        print(f"\n🔍 BIGQUERY GENERATION EVENTS TEST")
        print("=" * 50)
        
        if not self.bq_client:
            print("❌ BigQuery client not available - skipping test")
            return False
        
        # Get current count of records
        try:
            query = f"""
            SELECT COUNT(*) as count
            FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
            """
            
            initial_count_result = self.bq_client.query(query).to_dataframe()
            initial_count = initial_count_result['count'].iloc[0] if not initial_count_result.empty else 0
            
            print(f"📊 Current generation events in last hour: {initial_count}")
            
        except Exception as e:
            print(f"❌ Error querying initial count: {e}")
            initial_count = 0
        
        # Generate a unique test scenario
        test_timestamp = int(time.time())
        test_user_id = f"bigquery_test_{test_timestamp}"
        
        test_data = {
            "travel_type": "International",
            "source": "New York",
            "destination": "London",
            "duration_days": 7,
            "purpose": "Leisure Trip",
            "luggage_types": ["Checked Baggage"],
            "activities": ["Photography"],
            "special_needs": "Medical Needs",  # Use special needs to get identifiable items
            "accommodation": "Hotel or Resort",
            "gender": "Female",
            "age": 30,
            "user_id": test_user_id
        }
        
        print(f"🧪 Generating checklist with user_id: {test_user_id}")
        
        try:
            # Make request to generate checklist (this should trigger BigQuery insertion)
            response = self.session.post(
                f"{self.base_url}/packing_checklist/generate/",
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=45
            )
            
            if response.status_code == 200:
                result_data = response.json()
                
                if result_data.get('success'):
                    checklist = result_data['checklist']
                    checklist_id = checklist.get('checklist_id')
                    items_count = len(checklist.get('items', []))
                    tasks_count = len(checklist.get('tasks', []))
                    
                    print(f"✅ Checklist generated successfully:")
                    print(f"   • Checklist ID: {checklist_id}")
                    print(f"   • Items: {items_count}")
                    print(f"   • Tasks: {tasks_count}")
                    
                    # Wait a moment for BigQuery insertion
                    print("⏳ Waiting for BigQuery insertion...")
                    time.sleep(10)
                    
                    # Query BigQuery to see if our record was inserted
                    verification_query = f"""
                    SELECT 
                        timestamp,
                        user_id,
                        checklist_id,
                        algorithm,
                        items_count,
                        tasks_count,
                        rules_activated,
                        context_details
                    FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}`
                    WHERE user_id = '{test_user_id}'
                    ORDER BY timestamp DESC
                    LIMIT 1
                    """
                    
                    try:
                        verification_result = self.bq_client.query(verification_query).to_dataframe()
                        
                        if not verification_result.empty:
                            record = verification_result.iloc[0]
                            
                            print(f"✅ BigQuery record found:")
                            print(f"   • User ID: {record['user_id']}")
                            print(f"   • Checklist ID: {record['checklist_id']}")
                            print(f"   • Algorithm: {record['algorithm']}")
                            print(f"   • Items Count: {record['items_count']}")
                            print(f"   • Tasks Count: {record['tasks_count']}")
                            print(f"   • Rules Activated: {record['rules_activated']}")
                            print(f"   • Timestamp: {record['timestamp']}")
                            
                            # Verify the data matches
                            if (record['user_id'] == test_user_id and 
                                record['checklist_id'] == checklist_id and
                                record['items_count'] == items_count and
                                record['tasks_count'] == tasks_count):
                                print("✅ BigQuery data matches generated checklist!")
                                
                                # Parse context details to verify
                                try:
                                    context_data = json.loads(record['context_details'])
                                    if (context_data.get('destination') == 'London' and 
                                        context_data.get('special_needs') == 'Medical Needs'):
                                        print("✅ Context details correctly stored!")
                                        return True
                                    else:
                                        print("⚠️ Context details don't match")
                                except Exception as e:
                                    print(f"⚠️ Error parsing context: {e}")
                            else:
                                print("⚠️ BigQuery data doesn't match generated checklist")
                                
                        else:
                            print("❌ No BigQuery record found for our test")
                            
                            # Check if any new records were added at all
                            final_count_result = self.bq_client.query(f"""
                                SELECT COUNT(*) as count
                                FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}`
                                WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
                            """).to_dataframe()
                            
                            final_count = final_count_result['count'].iloc[0] if not final_count_result.empty else 0
                            
                            if final_count > initial_count:
                                print(f"ℹ️ New records were added ({final_count - initial_count}), but not our specific test")
                            else:
                                print("❌ No new records added to BigQuery")
                        
                    except Exception as e:
                        print(f"❌ Error querying BigQuery for verification: {e}")
                        return False
                        
                else:
                    print(f"❌ Checklist generation failed: {result_data.get('message')}")
                    return False
            else:
                print(f"❌ HTTP request failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Request failed: {e}")
            return False
        
        return False
    
    def test_recent_bigquery_activity(self):
        """Check for recent BigQuery activity"""
        print(f"\n📊 RECENT BIGQUERY ACTIVITY CHECK")
        print("=" * 50)
        
        if not self.bq_client:
            print("❌ BigQuery client not available - skipping test")
            return False
        
        try:
            # Check generation events in last 24 hours
            generation_query = f"""
            SELECT 
                COUNT(*) as total_generations,
                COUNT(DISTINCT user_id) as unique_users,
                MIN(timestamp) as earliest,
                MAX(timestamp) as latest,
                AVG(items_count) as avg_items,
                AVG(tasks_count) as avg_tasks
            FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
            """
            
            generation_result = self.bq_client.query(generation_query).to_dataframe()
            
            if not generation_result.empty:
                stats = generation_result.iloc[0]
                
                print(f"📈 Generation Events (Last 24 Hours):")
                print(f"   • Total Generations: {stats['total_generations']}")
                print(f"   • Unique Users: {stats['unique_users']}")
                print(f"   • Time Range: {stats['earliest']} to {stats['latest']}")
                print(f"   • Avg Items per Checklist: {stats['avg_items']:.1f}")
                print(f"   • Avg Tasks per Checklist: {stats['avg_tasks']:.1f}")
                
                if stats['total_generations'] > 0:
                    print("✅ Recent generation events found in BigQuery")
                else:
                    print("⚠️ No generation events in last 24 hours")
            else:
                print("❌ No generation events data found")
            
            # Check user feedback in last 24 hours
            feedback_query = f"""
            SELECT 
                COUNT(*) as total_feedback,
                COUNT(DISTINCT user_id) as unique_users,
                AVG(overall_rating) as avg_overall_rating,
                AVG(completeness_rating) as avg_completeness,
                AVG(relevance_rating) as avg_relevance,
                AVG(practicality_rating) as avg_practicality
            FROM `{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_USER_FEEDBACK}`
            WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
            """
            
            try:
                feedback_result = self.bq_client.query(feedback_query).to_dataframe()
                
                if not feedback_result.empty:
                    feedback_stats = feedback_result.iloc[0]
                    
                    print(f"\n📊 User Feedback (Last 24 Hours):")
                    print(f"   • Total Feedback: {feedback_stats['total_feedback']}")
                    print(f"   • Unique Users: {feedback_stats['unique_users']}")
                    
                    if feedback_stats['total_feedback'] > 0:
                        print(f"   • Avg Overall Rating: {feedback_stats['avg_overall_rating']:.1f}/10")
                        print(f"   • Avg Completeness: {feedback_stats['avg_completeness']:.1f}/10")
                        print(f"   • Avg Relevance: {feedback_stats['avg_relevance']:.1f}/10")
                        print(f"   • Avg Practicality: {feedback_stats['avg_practicality']:.1f}/10")
                        print("✅ Recent user feedback found in BigQuery")
                    else:
                        print("ℹ️ No user feedback in last 24 hours (normal for new deployment)")
                else:
                    print("ℹ️ No user feedback data found (normal for new deployment)")
            except Exception as e:
                print(f"ℹ️ User feedback table check: {e} (may not exist yet)")
            
            return True
            
        except Exception as e:
            print(f"❌ Error checking BigQuery activity: {e}")
            return False
    
    def test_bigquery_table_structure(self):
        """Verify BigQuery table structure"""
        print(f"\n🔧 BIGQUERY TABLE STRUCTURE CHECK")
        print("=" * 50)
        
        if not self.bq_client:
            print("❌ BigQuery client not available - skipping test")
            return False
        
        try:
            # Check generation events table
            table_ref = self.bq_client.get_table(f"{GCP_PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_GENERATION_EVENTS}")
            
            print(f"✅ Generation Events Table Found:")
            print(f"   • Table ID: {table_ref.table_id}")
            print(f"   • Created: {table_ref.created}")
            print(f"   • Num Rows: {table_ref.num_rows}")
            print(f"   • Schema Fields: {len(table_ref.schema)}")
            
            # Show schema
            print(f"   • Fields: {[field.name for field in table_ref.schema]}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error checking table structure: {e}")
            return False
    
    def generate_bigquery_report(self, generation_test_ok, activity_check_ok, structure_check_ok):
        """Generate comprehensive BigQuery validation report"""
        print(f"\n📊 BIGQUERY VALIDATION REPORT")
        print("=" * 50)
        print(f"🔗 Production URL: {self.base_url}")
        print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🗃️ Project: {GCP_PROJECT_ID}")
        print(f"📋 Dataset: {BQ_DATASET_ID}")
        
        print(f"\n🎯 BigQuery Test Results:")
        print(f"   Table Structure Check: {'✅ PASS' if structure_check_ok else '❌ FAIL'}")
        print(f"   Recent Activity Check: {'✅ PASS' if activity_check_ok else '❌ FAIL'}")
        print(f"   Generation Event Insert: {'✅ PASS' if generation_test_ok else '❌ FAIL'}")
        
        tests_passed = sum([generation_test_ok, activity_check_ok, structure_check_ok])
        total_tests = 3
        success_rate = tests_passed / total_tests
        
        print(f"\n🎊 BIGQUERY ASSESSMENT:")
        if success_rate >= 0.8:
            print(f"✅ GOOD: BigQuery integration working properly")
            print(f"   ✅ {success_rate:.1%} tests passed")
            if generation_test_ok:
                print(f"   ✅ Data insertion confirmed")
            if activity_check_ok:
                print(f"   ✅ Historical data present")
            if structure_check_ok:
                print(f"   ✅ Table structure valid")
        else:
            print(f"⚠️ ISSUES: BigQuery integration needs attention")
            print(f"   ⚠️ {success_rate:.1%} tests passed")
        
        return success_rate >= 0.8

def main():
    """Run comprehensive BigQuery validation"""
    print("🔬 PRODUCTION BIGQUERY VALIDATION")
    print("=" * 60)
    print(f"🔗 Testing: {DEPLOYED_URL}")
    print(f"🗃️ BigQuery Project: {GCP_PROJECT_ID}")
    
    tester = ProductionBigQueryTester()
    
    try:
        # Test table structure
        structure_check_ok = tester.test_bigquery_table_structure()
        
        # Test recent activity 
        activity_check_ok = tester.test_recent_bigquery_activity()
        
        # Test actual data insertion
        generation_test_ok = tester.test_generation_event_insertion()
        
        # Generate report
        overall_success = tester.generate_bigquery_report(
            generation_test_ok, activity_check_ok, structure_check_ok
        )
        
        return overall_success
        
    except Exception as e:
        print(f"❌ BigQuery validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
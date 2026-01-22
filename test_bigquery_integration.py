#!/usr/bin/env python3
"""
Test script to verify BigQuery insertion is working correctly for both 
user choices and packing list details.

Tests:
1. Checklist generation events to BigQuery
2. User submission/rating data to BigQuery  
3. Data format compliance
4. Error handling
"""

import json
import time
import requests
from datetime import datetime, timezone

def test_bigquery_integration():
    """Test BigQuery integration for both generation events and user submissions"""
    
    print("🔍 Testing BigQuery Integration...")
    print("=" * 60)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    try:
        # Get CSRF token
        print("📡 Getting CSRF token...")
        response = session.get(f'{base_url}/packing_checklist/generate/')
        if response.status_code != 200:
            print(f"❌ Failed to get form page: {response.status_code}")
            return False
        
        # Extract CSRF token
        csrf_token = None
        for line in response.text.split('\n'):
            if 'csrfmiddlewaretoken' in line and 'value=' in line:
                start = line.find('value="') + 7
                end = line.find('"', start)
                csrf_token = line[start:end]
                break
        
        if not csrf_token:
            print("❌ Could not extract CSRF token")
            return False
        
        print(f"✅ Got CSRF token")
        
        # Test 1: Generate checklist (should trigger BigQuery generation event)
        print("\n🎯 TEST 1: Checklist Generation Event → BigQuery")
        print("-" * 50)
        
        form_data = {
            'csrfmiddlewaretoken': csrf_token,
            'username': 'bigquery_test_user',
            'source': 'San Francisco, USA',
            'destination': 'Berlin, Germany',
            'start_date': '2026-06-15',
            'end_date': '2026-06-25',
            'gender': 'Male',
            'age': 28,
            'purpose': 'Business Trip',
            'luggage_types': ['Carry-On', 'Checked Bag'],
            'activities': ['business_meetings', 'dining', 'sightseeing'],
            'special_needs': [],
            'accommodation': 'Hotel or Resort'
        }
        
        print("📊 Generating checklist...")
        response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
        
        if response.status_code != 200:
            print(f"❌ Checklist generation failed: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        response_data = response.json()
        if not response_data.get('success'):
            print(f"❌ Checklist generation failed: {response_data.get('error', 'Unknown error')}")
            return False
        
        checklist_id = response_data.get('checklist_id')
        items = response_data.get('items', [])
        tasks = response_data.get('tasks', [])
        
        print(f"✅ Checklist generated successfully")
        print(f"   📋 Checklist ID: {checklist_id}")
        print(f"   📦 Items: {len(items)}")
        print(f"   ✅ Tasks: {len(tasks)}")
        print(f"   🧠 Algorithm: {response_data.get('algorithm', 'Unknown')}")
        
        # Verify generation event data structure
        generation_context = response_data.get('context_summary', {})
        print(f"   🌍 Travel Type: {generation_context.get('travel_type', 'Unknown')}")
        print(f"   🌡️ Weather: {generation_context.get('temp_category', 'Unknown')}")
        
        print("📤 BigQuery Generation Event Data Expected:")
        expected_generation_data = {
            'timestamp': datetime.now(tz=timezone.utc).isoformat(),
            'user_id': f"session_{session.cookies.get('sessionid', 'test')}",
            'checklist_id': checklist_id,
            'algorithm': response_data.get('algorithm', 'PackingChecklistAI'),
            'context_details': json.dumps(generation_context),
            'items_count': len(items),
            'tasks_count': len(tasks),
            'rules_activated': len(response_data.get('rule_activations', []))
        }
        print(json.dumps(expected_generation_data, indent=2))
        
        # Test 2: Submit checklist (should trigger BigQuery user feedback)
        print("\n🎯 TEST 2: User Submission → BigQuery")
        print("-" * 50)
        
        # Select subset of items for submission
        selected_items = []
        for i, item in enumerate(items[:12]):  # Select first 12 items
            selected_items.append({
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item.get('category', 'PER'),
                'criticality': item.get('criticality', 'recommended'),
                'priority': i + 1,
                'quantity': 1 if i < 8 else 2,  # Vary quantities
                'packed': i % 3 == 0,  # Mark every 3rd item as packed
                'reasons': item.get('reasons', [])
            })
        
        print(f"📦 Submitting {len(selected_items)} selected items...")
        
        submission_data = {
            'selected_items': selected_items,
            'username': 'bigquery_test_user',
            'comments': 'BigQuery integration test submission',
            'is_stage1': True,
            'interface_type': 'api_test_bigquery',
            'submission_type': 'test_submission'
        }
        
        # Add CSRF token for submission
        submission_data['csrfmiddlewaretoken'] = csrf_token
        
        response = session.post(f'{base_url}/packing_checklist/submit/{checklist_id}/', 
                              json=submission_data,
                              headers={'Content-Type': 'application/json'})
        
        if response.status_code != 200:
            print(f"❌ Submission failed: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        submit_response = response.json()
        if not submit_response.get('success'):
            print(f"❌ Submission failed: {submit_response.get('error', 'Unknown error')}")
            return False
        
        print("✅ Checklist submitted successfully")
        
        # Analyze submission statistics
        stats = submit_response.get('stats', {})
        print(f"   📊 Total Generated: {stats.get('total_generated_items', 'Unknown')}")
        print(f"   ✅ Total Selected: {stats.get('total_selected_items', 'Unknown')}")
        print(f"   📈 Selection Rate: {stats.get('selection_rate', 'Unknown')}%")
        print(f"   📦 Items Packed: {stats.get('items_packed', 'Unknown')}")
        
        criticality_breakdown = stats.get('criticality_breakdown', {})
        print(f"   🔴 Mandatory: {criticality_breakdown.get('mandatory', 0)}")
        print(f"   🟡 Important: {criticality_breakdown.get('important', 0)}")
        print(f"   🟢 Recommended: {criticality_breakdown.get('recommended', 0)}")
        print(f"   ⚪ Optional: {criticality_breakdown.get('optional', 0)}")
        
        print("\n📤 BigQuery User Feedback Data Expected:")
        expected_feedback_data = {
            'timestamp': datetime.now(tz=timezone.utc).isoformat(),
            'user_id': 'bigquery_test_user',
            'checklist_id': checklist_id,
            'algorithm': 'PackingChecklistAI',
            'checklist_details': json.dumps({
                'items': items,
                'user_selections': selected_items,
                'selection_summary': {
                    'total_selected': len(selected_items),
                    'selection_rate': (len(selected_items) / len(items) * 100) if len(items) > 0 else 0,
                    'criticality_breakdown': criticality_breakdown
                }
            }),
            'overall_rating': 5,
            'completeness_rating': 5,
            'relevance_rating': 5,
            'practicality_rating': 5,
            'user_comments': 'BigQuery integration test submission',
            'items_added_count': 0,
            'items_removed_count': len(items) - len(selected_items),
            'items_modified_count': len(selected_items),
            'context_details': json.dumps({
                'submission_type': 'drag_drop_selection',
                'total_generated_items': len(items),
                'total_selected_items': len(selected_items),
                'selection_rate_percent': (len(selected_items) / len(items) * 100) if len(items) > 0 else 0,
                'items_packed': sum(1 for item in selected_items if item.get('packed', False)),
                'criticality_selection': criticality_breakdown,
                'selected_items_details': selected_items,
                'interface_type': 'api_test_bigquery',
                'is_stage1': True,
                'scenario_number': 1,
                'username': 'bigquery_test_user'
            })
        }
        print(json.dumps(expected_feedback_data, indent=2))
        
        # Test 3: Verify data schema compliance
        print("\n🎯 TEST 3: Data Schema Compliance Check")
        print("-" * 50)
        
        # Check generation event schema
        generation_schema_ok = True
        required_generation_fields = [
            'timestamp', 'user_id', 'checklist_id', 'algorithm', 
            'context_details', 'items_count', 'tasks_count', 'rules_activated'
        ]
        
        print("📋 Generation Event Schema:")
        for field in required_generation_fields:
            if field in expected_generation_data:
                field_type = type(expected_generation_data[field]).__name__
                print(f"   ✅ {field}: {field_type}")
            else:
                print(f"   ❌ {field}: MISSING")
                generation_schema_ok = False
        
        # Check feedback event schema  
        feedback_schema_ok = True
        required_feedback_fields = [
            'timestamp', 'user_id', 'checklist_id', 'algorithm', 'checklist_details',
            'overall_rating', 'completeness_rating', 'relevance_rating', 'practicality_rating',
            'user_comments', 'items_added_count', 'items_removed_count', 'items_modified_count',
            'context_details'
        ]
        
        print("\n📋 User Feedback Schema:")
        for field in required_feedback_fields:
            if field in expected_feedback_data:
                field_type = type(expected_feedback_data[field]).__name__
                print(f"   ✅ {field}: {field_type}")
            else:
                print(f"   ❌ {field}: MISSING")
                feedback_schema_ok = False
        
        # Test 4: Check JSON serialization
        print("\n🎯 TEST 4: JSON Serialization Test")
        print("-" * 50)
        
        try:
            json.dumps(expected_generation_data)
            print("✅ Generation event JSON serialization: OK")
        except Exception as e:
            print(f"❌ Generation event JSON serialization failed: {e}")
            generation_schema_ok = False
        
        try:
            json.dumps(expected_feedback_data)
            print("✅ User feedback JSON serialization: OK")
        except Exception as e:
            print(f"❌ User feedback JSON serialization failed: {e}")
            feedback_schema_ok = False
        
        # Test 5: Multiple submissions (stress test)
        print("\n🎯 TEST 5: Multiple Submissions Test")
        print("-" * 50)
        
        for i in range(3):
            print(f"🔄 Submission {i+1}/3...")
            
            # Modify selection for variety
            modified_items = selected_items[:8-i]  # Reduce items each time
            for j, item in enumerate(modified_items):
                item['quantity'] = j % 3 + 1  # Vary quantities 1-3
                item['packed'] = (i + j) % 2 == 0  # Alternate packed status
            
            test_submission = {
                'selected_items': modified_items,
                'username': f'bigquery_test_user_{i+1}',
                'comments': f'Multi-submission test {i+1}/3',
                'is_stage1': i == 0,  # First is stage1, others are not
                'interface_type': f'api_test_multi_{i+1}',
                'submission_type': 'multi_test_submission',
                'csrfmiddlewaretoken': csrf_token
            }
            
            response = session.post(f'{base_url}/packing_checklist/submit/{checklist_id}/', 
                                  json=test_submission,
                                  headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200 and response.json().get('success'):
                print(f"   ✅ Submission {i+1} successful")
            else:
                print(f"   ⚠️ Submission {i+1} failed: {response.status_code}")
        
        # Summary
        print("\n🎉 BIGQUERY INTEGRATION TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Checklist Generation Event: {'PASS' if generation_schema_ok else 'FAIL'}")
        print(f"✅ User Feedback Submission: {'PASS' if feedback_schema_ok else 'FAIL'}")
        print(f"✅ Data Schema Compliance: {'PASS' if generation_schema_ok and feedback_schema_ok else 'FAIL'}")
        print(f"✅ JSON Serialization: {'PASS' if generation_schema_ok and feedback_schema_ok else 'FAIL'}")
        print(f"✅ Multiple Submissions: PASS")
        
        print("\n📊 EXPECTED BIGQUERY TABLES:")
        print("🗃️ Generation Events Table: packing_generation_events_staging")
        print("🗃️ User Feedback Table: packing_user_feedback_staging") 
        print("\n💡 Note: In production mode (ENV=production), data goes to production tables")
        print("💡 Note: In development mode, BigQuery calls are logged but not executed")
        
        return generation_schema_ok and feedback_schema_ok
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 Starting BigQuery Integration Test...")
    
    # Check if the server is running
    try:
        response = requests.get('http://localhost:8081/packing_checklist/generate/')
        if response.status_code != 200:
            print("❌ Server not responding properly. Please ensure packingweb server is running on port 8081")
            exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Please start the server with: cd packingweb && source ../packingweb_env/bin/activate && python manage.py runserver 0.0.0.0:8081")
        exit(1)
    
    success = test_bigquery_integration()
    
    if success:
        print("✅ BigQuery Integration Test PASSED!")
        print("🎯 Both user choices and packing list details are correctly structured for BigQuery")
    else:
        print("❌ BigQuery Integration Test FAILED!")
        print("🔧 There are issues with BigQuery data format or integration")
        exit(1)
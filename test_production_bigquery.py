#!/usr/bin/env python3
"""
Test script to generate real BigQuery data in production mode.
This will create actual records in flyenjoy-1052d.planning_data.packing_generation_events_2025
"""

import json
import time
import requests
from datetime import datetime

def test_production_bigquery():
    """Test BigQuery integration in production mode with real data"""
    
    print("🚀 Testing Production BigQuery Integration")
    print("=" * 60)
    print("⚠️  This will create REAL data in BigQuery!")
    print("📊 Target table: flyenjoy-1052d.planning_data.packing_generation_events_2025")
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
        
        # Test multiple scenarios to generate rich BigQuery data
        test_scenarios = [
            {
                'name': 'Business Trip to Tokyo',
                'data': {
                    'username': 'bigquery_test_user_1',
                    'source': 'San Francisco, USA',
                    'destination': 'Tokyo, Japan',
                    'start_date': '2026-07-15',
                    'end_date': '2026-07-20',
                    'gender': 'Male',
                    'age': 35,
                    'purpose': 'Business Trip',
                    'luggage_types': ['Carry-On'],
                    'activities': ['Business Events'],
                    'special_needs': [],
                    'accommodation': 'Hotel or Resort'
                }
            },
            {
                'name': 'Family Vacation to Paris',
                'data': {
                    'username': 'family_vacation_user',
                    'source': 'New York, USA',
                    'destination': 'Paris, France',
                    'start_date': '2026-08-10',
                    'end_date': '2026-08-20',
                    'gender': 'Female',
                    'age': 28,
                    'purpose': 'Leisure Trip',
                    'luggage_types': ['Checked Baggage'],
                    'activities': ['Photography', 'Weddings or Ceremonies'],
                    'special_needs': ['With Child'],
                    'accommodation': 'Short-Term Rental'
                }
            },
            {
                'name': 'Adventure Trip to Nepal',
                'data': {
                    'username': 'adventure_seeker_2026',
                    'source': 'London, UK', 
                    'destination': 'Kathmandu, Nepal',
                    'start_date': '2026-09-01',
                    'end_date': '2026-09-15',
                    'gender': 'Male',
                    'age': 32,
                    'purpose': 'Adventure Trip',
                    'luggage_types': ['Checked Baggage'],
                    'activities': ['Hiking', 'Photography', 'Wildlife & Nature'],
                    'special_needs': ['Athlete Equipment'],
                    'accommodation': 'Short-Term Rental'
                }
            }
        ]
        
        generated_checklists = []
        
        for i, scenario in enumerate(test_scenarios):
            print(f"\n🎯 TEST {i+1}: {scenario['name']}")
            print("-" * 50)
            
            # Add CSRF token to form data
            form_data = {**scenario['data'], 'csrfmiddlewaretoken': csrf_token}
            
            print(f"👤 Username: {form_data['username']}")
            print(f"✈️  Route: {form_data['source']} → {form_data['destination']}")
            print(f"📅 Dates: {form_data['start_date']} to {form_data['end_date']}")
            print(f"🎯 Purpose: {form_data['purpose']}")
            print(f"🎨 Activities: {', '.join(form_data['activities'])}")
            
            # Generate checklist (this will trigger BigQuery insertion!)
            print("📊 Generating checklist...")
            response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
            
            if response.status_code != 200:
                print(f"❌ Generation failed: {response.status_code}")
                print(f"Response: {response.text[:500]}")
                continue
            
            response_data = response.json()
            if not response_data.get('success'):
                print(f"❌ Generation failed: {response_data.get('error', 'Unknown error')}")
                continue
            
            checklist_id = response_data.get('checklist_id')
            items = response_data.get('items', [])
            tasks = response_data.get('tasks', [])
            context = response_data.get('context_summary', {})
            
            print(f"✅ Checklist generated successfully!")
            print(f"   📋 ID: {checklist_id}")
            print(f"   📦 Items: {len(items)}")
            print(f"   ✅ Tasks: {len(tasks)}")
            print(f"   🌡️  Weather: {context.get('temp_category', 'Unknown')}")
            print(f"   🌍 Travel Type: {context.get('travel_type', 'Unknown')}")
            
            # Track for submission testing
            generated_checklists.append({
                'checklist_id': checklist_id,
                'username': form_data['username'],
                'items': items[:10],  # Take first 10 items for submission
                'scenario_name': scenario['name']
            })
            
            # Small delay between requests
            time.sleep(1)
        
        # Now test submissions (will also go to BigQuery)
        print(f"\n🎯 TESTING SUBMISSIONS (BigQuery User Feedback)")
        print("=" * 60)
        
        for i, checklist in enumerate(generated_checklists):
            print(f"\n📤 Submitting {checklist['scenario_name']}...")
            
            # Create selected items for submission
            selected_items = []
            for j, item in enumerate(checklist['items']):
                selected_items.append({
                    'item_id': item['item_id'],
                    'name': item['name'],
                    'category': item.get('category', 'PER'),
                    'criticality': item.get('criticality', 'recommended'),
                    'priority': j + 1,
                    'quantity': 1 if j < 5 else 2,  # Vary quantities
                    'packed': j % 3 == 0,  # Mark every 3rd item as packed
                    'reasons': item.get('reasons', [])
                })
            
            submission_data = {
                'selected_items': selected_items,
                'username': checklist['username'],
                'comments': f'Production BigQuery test submission for {checklist["scenario_name"]}',
                'is_stage1': i == 0,  # First is stage1
                'interface_type': 'production_test_api',
                'submission_type': 'production_bigquery_test',
                'csrfmiddlewaretoken': csrf_token
            }
            
            response = session.post(f'{base_url}/packing_checklist/submit/{checklist["checklist_id"]}/', 
                                  json=submission_data,
                                  headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200 and response.json().get('success'):
                stats = response.json().get('stats', {})
                print(f"   ✅ Submitted: {stats.get('total_selected_items', 0)} items")
                print(f"   📈 Selection Rate: {stats.get('selection_rate', 0)}%")
            else:
                print(f"   ❌ Submission failed: {response.status_code}")
            
            time.sleep(0.5)
        
        print(f"\n🎉 PRODUCTION BIGQUERY TEST COMPLETE!")
        print("=" * 60)
        print(f"✅ Generated {len(generated_checklists)} checklists")
        print(f"✅ Submitted {len(generated_checklists)} user selections")
        print(f"📊 Data should now appear in BigQuery tables:")
        print(f"   🗃️ packing_generation_events_2025 (Generation events)")
        print(f"   🗃️ packing_user_feedback_2025 (User submissions)")
        print(f"\n🔍 Check BigQuery for data with usernames:")
        for checklist in generated_checklists:
            print(f"   👤 {checklist['username']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Starting Production BigQuery Test...")
    
    # Verify we're hitting the right server
    try:
        response = requests.get('http://localhost:8081/packing_checklist/generate/')
        if response.status_code != 200:
            print("❌ Server not responding. Please ensure production server is running.")
            print("Start with: ENV=production python manage.py runserver 0.0.0.0:8081")
            exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        exit(1)
    
    # Final confirmation 
    print("⚠️  WARNING: This will create real data in BigQuery!")
    print("📊 Target: flyenjoy-1052d.planning_data.packing_generation_events_2025")
    print("📊 Target: flyenjoy-1052d.planning_data.packing_user_feedback_2025")
    
    success = test_production_bigquery()
    
    if success:
        print("✅ Production BigQuery test completed!")
        print("🔍 Check BigQuery console to verify data insertion")
    else:
        print("❌ Production BigQuery test failed!")
        exit(1)
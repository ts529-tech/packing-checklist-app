#!/usr/bin/env python3
"""
Fixed production test to generate real BigQuery data correctly.
"""

import json
import time
import requests
from datetime import datetime, timedelta

def test_production_fixed():
    """Generate production BigQuery data with correct parsing"""
    
    print("🚀 Fixed Production BigQuery Test")
    print("=" * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    try:
        # Get CSRF token
        print("📡 Getting CSRF token...")
        response = session.get(f'{base_url}/packing_checklist/generate/')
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
        
        # Test with correct field format
        start_date = datetime.now() + timedelta(days=30)
        end_date = start_date + timedelta(days=7)
        duration_days = (end_date - start_date).days
        
        form_data = {
            'csrfmiddlewaretoken': csrf_token,
            'username': 'production_test_user_v2',
            'source': 'Boston, USA',
            'destination': 'Rome, Italy', 
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'travel_type': 'International',
            'duration_days': duration_days,
            'gender': 'Female',
            'age': 28,
            'purpose': 'Leisure Trip',
            'luggage_types': ['Checked Baggage'],
            'activities': ['Photography', 'Wildlife & Nature'],
            'special_needs': [],
            'accommodation': 'Hotel or Resort'
        }
        
        print(f"👤 Username: {form_data['username']}")
        print(f"✈️  Route: {form_data['source']} → {form_data['destination']}")
        print(f"📅 Duration: {duration_days} days")
        print(f"🎨 Activities: {', '.join(form_data['activities'])}")
        
        # Generate checklist
        print("📊 Generating checklist...")
        response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
        
        print(f"📊 Response status: {response.status_code}")
        print(f"📊 Response size: {len(response.content)} bytes")
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code}")
            print(f"Response: {response.text[:1000]}")
            return False
        
        try:
            response_data = response.json()
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON response: {e}")
            print(f"Response text: {response.text[:1000]}")
            return False
        
        if not response_data.get('success'):
            print(f"❌ Generation failed: {response_data.get('error')}")
            return False
        
        # Extract data properly
        checklist = response_data.get('checklist', {})
        checklist_id = checklist.get('checklist_id')
        items = checklist.get('items', [])
        tasks = checklist.get('tasks', [])
        context_summary = checklist.get('context_summary', {})
        
        print(f"✅ Checklist generated successfully!")
        print(f"   📋 ID: {checklist_id}")
        print(f"   📦 Items: {len(items)}")
        print(f"   ✅ Tasks: {len(tasks)}")
        print(f"   🌡️  Weather: {context_summary.get('temp_category', 'Unknown')}")
        print(f"   🌍 Travel Type: {context_summary.get('travel_type', 'Unknown')}")
        
        if not checklist_id:
            print("❌ No checklist ID received")
            return False
        
        if len(items) == 0:
            print("❌ No items generated")
            return False
        
        # Submit checklist with real items
        print("📤 Submitting checklist...")
        
        selected_items = []
        for i, item in enumerate(items[:10]):  # Select first 10 items
            selected_items.append({
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item.get('category', 'PER'),
                'criticality': item.get('criticality', 'recommended'),
                'priority': i + 1,
                'quantity': 1 if i < 5 else 2,
                'packed': i % 3 == 0,
                'reasons': item.get('reasons', [])
            })
        
        submission_data = {
            'selected_items': selected_items,
            'username': 'production_test_user_v2',
            'comments': 'Fixed production test - real BigQuery data with proper username',
            'is_stage1': True,
            'interface_type': 'production_test_fixed',
            'submission_type': 'real_bigquery_test_v2'
        }
        
        print(f"📤 Submitting {len(selected_items)} items...")
        
        response = session.post(f'{base_url}/packing_checklist/submit/{checklist_id}/', 
                              json=submission_data,
                              headers={'Content-Type': 'application/json'})
        
        print(f"📤 Submission response: {response.status_code}")
        
        if response.status_code == 200:
            try:
                submit_response = response.json()
                if submit_response.get('success'):
                    stats = submit_response.get('stats', {})
                    print(f"✅ Submitted successfully!")
                    print(f"   📊 Items selected: {stats.get('total_selected_items', len(selected_items))}")
                    print(f"   📈 Selection rate: {stats.get('selection_rate', 'Unknown')}%")
                    print(f"   📦 Items packed: {stats.get('items_packed', 'Unknown')}")
                    
                    print(f"\n🎯 BigQuery Data Summary:")
                    print(f"   👤 Username: production_test_user_v2")
                    print(f"   📋 Checklist ID: {checklist_id}")
                    print(f"   📊 Generation event sent to: packing_generation_events_2025")
                    print(f"   📊 User feedback sent to: packing_user_feedback_2025")
                    print(f"   📦 Total items generated: {len(items)}")
                    print(f"   ✅ Items selected: {len(selected_items)}")
                    
                    return True
                else:
                    print(f"❌ Submission failed: {submit_response.get('error', 'Unknown')}")
                    return False
            except json.JSONDecodeError:
                print(f"❌ Invalid submission response JSON")
                return False
        else:
            print(f"❌ Submission failed with status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_production_fixed()
    if success:
        print("\n🎉 Production BigQuery test SUCCESSFUL!")
        print("🔍 Check BigQuery for username: production_test_user_v2")
        print("📊 Tables: packing_generation_events_2025 & packing_user_feedback_2025")
    else:
        print("\n❌ Production BigQuery test FAILED!")
        exit(1)
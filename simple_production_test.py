#!/usr/bin/env python3
"""
Simple production test to generate real BigQuery data via form submission.
"""

import json
import time
import requests
from datetime import datetime, timedelta

def test_production_simple():
    """Generate production BigQuery data with correct field format"""
    
    print("🚀 Simple Production BigQuery Test")
    print("=" * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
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
    
    # Test with minimal required fields
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=7)
    duration_days = (end_date - start_date).days
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': 'production_test_user',
        'source': 'New York, USA',
        'destination': 'Paris, France',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',  # Required field
        'duration_days': duration_days,   # Required field
        'gender': 'Male',
        'age': 30,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    print(f"👤 Username: {form_data['username']}")
    print(f"✈️  Route: {form_data['source']} → {form_data['destination']}")
    print(f"📅 Duration: {duration_days} days")
    print(f"🌍 Travel Type: {form_data['travel_type']}")
    
    # Generate checklist
    print("📊 Generating checklist...")
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code != 200:
        print(f"❌ Generation failed: {response.status_code}")
        print(f"Response: {response.text[:500]}")
        return False
    
    response_data = response.json()
    if not response_data.get('success'):
        print(f"❌ Generation failed: {response_data.get('error')}")
        return False
    
    checklist_id = response_data.get('checklist_id')
    items = response_data.get('items', [])
    context = response_data.get('context_summary', {})
    
    print(f"✅ Checklist generated successfully!")
    print(f"   📋 ID: {checklist_id}")
    print(f"   📦 Items: {len(items)}")
    print(f"   🌡️  Weather: {context.get('temp_category', 'Unknown')}")
    
    # Submit checklist
    print("📤 Submitting checklist...")
    
    selected_items = []
    for i, item in enumerate(items[:8]):  # Select first 8 items
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item.get('category', 'PER'),
            'criticality': item.get('criticality', 'recommended'),
            'priority': i + 1,
            'quantity': 1,
            'packed': i % 2 == 0,
            'reasons': item.get('reasons', [])
        })
    
    submission_data = {
        'selected_items': selected_items,
        'username': 'production_test_user',
        'comments': 'Production BigQuery test - real data insertion',
        'is_stage1': True,
        'interface_type': 'production_test',
        'submission_type': 'real_bigquery_test',
        'csrfmiddlewaretoken': csrf_token
    }
    
    response = session.post(f'{base_url}/packing_checklist/submit/{checklist_id}/', 
                          json=submission_data,
                          headers={'Content-Type': 'application/json'})
    
    if response.status_code == 200 and response.json().get('success'):
        print(f"✅ Submitted {len(selected_items)} items successfully")
        print(f"📊 Data sent to BigQuery tables:")
        print(f"   🗃️ packing_generation_events_2025")
        print(f"   🗃️ packing_user_feedback_2025")
        print(f"👤 Username in BigQuery: production_test_user")
        return True
    else:
        print(f"❌ Submission failed: {response.status_code}")
        return False

if __name__ == "__main__":
    success = test_production_simple()
    if success:
        print("\n🎉 Production BigQuery test SUCCESSFUL!")
        print("🔍 Check BigQuery console for username: production_test_user")
    else:
        print("\n❌ Production BigQuery test FAILED!")
        exit(1)
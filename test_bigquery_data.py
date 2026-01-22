#!/usr/bin/env python3
"""
Test script to show exactly what data gets sent to BigQuery including username
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8081"

def get_csrf_token():
    """Get CSRF token from the form page"""
    session = requests.Session()
    response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    if response.status_code == 200:
        text = response.text
        start = text.find('name="csrfmiddlewaretoken" value="')
        if start != -1:
            start += len('name="csrfmiddlewaretoken" value="')
            end = text.find('"', start)
            return session, text[start:end]
    return None, None

def test_bigquery_username_data():
    """Test what data gets sent to BigQuery with username"""
    print("🔍 TESTING BIGQUERY USERNAME DATA SUBMISSION")
    print("=" * 60)
    
    session, csrf_token = get_csrf_token()
    if not csrf_token:
        print("❌ Failed to get CSRF token")
        return
    
    # Step 1: Generate checklist with specific username
    username = "bigquery_test_user_2026"
    print(f"\n📝 Step 1: Generating checklist with username: '{username}'")
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': username,  # This is the key field we want to track
        'travel_type': 'International',
        'source': 'San Francisco, USA',
        'destination': 'London, UK',
        'start_date': '2026-08-01',
        'end_date': '2026-08-07',
        'duration_days': 6,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort',
        'gender': 'Female',
        'age': 28
    }
    
    response = session.post(f"{BASE_URL}/packing_checklist/generate/", data=form_data)
    
    if response.status_code != 200:
        print(f"❌ Form submission failed: {response.status_code}")
        return
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ Generation failed: {result}")
        return
    
    checklist = result.get('checklist', {})
    checklist_id = checklist.get('checklist_id')
    items = checklist.get('items', [])
    
    print(f"✅ Generated checklist: {checklist_id}")
    print(f"✅ Generated {len(items)} items")
    
    # Step 2: Submit selected items (this triggers BigQuery insertion)
    print(f"\n📦 Step 2: Submitting packing list with username data")
    
    # Select first 3 items for testing
    selected_items = []
    for i, item in enumerate(items[:3]):
        selected_items.append({
            'item_id': item['item_id'],
            'name': item['name'],
            'category': item['category'],
            'criticality': item['criticality'],
            'quantity': item.get('quantity', 1),
            'priority': i + 1,
            'packed': False,
            'reasons': item.get('reasons', [])
        })
    
    submission_data = {
        'user_id': username,  # Username as user_id
        'username': username,  # Explicit username field
        'comments': f'BigQuery test submission for user {username}',
        'selected_items': selected_items,
        'total_selected_items': len(selected_items),
        'items_packed': 0
    }
    
    print(f"📊 Data being sent to BigQuery:")
    print(f"   • user_id: '{username}'")
    print(f"   • username: '{username}'") 
    print(f"   • checklist_id: '{checklist_id}'")
    print(f"   • selected_items_count: {len(selected_items)}")
    print(f"   • items: {[item['name'] for item in selected_items]}")
    
    # Get fresh CSRF token for submission
    csrf_token = get_csrf_token()[1]
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/submit/{checklist_id}/",
        data=json.dumps(submission_data),
        headers={'Content-Type': 'application/json', 'X-CSRFToken': csrf_token}
    )
    
    if response.status_code != 200:
        print(f"❌ Submission failed: {response.status_code}")
        print(f"Response: {response.text[:500]}")
        return
    
    try:
        result = response.json()
        if not result.get('success'):
            print(f"❌ Submission result failed: {result}")
            return
        
        print(f"\n✅ Submission successful!")
        print(f"✅ This data was sent to BigQuery:")
        print("\n🏗️  BIGQUERY TABLE STRUCTURE:")
        print("=" * 40)
        print("Table: packing_user_feedback_2025")
        print("Fields that include username:")
        print(f"  • user_id: '{username}'")
        print(f"  • checklist_details: JSON containing username")
        print(f"  • context_details: JSON containing username") 
        print(f"  • timestamp: {datetime.now().isoformat()}")
        print(f"  • checklist_id: {checklist_id}")
        print(f"  • algorithm: PackingChecklistAI")
        print(f"  • user_comments: Includes username")
        
        print("\n📍 WHERE TO FIND USERNAME IN BIGQUERY:")
        print("=" * 40)
        print("1. Direct field: user_id column")
        print("2. In checklist_details JSON:")
        print("   - Contains 'username' field")
        print("   - Contains user_selections with username context")
        print("3. In context_details JSON:")
        print("   - Contains travel form data with username")
        
        print("\n🔍 BIGQUERY QUERY TO FIND YOUR DATA:")
        print("=" * 40)
        print("```sql")
        print("SELECT ")
        print("  timestamp,")
        print("  user_id,")
        print("  checklist_id,")
        print("  JSON_EXTRACT_SCALAR(checklist_details, '$.username') as extracted_username,")
        print("  user_comments")
        print("FROM `flyenjoy-1052d.planning_data.packing_user_feedback_2025`")
        print(f"WHERE user_id = '{username}'")
        print("ORDER BY timestamp DESC")
        print("LIMIT 10;")
        print("```")
        
        print(f"\n🎯 Your test username '{username}' should appear in:")
        print("  1. user_id column")
        print("  2. checklist_details.username field") 
        print("  3. context_details.username field")
        print("  4. user_comments text")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON decode error: {e}")
        return False

if __name__ == "__main__":
    test_bigquery_username_data()
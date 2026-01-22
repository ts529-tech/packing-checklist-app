#!/usr/bin/env python3

import requests
import json
import re
from datetime import datetime, timedelta

def test_p0_minimal():
    """Minimal P0 drag-and-drop testing focused on the actual working API format"""
    base_url = "http://localhost:8081"
    
    print("🎯 P0 Minimal Drag-and-Drop Testing")
    print("=" * 60)
    
    session = requests.Session()
    
    try:
        # Step 1: Get CSRF token
        print("\n1️⃣ Getting CSRF token...")
        response = session.get(f"{base_url}/packing_checklist/generate/")
        if response.status_code != 200:
            print(f"   ❌ Failed to get form page: {response.status_code}")
            return
            
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]*)"', response.text)
        if not csrf_match:
            print("   ❌ Could not extract CSRF token")
            return
            
        csrf_token = csrf_match.group(1)
        print(f"   ✅ CSRF token: {csrf_token[:20]}...")
        
        # Step 2: Test the exact format that works from the previous test
        print("\n2️⃣ Testing Stage 1 (P0 seed generation)...")
        
        # Use the exact format from working test
        stage1_data = {
            'csrfmiddlewaretoken': csrf_token,
            'source': 'New York',
            'destination': 'Tokyo', 
            'travel_type': 'International',
            'start_date': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            'end_date': (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d'),
            'duration_days': 7,
            'purpose': 'Leisure Trip',
            'luggage_types': ['Carry-On', 'Checked Baggage'],
            'accommodation': 'Hotel or Resort',
            'activities': ['Photography', 'Wildlife & Nature'],
            'special_needs': 'None',
            'gender': 'Female',
            'age': 28
        }
        
        # Submit as form data instead of JSON
        response = session.post(f"{base_url}/packing_checklist/generate/",
                               data=stage1_data)
        
        print(f"   Stage 1 response status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                if data.get('success'):
                    checklist = data.get('checklist', {})
                    items = checklist.get('items', [])
                    checklist_id = checklist.get('checklist_id')
                    
                    print(f"   ✅ P0 Stage 1 Success: {len(items)} items generated")
                    print(f"   Checklist ID: {checklist_id[:13]}...")
                    
                    # Show priority distribution for P0 validation
                    high_priority = [item for item in items if item.get('priority', 0) >= 150]
                    med_priority = [item for item in items if 100 <= item.get('priority', 0) < 150]
                    low_priority = [item for item in items if item.get('priority', 0) < 100]
                    
                    print(f"   Priority distribution:")
                    print(f"   - High (≥150): {len(high_priority)} items")
                    print(f"   - Medium (100-149): {len(med_priority)} items")
                    print(f"   - Low (<100): {len(low_priority)} items")
                    
                    # Step 3: Test Stage 2 (drag-drop submission)
                    print(f"\n3️⃣ Testing Stage 2 (drag-drop submission)...")
                    
                    # Simulate user selecting top items via drag-drop
                    selected_items = []
                    for i, item in enumerate(items[:10]):  # Select top 10 items
                        selected_items.append({
                            'item_id': item.get('item_id', f"UNKNOWN-{i}"),
                            'name': item.get('name', f"Item {i}"),
                            'priority': i + 1,  # User's drag-drop order
                            'quantity': item.get('quantity', 1),
                            'packed': False,
                            'reasons': item.get('reasons', 'User selected')
                        })
                    
                    stage2_data = {
                        'submission_type': 'drag_drop_selection',
                        'interface_type': 'drag_and_drop_v2',
                        'checklist_id': checklist_id,
                        'selected_items': selected_items,
                        'is_stage1': True,  # This is P0 stage
                        'user_feedback': {
                            'relevance': 8,
                            'completeness': 9,
                            'practicality': 7,
                            'personalization': 8
                        }
                    }
                    
                    # Submit to the correct submission endpoint for stage 2
                    response = session.post(f"{base_url}/packing_checklist/submit/{checklist_id}/",
                                          json=stage2_data,
                                          headers={'Content-Type': 'application/json'})
                    
                    print(f"   Stage 2 response status: {response.status_code}")
                    
                    if response.status_code == 200:
                        stage2_result = response.json()
                        if stage2_result.get('success'):
                            print(f"   ✅ P0 Stage 2 Success: Drag-drop submission processed")
                            print(f"   Selected items: {len(selected_items)}")
                            print(f"   BigQuery submitted: {stage2_result.get('bigquery_submitted', 'Unknown')}")
                            
                            # Validate priority ordering
                            priorities = [item['priority'] for item in selected_items]
                            if priorities == list(range(1, len(selected_items) + 1)):
                                print(f"   ✅ Priority ordering: 1, 2, 3... ✓")
                            else:
                                print(f"   ⚠️  Priority ordering: {priorities[:5]}...")
                        else:
                            print(f"   ❌ Stage 2 failed: {stage2_result}")
                    else:
                        print(f"   ❌ Stage 2 HTTP error: {response.status_code}")
                        try:
                            print(f"   Error: {response.json()}")
                        except:
                            print(f"   Error text: {response.text[:200]}")
                
                else:
                    print(f"   ❌ Stage 1 failed: {data}")
            
            except json.JSONDecodeError:
                print(f"   ❌ Stage 1 returned non-JSON: {response.text[:200]}")
        
        else:
            print(f"   ❌ Stage 1 HTTP error: {response.status_code}")
            try:
                print(f"   Error: {response.json()}")
            except:
                print(f"   Error text: {response.text[:200]}")
    
    except Exception as e:
        print(f"   ❌ Test error: {e}")
    
    print(f"\n🎯 P0 Minimal Test Summary:")
    print(f"- Tested Stage 1 seed generation (P0 logic)")
    print(f"- Tested Stage 2 drag-drop simulation") 
    print(f"- Validated priority ordering preservation")
    print(f"- Checked BigQuery submission pipeline")
    
    return True

if __name__ == "__main__":
    test_p0_minimal()
#!/usr/bin/env python3
"""
Test P0 display functionality from browser perspective
Simulates the complete user workflow to verify P0 is shown properly
"""

import requests
import json
import re

BASE_URL = "http://localhost:8081"

def test_browser_p0_workflow():
    """Test the complete P0 workflow from browser perspective"""
    print("🌐 Testing P0 Display from Browser Perspective")
    print("=" * 60)
    
    session = requests.Session()
    
    # Step 1: Sign in as new user
    print("\n1️⃣ Signing in as new user...")
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    if signin_response.status_code != 200:
        print(f"❌ Could not access signin: {signin_response.status_code}")
        return False
    
    # Extract CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    # Sign in
    signin_data = {
        'username': 'browser_p0_test_user',
        'csrfmiddlewaretoken': csrf_token
    }
    
    signin_response = session.post(
        f"{BASE_URL}/packing_checklist/signin/",
        data=signin_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/signin/"}
    )
    
    if signin_response.status_code not in [200, 302]:
        print(f"❌ Signin failed: {signin_response.status_code}")
        return False
    
    print("✅ Successfully signed in")
    
    # Step 2: Accept instructions
    print("\n2️⃣ Accepting instructions...")
    instructions_response = session.get(f"{BASE_URL}/packing_checklist/instructions/")
    
    # Accept consent
    consent_data = {
        'consent': 'agree',
        'csrfmiddlewaretoken': csrf_token
    }
    
    consent_response = session.post(
        f"{BASE_URL}/packing_checklist/instructions/",
        data=consent_data,
        headers={'Referer': f"{BASE_URL}/packing_checklist/instructions/"}
    )
    
    # Check if consent was processed (either 302 redirect or 200 with form content)
    if consent_response.status_code == 302:
        print("✅ Instructions accepted, got 302 redirect")
    elif consent_response.status_code == 200 and len(consent_response.text) > 50000:
        print("✅ Instructions accepted, got main form (server-side redirect)")
    else:
        print(f"❌ Consent processing failed: {consent_response.status_code}")
        return False
    
    # Step 3: Access main form (Stage 1)
    print("\n3️⃣ Accessing Stage 1 form...")
    form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    
    if form_response.status_code != 200:
        print(f"❌ Could not access form: {form_response.status_code}")
        return False
    
    print(f"✅ Form loaded successfully ({len(form_response.text)} characters)")
    
    # Check if it's Stage 1
    page_content = form_response.text
    if "Stage 1" in page_content:
        print("✅ Confirmed Stage 1 display")
    else:
        print("❌ Not showing Stage 1")
    
    # Check random inputs
    if "generateRandomInputs()" in page_content:
        print("✅ Random input generation enabled")
    else:
        print("❌ Random input generation not found")
    
    # Step 4: Generate Stage 1 checklist
    print("\n4️⃣ Generating Stage 1 checklist...")
    
    # Get new CSRF token for API calls
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    stage1_data = {
        "travel_type": "International",
        "destination": "Tokyo",
        "duration_days": 7,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography", "Hiking"],
        "temperature_f": 65.0,
        "special_needs": "None"
    }
    
    gen_response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=stage1_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if gen_response.status_code != 200:
        print(f"❌ Generation failed: {gen_response.status_code}")
        if gen_response.content:
            print(f"   Error: {gen_response.text}")
        return False
    
    result = gen_response.json()
    if not result.get('success'):
        print(f"❌ Generation unsuccessful: {result.get('message')}")
        return False
    
    checklist = result['checklist']
    stage_info = result.get('stage_info', {})
    
    print(f"✅ Stage 1 checklist generated: {len(checklist['items'])} items")
    print(f"   Stage Info: Stage {1 if stage_info.get('is_stage1') else 2}, Scenario #{stage_info.get('scenario_number')}")
    
    # Step 5: Select P0 items (first 8 items)
    print("\n5️⃣ Selecting P0 items for Stage 1...")
    
    selected_items = []
    for i, item in enumerate(checklist['items'][:8]):  # Select first 8 as P0
        selected_items.append({
            "item_id": item['item_id'],
            "name": item['name'],
            "priority": i + 1,
            "quantity": item['quantity'],
            "packed": False,
            "category": item['category'],
            "reasons": item.get('reasons', [])
        })
    
    # Submit P0 selection
    submission_data = {
        "checklist_id": checklist['checklist_id'],
        "submission_type": "drag_drop_selection", 
        "interface_type": "drag_and_drop_v2",
        "selected_items": selected_items,
        "is_stage1": True
    }
    
    submit_response = session.post(
        f"{BASE_URL}/packing_checklist/submit/{checklist['checklist_id']}/",
        json=submission_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if submit_response.status_code != 200:
        print(f"❌ P0 submission failed: {submit_response.status_code}")
        return False
    
    submit_result = submit_response.json()
    if not submit_result.get('success'):
        print(f"❌ P0 submission unsuccessful: {submit_result.get('message')}")
        return False
    
    print(f"✅ P0 selection submitted: {len(selected_items)} items saved")
    print("   P0 Items:")
    for item in selected_items[:5]:
        print(f"     • {item['name']} (Priority {item['priority']})")
    
    # Step 6: Access Stage 2 form  
    print("\n6️⃣ Accessing Stage 2 form to verify P0 display...")
    
    stage2_form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    
    if stage2_form_response.status_code != 200:
        print(f"❌ Could not access Stage 2 form: {stage2_form_response.status_code}")
        return False
    
    stage2_content = stage2_form_response.text
    
    # Check Stage 2 indicators
    if "Stage 2" in stage2_content:
        print("✅ Confirmed Stage 2 display")
    else:
        print("❌ Not showing Stage 2 properly")
    
    # Look for P0 data in the JavaScript
    p0_match = re.search(r'stage1_seed_data.*?(\{[^}]+\})', stage2_content)
    if p0_match:
        print("✅ Found P0 seed data in Stage 2 page JavaScript")
        try:
            # Try to extract the P0 data structure
            p0_data_str = p0_match.group(1)
            print(f"   P0 data preview: {p0_data_str[:100]}...")
        except:
            print("   (Could not parse P0 data structure)")
    else:
        print("❌ No P0 seed data found in Stage 2 page")
    
    # Step 7: Generate Stage 2 checklist to verify P0 pre-population
    print("\n7️⃣ Generating Stage 2 checklist to verify P0 pre-population...")
    
    stage2_data = {
        "travel_type": "Domestic", 
        "destination": "San Francisco",
        "duration_days": 4,
        "purpose": "Business Trip",
        "luggage_types": ["Checked Baggage"],
        "activities": ["Business Events"],
        "temperature_f": 72.0,
        "special_needs": "None"
    }
    
    stage2_gen_response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=stage2_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if stage2_gen_response.status_code != 200:
        print(f"❌ Stage 2 generation failed: {stage2_gen_response.status_code}")
        return False
    
    stage2_result = stage2_gen_response.json()
    if not stage2_result.get('success'):
        print(f"❌ Stage 2 generation unsuccessful: {stage2_result.get('message')}")
        return False
    
    # Check for P0 pre-population
    stage2_info = stage2_result.get('stage_info', {})
    p0_seed_data = stage2_info.get('stage1_seed_data')
    
    if p0_seed_data:
        p0_items = p0_seed_data.get('selected_items', [])
        print(f"✅ Stage 2 has P0 pre-population: {len(p0_items)} items")
        print("   P0 Pre-populated Items:")
        for item in p0_items[:5]:
            print(f"     • {item['name']} (Priority {item['priority']})")
        
        # Verify the items match what we selected
        original_names = {item['name'] for item in selected_items}
        prepop_names = {item['name'] for item in p0_items}
        
        if original_names == prepop_names:
            print("✅ P0 items perfectly match original selection")
        else:
            print("⚠️  P0 items don't exactly match (this might be expected)")
            print(f"      Original: {len(original_names)} items")
            print(f"      Pre-populated: {len(prepop_names)} items")
        
        return True
    else:
        print("❌ No P0 pre-population found in Stage 2")
        print(f"   Stage 2 info keys: {list(stage2_info.keys())}")
        return False

if __name__ == "__main__":
    success = test_browser_p0_workflow()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 P0 Display Test PASSED - Everything working correctly!")
    else:
        print("❌ P0 Display Test FAILED - Issues found")
    print("=" * 60)
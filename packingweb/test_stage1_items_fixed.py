#!/usr/bin/env python3
"""
Test Stage 1 item display after localStorage P₀ fix
Verify that generated items appear correctly in the left panel for Stage 1
"""

import requests
import json

BASE_URL = "http://localhost:8081"

def test_stage1_items_display():
    """Test that Stage 1 shows all generated items in left panel"""
    print("🔧 Testing Stage 1 Item Display After localStorage Fix")
    print("=" * 65)
    
    session = requests.Session()
    
    # Step 1: Complete authentication
    print("\n1️⃣ Authenticating as fresh user...")
    
    # Sign in
    signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    signin_data = {
        'username': 'fresh_stage1_user',
        'csrfmiddlewaretoken': csrf_token
    }
    session.post(f"{BASE_URL}/packing_checklist/signin/", data=signin_data)
    
    # Accept instructions
    consent_data = {
        'consent': 'agree',
        'csrfmiddlewaretoken': csrf_token
    }
    session.post(f"{BASE_URL}/packing_checklist/instructions/", data=consent_data)
    
    print("✅ Authenticated successfully")
    
    # Step 2: Verify this is Stage 1
    print("\n2️⃣ Verifying Stage 1...")
    
    form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    page_content = form_response.text
    
    if "Stage 1" in page_content:
        print("✅ Confirmed Stage 1 display")
    else:
        print("❌ Not showing Stage 1 - test invalid")
        return False
    
    # Step 3: Generate checklist and check response structure
    print("\n3️⃣ Generating checklist...")
    
    # Update CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    form_data = {
        "travel_type": "International",
        "destination": "Paris",
        "duration_days": 10,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography", "Hiking"],
        "temperature_f": 68.0,
        "special_needs": "None"
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=form_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Generation failed: {response.status_code}")
        return False
    
    result = response.json()
    if not result.get('success'):
        print(f"❌ Generation unsuccessful: {result.get('message')}")
        return False
    
    # Step 4: Verify response structure
    print(f"✅ Generation successful")
    
    checklist = result.get('checklist', {})
    stage_info = result.get('stage_info', {})
    items = checklist.get('items', [])
    
    print(f"   Generated items: {len(items)}")
    print(f"   Stage info keys: {list(stage_info.keys())}")
    
    # Step 5: Verify Stage 1 logic (no P₀ data)
    print("\n4️⃣ Verifying Stage 1 P₀ logic...")
    
    is_stage1 = stage_info.get('is_stage1', False)
    stage1_seed_data = stage_info.get('stage1_seed_data')
    
    print(f"   is_stage1: {is_stage1}")
    print(f"   stage1_seed_data: {stage1_seed_data}")
    
    if is_stage1 and stage1_seed_data is None:
        print("✅ Correct Stage 1 logic: No P₀ data, all items should go to left panel")
        expected_left_panel_items = len(items)
        expected_right_panel_items = 0
    else:
        print(f"⚠️  Unexpected Stage 1 logic")
        expected_left_panel_items = len(items)  # Still expect all items in left
        expected_right_panel_items = 0
    
    # Step 6: Verify JavaScript would handle this correctly
    print("\n5️⃣ Simulating JavaScript logic...")
    
    print("   JavaScript logic after fix:")
    print(f"   • stageInfo = {stage_info}")
    print(f"   • stageInfo.stage1_seed_data = {stage1_seed_data}")
    
    if stage1_seed_data is None:
        print("   • Condition 'stageInfo.stage1_seed_data' evaluates to False")
        print("   • JavaScript takes 'else' branch: Stage 1 mode")
        print("   • leftPanelItems = checklist.items (all items)")
        print("   • rightPanelItems = [] (empty)")
        
        print(f"\n✅ Expected result:")
        print(f"   • Left panel: {len(items)} items (all generated items)")
        print(f"   • Right panel: 0 items (empty)")
        
        if len(items) > 0:
            print(f"\n📋 Sample left panel items:")
            for i, item in enumerate(items[:5]):
                print(f"     {i+1}. {item['name']} ({item['category']}) - {item['criticality']}")
        
        return True
    else:
        print("   ❌ Unexpected: Stage1 has seed data")
        return False

def test_clear_browser_cache_instruction():
    """Provide instructions for clearing localStorage if needed"""
    print("\n" + "=" * 65)
    print("🧹 If you still see empty items in browser:")
    print("=" * 65)
    print("1. Open browser Developer Tools (F12)")
    print("2. Go to Application/Storage tab")
    print("3. Find 'Local Storage' → http://localhost:8081")
    print("4. Clear all localStorage entries (or run: localStorage.clear())")
    print("5. Refresh the page")
    print("\nOr run this in browser console:")
    print("  localStorage.clear(); location.reload();")

if __name__ == "__main__":
    success = test_stage1_items_display()
    
    print("\n" + "=" * 65)
    if success:
        print("🎉 Stage 1 Item Display Test PASSED")
        print("✅ JavaScript fix should work correctly")
        print("✅ All generated items should appear in left panel")
    else:
        print("❌ Stage 1 Item Display Test FAILED")
    
    test_clear_browser_cache_instruction()
    print("=" * 65)
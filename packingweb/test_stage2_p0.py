#!/usr/bin/env python3
"""
Test script for Stage 2 P0 pre-population functionality
Tests the complete authentication and P0 seed data flow
"""

import requests
import json

BASE_URL = "http://localhost:8081"

# Create a session to persist cookies across requests
session = requests.Session()

def signin_user(username="test_stage2_user"):
    """Sign in and create test user"""
    print(f"🔐 Signing in user: {username}")
    
    # Get signin page first (for CSRF)
    response = session.get(f"{BASE_URL}/packing_checklist/signin/")
    
    if response.status_code == 200:
        # Extract CSRF token from cookies
        csrf_token = None
        for cookie in session.cookies:
            if cookie.name == 'csrftoken':
                csrf_token = cookie.value
                break
        
        if not csrf_token:
            print("❌ Could not get CSRF token")
            return False
            
        # Sign in with the user
        signin_data = {
            'username': username,
            'csrfmiddlewaretoken': csrf_token
        }
        
        signin_response = session.post(
            f"{BASE_URL}/packing_checklist/signin/",
            data=signin_data,
            headers={'Referer': f"{BASE_URL}/packing_checklist/signin/"}
        )
        
        if signin_response.status_code in [200, 302]:
            print(f"✅ Successfully signed in as {username}")
            return True
        else:
            print(f"❌ Signin failed: {signin_response.status_code}")
            return False
    
    return False

def test_stage1_completion():
    """Complete Stage 1 to create P0 seed data"""
    print("\n🌱 Testing Stage 1 completion...")
    
    # Get CSRF token first
    page_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    if page_response.status_code != 200:
        print(f"❌ Could not access form page: {page_response.status_code}")
        return False
    
    # Extract CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    if not csrf_token:
        print("❌ Could not get CSRF token for API request")
        return False
    
    # Generate checklist for Stage 1
    stage1_data = {
        "travel_type": "International",
        "destination": "Japan",
        "duration_days": 5,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography", "Hiking"],
        "temperature_f": 45.0,
        "special_needs": "None"
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=stage1_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"✅ Stage 1 checklist generated: {len(result['checklist']['items'])} items")
            
            # Submit Stage 1 selection (simulate drag-drop)
            selected_items = []
            for i, item in enumerate(result['checklist']['items'][:10]):  # Select first 10 as P0
                selected_items.append({
                    "item_id": item['item_id'],
                    "name": item['name'],
                    "priority": i + 1,
                    "quantity": item['quantity'],
                    "packed": False,
                    "category": item['category'],
                    "reasons": item.get('reasons', [])
                })
            
            # Submit selection
            submission_data = {
                "checklist_id": result['checklist']['checklist_id'],
                "submission_type": "drag_drop_selection",
                "interface_type": "drag_and_drop_v2",
                "selected_items": selected_items,
                "is_stage1": True
            }
            
            submit_response = session.post(
                f"{BASE_URL}/packing_checklist/submit/{result['checklist']['checklist_id']}/",
                json=submission_data,
                headers={
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrf_token,
                    'Referer': f"{BASE_URL}/packing_checklist/generate/"
                }
            )
            
            if submit_response.status_code == 200:
                submit_result = submit_response.json()
                if submit_result.get('success'):
                    print(f"✅ Stage 1 completed! P0 seed data saved with {len(selected_items)} items")
                    return True
                else:
                    print(f"❌ Stage 1 submission failed: {submit_result.get('message')}")
            else:
                print(f"❌ Stage 1 submission request failed: {submit_response.status_code}")
        else:
            print(f"❌ Stage 1 generation failed: {result.get('message')}")
    else:
        print(f"❌ Stage 1 generation request failed: {response.status_code}")
        if response.content:
            print(f"   Error details: {response.text}")
    
    return False

def test_stage2_p0_prepopulation():
    """Test Stage 2 P0 pre-population"""
    print("\n🔄 Testing Stage 2 P0 pre-population...")
    
    # Get CSRF token for Stage 2 request
    page_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
    if page_response.status_code != 200:
        print(f"❌ Could not access form page for Stage 2: {page_response.status_code}")
        return False
    
    # Extract CSRF token
    csrf_token = None
    for cookie in session.cookies:
        if cookie.name == 'csrftoken':
            csrf_token = cookie.value
            break
    
    if not csrf_token:
        print("❌ Could not get CSRF token for Stage 2 request")
        return False
    
    # Generate checklist for Stage 2 (should have P0 pre-populated)
    stage2_data = {
        "travel_type": "Domestic",
        "destination": "Los Angeles",
        "duration_days": 3,
        "purpose": "Business Trip",
        "luggage_types": ["Checked Baggage"],
        "activities": ["Business Events", "Photography"],
        "temperature_f": 75.0,
        "special_needs": "None"
    }
    
    response = session.post(
        f"{BASE_URL}/packing_checklist/generate/",
        json=stage2_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'Referer': f"{BASE_URL}/packing_checklist/generate/"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"✅ Stage 2 checklist generated: {len(result['checklist']['items'])} items")
            
            # Debug: Print entire response structure
            print(f"\n🔍 Stage 2 Response Keys: {list(result.keys())}")
            
            # Check if P0 data is present in stage_info
            stage_info = result.get('stage_info', {})
            p0_data = stage_info.get('stage1_seed_data')
            if p0_data:
                selected_items = p0_data.get('selected_items', [])
                print(f"✅ P0 seed data found: {len(selected_items)} pre-selected items")
                
                # Display P0 items
                print("\n📋 P0 Seed Items (from Stage 1):")
                for item in selected_items[:5]:  # Show first 5
                    print(f"   • {item['name']} (Priority: {item['priority']}, Qty: {item['quantity']})")
                
                # Display stage info
                print(f"\n📊 Stage Info:")
                print(f"   • Is Stage 1: {stage_info.get('is_stage1', False)}")
                print(f"   • Scenario Number: {stage_info.get('scenario_number', 'Unknown')}")
                
                return True
            else:
                print("❌ No P0 seed data found in Stage 2 response")
                print(f"   stage1_seed_data value: {p0_data}")
                
                # Check stage info details
                print(f"\n📊 Stage Info Details:")
                print(f"   • Stage Info Keys: {list(stage_info.keys()) if stage_info else 'No stage_info'}")
                print(f"   • Is Stage 1: {stage_info.get('is_stage1', 'Unknown')}")
                print(f"   • Scenario Number: {stage_info.get('scenario_number', 'Unknown')}")
                
                return False
        else:
            print(f"❌ Stage 2 generation failed: {result.get('message')}")
    else:
        print(f"❌ Stage 2 generation request failed: {response.status_code}: {response.text}")
    
    return False

def main():
    """Run Stage 2 P0 tests"""
    print("🚀 Starting Stage 2 P0 Pre-population Tests")
    print("=" * 55)
    
    # Step 1: Sign in
    if not signin_user():
        print("💥 Authentication failed, stopping tests")
        return
    
    # Step 2: Complete Stage 1
    if not test_stage1_completion():
        print("💥 Stage 1 completion failed, stopping tests")
        return
    
    # Step 3: Test Stage 2 P0 pre-population
    if not test_stage2_p0_prepopulation():
        print("💥 Stage 2 P0 pre-population failed")
        return
    
    print("\n🎉 All Stage 2 P0 tests completed successfully!")
    print("=" * 55)

if __name__ == "__main__":
    main()
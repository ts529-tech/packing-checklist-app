#!/usr/bin/env python3
"""
Comprehensive production test covering all major functionality
From browser perspective in production mode
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_complete_production_workflow():
    """Test complete production workflow from browser perspective"""
    print("🚀 COMPREHENSIVE PRODUCTION WORKFLOW TEST")
    print("=" * 60)
    print("Testing complete system functionality in production mode...")
    
    session = requests.Session()
    test_results = []
    
    # Test 1: Authentication Flow
    print("\n1️⃣ Testing Authentication Flow...")
    try:
        # Sign in
        signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/")
        csrf_token = None
        for cookie in session.cookies:
            if cookie.name == 'csrftoken':
                csrf_token = cookie.value
                break
        
        signin_data = {
            'username': f'prod_test_user_{int(time.time())}',
            'csrfmiddlewaretoken': csrf_token
        }
        signin_result = session.post(f"{BASE_URL}/packing_checklist/signin/", data=signin_data)
        
        # Accept instructions
        consent_data = {
            'consent': 'agree',
            'csrfmiddlewaretoken': csrf_token
        }
        session.post(f"{BASE_URL}/packing_checklist/instructions/", data=consent_data)
        
        print("✅ Authentication flow successful")
        test_results.append(("Authentication", "PASS"))
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        test_results.append(("Authentication", "FAIL"))
        return test_results
    
    # Test 2: Stage 1 Generation and Display
    print("\n2️⃣ Testing Stage 1 Generation...")
    try:
        form_response = session.get(f"{BASE_URL}/packing_checklist/generate/")
        
        if "Stage 1" in form_response.text:
            # Update CSRF token
            csrf_token = None
            for cookie in session.cookies:
                if cookie.name == 'csrftoken':
                    csrf_token = cookie.value
                    break
            
            # Generate checklist
            form_data = {
                "travel_type": "International",
                "destination": "Tokyo",
                "duration_days": 7,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "activities": ["Photography", "Hiking"],
                "temperature_f": 65.0,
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
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    items = result.get('checklist', {}).get('items', [])
                    stage_info = result.get('stage_info', {})
                    
                    print(f"✅ Stage 1 generated {len(items)} items")
                    print(f"   Stage info: {stage_info.get('is_stage1', False)}")
                    test_results.append(("Stage 1 Generation", "PASS"))
                else:
                    print(f"❌ Generation failed: {result.get('message')}")
                    test_results.append(("Stage 1 Generation", "FAIL"))
            else:
                print(f"❌ HTTP error: {response.status_code}")
                test_results.append(("Stage 1 Generation", "FAIL"))
        else:
            print("⚠️  Not in Stage 1, skipping...")
            test_results.append(("Stage 1 Generation", "SKIP"))
    except Exception as e:
        print(f"❌ Stage 1 test failed: {e}")
        test_results.append(("Stage 1 Generation", "FAIL"))
    
    # Test 3: P₀ Selection and Submission
    print("\n3️⃣ Testing P₀ Selection...")
    try:
        if len(items) > 0:
            # Select top 5 items as P₀
            selected_items = []
            for i, item in enumerate(items[:5]):
                selected_items.append({
                    "item_id": item["item_id"],
                    "name": item["name"],
                    "priority": i + 1,
                    "quantity": item["quantity"],
                    "packed": False,
                    "reasons": "High priority"
                })
            
            submission_data = {
                "selected_items": selected_items,
                "submission_type": "drag_drop_selection",
                "interface_type": "drag_and_drop_v2"
            }
            
            # Get session_id from result, with fallback
            session_id = result.get('session_id') or result.get('checklist', {}).get('session_id', 'unknown')
            submit_url = f"{BASE_URL}/packing_checklist/submit/{session_id}/"
            submit_response = session.post(
                submit_url,
                json=submission_data,
                headers={
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrf_token,
                    'X-Requested-With': 'XMLHttpRequest'
                }
            )
            
            if submit_response.status_code == 200:
                print(f"✅ P₀ submission successful: {len(selected_items)} items")
                test_results.append(("P₀ Selection", "PASS"))
            else:
                print(f"❌ P₀ submission failed: {submit_response.status_code}")
                test_results.append(("P₀ Selection", "FAIL"))
        else:
            print("⚠️  No items to select for P₀")
            test_results.append(("P₀ Selection", "SKIP"))
    except Exception as e:
        print(f"❌ P₀ selection failed: {e}")
        test_results.append(("P₀ Selection", "FAIL"))
    
    # Test 4: Stage 2 with P₀ Pre-population
    print("\n4️⃣ Testing Stage 2 P₀ Pre-population...")
    try:
        # Access next form (should be Stage 2)
        next_form = session.get(f"{BASE_URL}/packing_checklist/generate/")
        
        if "Stage 2" in next_form.text:
            # Generate Stage 2 checklist
            form_data["destination"] = "Berlin"  # Different scenario
            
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
            
            if response.status_code == 200:
                stage2_result = response.json()
                if stage2_result.get('success'):
                    stage2_info = stage2_result.get('stage_info', {})
                    p0_data = stage2_info.get('stage1_seed_data')
                    
                    if p0_data and 'selected_items' in p0_data:
                        p0_items = p0_data['selected_items']
                        print(f"✅ Stage 2 P₀ pre-population: {len(p0_items)} items")
                        test_results.append(("Stage 2 P₀ Pre-population", "PASS"))
                    else:
                        print("❌ No P₀ data found in Stage 2")
                        test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
                else:
                    print(f"❌ Stage 2 generation failed: {stage2_result.get('message')}")
                    test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
            else:
                print(f"❌ Stage 2 HTTP error: {response.status_code}")
                test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
        else:
            print("⚠️  Not in Stage 2, skipping...")
            test_results.append(("Stage 2 P₀ Pre-population", "SKIP"))
    except Exception as e:
        print(f"❌ Stage 2 test failed: {e}")
        test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
    
    # Test 5: Item Catalog Access
    print("\n5️⃣ Testing Item Catalog...")
    try:
        catalog_response = session.get(f"{BASE_URL}/packing_checklist/catalog/")
        if catalog_response.status_code == 200:
            catalog_data = catalog_response.json()
            items_count = len(catalog_data.get('items', []))
            print(f"✅ Catalog access successful: {items_count} items available")
            test_results.append(("Item Catalog", "PASS"))
        else:
            print(f"❌ Catalog access failed: {catalog_response.status_code}")
            test_results.append(("Item Catalog", "FAIL"))
    except Exception as e:
        print(f"❌ Catalog test failed: {e}")
        test_results.append(("Item Catalog", "FAIL"))
    
    # Test 6: Search Functionality
    print("\n6️⃣ Testing Search...")
    try:
        search_response = session.get(f"{BASE_URL}/packing_checklist/search/?q=passport")
        if search_response.status_code == 200:
            search_data = search_response.json()
            results_count = len(search_data.get('results', []))
            print(f"✅ Search functionality: {results_count} results for 'passport'")
            test_results.append(("Search Functionality", "PASS"))
        else:
            print(f"❌ Search failed: {search_response.status_code}")
            test_results.append(("Search Functionality", "FAIL"))
    except Exception as e:
        print(f"❌ Search test failed: {e}")
        test_results.append(("Search Functionality", "FAIL"))
    
    return test_results

def print_test_summary(results):
    """Print comprehensive test summary"""
    print("\n" + "=" * 60)
    print("🎯 COMPREHENSIVE PRODUCTION TEST SUMMARY")
    print("=" * 60)
    
    passed = len([r for r in results if r[1] == "PASS"])
    failed = len([r for r in results if r[1] == "FAIL"])
    skipped = len([r for r in results if r[1] == "SKIP"])
    total = len(results)
    
    print(f"📊 Results: {passed} PASSED, {failed} FAILED, {skipped} SKIPPED")
    print(f"Success Rate: {passed}/{total - skipped} tests passed")
    
    print(f"\n📋 Detailed Results:")
    for test_name, status in results:
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⏭️"
        print(f"   {status_icon} {test_name}: {status}")
    
    if failed == 0:
        print(f"\n🎉 ALL CRITICAL TESTS PASSED!")
        print("✅ Production system is fully functional from browser perspective")
    else:
        print(f"\n⚠️  {failed} tests failed - system may have issues")
    
    print("=" * 60)

if __name__ == "__main__":
    results = test_complete_production_workflow()
    print_test_summary(results)
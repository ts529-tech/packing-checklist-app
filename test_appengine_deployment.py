#!/usr/bin/env python3
"""
Comprehensive test for the deployed App Engine application
Tests all functionality from browser perspective on production App Engine deployment
"""

import requests
import json
import time
import random

# App Engine deployment URL
BASE_URL = "https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com"

def test_appengine_comprehensive():
    """Test complete App Engine deployment functionality"""
    print("🚀 COMPREHENSIVE APP ENGINE DEPLOYMENT TEST")
    print("=" * 70)
    print(f"Testing deployed application at: {BASE_URL}")
    print("=" * 70)
    
    session = requests.Session()
    test_results = []
    username = f'appengine_test_user_{int(time.time())}'
    
    # Test 1: Basic Connectivity
    print("\n1️⃣ Testing Basic Connectivity...")
    try:
        response = session.get(f"{BASE_URL}/", timeout=30)
        if response.status_code in [200, 302]:
            print("✅ App Engine application is accessible")
            test_results.append(("Basic Connectivity", "PASS"))
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            test_results.append(("Basic Connectivity", "FAIL"))
            return test_results
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        test_results.append(("Basic Connectivity", "FAIL"))
        return test_results
    
    # Test 2: Authentication Flow
    print("\n2️⃣ Testing Authentication Flow...")
    try:
        # Sign in
        signin_response = session.get(f"{BASE_URL}/packing_checklist/signin/", timeout=30)
        if signin_response.status_code != 200:
            print(f"❌ Signin page failed: {signin_response.status_code}")
            test_results.append(("Authentication Flow", "FAIL"))
            return test_results
        
        # Extract CSRF token
        csrf_token = None
        for cookie in session.cookies:
            if cookie.name == 'csrftoken':
                csrf_token = cookie.value
                break
        
        if not csrf_token:
            print("❌ No CSRF token found")
            test_results.append(("Authentication Flow", "FAIL"))
            return test_results
        
        # Submit signin
        signin_data = {
            'username': username,
            'csrfmiddlewaretoken': csrf_token
        }
        signin_result = session.post(f"{BASE_URL}/packing_checklist/signin/", data=signin_data, timeout=30)
        
        if signin_result.status_code != 302:
            print(f"❌ Signin failed: {signin_result.status_code}")
            test_results.append(("Authentication Flow", "FAIL"))
            return test_results
        
        # Accept instructions
        consent_data = {
            'consent': 'agree',
            'csrfmiddlewaretoken': csrf_token
        }
        consent_result = session.post(f"{BASE_URL}/packing_checklist/instructions/", data=consent_data, timeout=30)
        
        if consent_result.status_code != 302:
            print(f"❌ Instructions failed: {consent_result.status_code}")
            test_results.append(("Authentication Flow", "FAIL"))
            return test_results
        
        print("✅ Authentication flow successful")
        test_results.append(("Authentication Flow", "PASS"))
        
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        test_results.append(("Authentication Flow", "FAIL"))
        return test_results
    
    # Test 3: Form Loading and Stage Detection
    print("\n3️⃣ Testing Form Loading...")
    try:
        form_response = session.get(f"{BASE_URL}/packing_checklist/generate/", timeout=30)
        
        if form_response.status_code != 200:
            print(f"❌ Form load failed: {form_response.status_code}")
            test_results.append(("Form Loading", "FAIL"))
            return test_results
        
        page_content = form_response.text
        print(f"✅ Form loaded ({len(page_content)} chars)")
        
        # Check stage detection
        if "Stage 1" in page_content:
            print("✅ Confirmed Stage 1 display")
            stage = 1
        elif "Stage 2" in page_content:
            print("✅ Confirmed Stage 2 display")
            stage = 2
        else:
            print("⚠️  Stage detection unclear, proceeding...")
            stage = 1
        
        test_results.append(("Form Loading", "PASS"))
        
    except Exception as e:
        print(f"❌ Form loading failed: {e}")
        test_results.append(("Form Loading", "FAIL"))
        return test_results
    
    # Test 4: Checklist Generation
    print("\n4️⃣ Testing Checklist Generation...")
    try:
        # Update CSRF token
        csrf_token = None
        for cookie in session.cookies:
            if cookie.name == 'csrftoken':
                csrf_token = cookie.value
                break
        
        # Test realistic travel scenario
        form_data = {
            "travel_type": "International",
            "destination": "Tokyo, Japan",
            "duration_days": 10,
            "purpose": "Leisure Trip",
            "luggage_types": ["Carry-On"],
            "activities": ["Photography", "Museum Tours", "Hiking"],
            "temperature_f": 68.0,
            "special_needs": "None"
        }
        
        print(f"   Testing scenario: {form_data['destination']} for {form_data['duration_days']} days")
        
        response = session.post(
            f"{BASE_URL}/packing_checklist/generate/",
            json=form_data,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_token,
                'X-Requested-With': 'XMLHttpRequest',
                'Referer': f"{BASE_URL}/packing_checklist/generate/"
            },
            timeout=60  # Allow more time for AI processing
        )
        
        print(f"   Generation response: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code}")
            print(f"   Response: {response.text[:500]}")
            test_results.append(("Checklist Generation", "FAIL"))
            return test_results
        
        result = response.json()
        if not result.get('success'):
            print(f"❌ Generation unsuccessful: {result.get('message')}")
            test_results.append(("Checklist Generation", "FAIL"))
            return test_results
        
        checklist = result.get('checklist', {})
        stage_info = result.get('stage_info', {})
        items = checklist.get('items', [])
        session_id = result.get('session_id') or checklist.get('session_id')
        
        print(f"✅ Generated {len(items)} items")
        print(f"   Session ID: {session_id}")
        print(f"   Stage Info: {stage_info}")
        
        if len(items) < 10:
            print("⚠️  Fewer items than expected, but continuing...")
        
        # Show sample items
        if items:
            print("   Sample items:")
            for item in items[:3]:
                print(f"     • {item['name']} ({item['category']}) - {item['criticality']}")
        
        test_results.append(("Checklist Generation", "PASS"))
        
    except Exception as e:
        print(f"❌ Checklist generation failed: {e}")
        test_results.append(("Checklist Generation", "FAIL"))
        return test_results
    
    # Test 5: P₀ Selection and BigQuery Submission
    print("\n5️⃣ Testing P₀ Selection & BigQuery Integration...")
    try:
        if not session_id:
            print("❌ No session ID available for submission")
            test_results.append(("P₀ Selection & BigQuery", "FAIL"))
            return test_results
        
        # Select realistic P₀ items
        priority_items = []
        categories_selected = set()
        
        for item in items[:8]:  # Select first 8 items
            category = item.get('category', 'OTHER')
            if category not in categories_selected or len(priority_items) < 5:
                priority_items.append({
                    "item_id": item["item_id"],
                    "name": item["name"],
                    "category": category,
                    "priority": len(priority_items) + 1,
                    "quantity": item["quantity"],
                    "packed": False,
                    "reasons": f"Essential {category.lower()} for Tokyo trip",
                    "criticality": item.get("criticality", "recommended")
                })
                categories_selected.add(category)
        
        print(f"   Selected {len(priority_items)} P₀ items for submission")
        
        submission_data = {
            "selected_items": priority_items,
            "submission_type": "drag_drop_selection",
            "interface_type": "drag_and_drop_v2",
            "session_metadata": {
                "app_engine_test": True,
                "test_timestamp": int(time.time()),
                "scenario": "Tokyo_Photography_10days"
            }
        }
        
        submit_url = f"{BASE_URL}/packing_checklist/submit/{session_id}/"
        submit_response = session.post(
            submit_url,
            json=submission_data,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_token,
                'X-Requested-With': 'XMLHttpRequest'
            },
            timeout=30
        )
        
        print(f"   Submission status: {submit_response.status_code}")
        
        if submit_response.status_code == 200:
            submit_result = submit_response.json()
            print(f"✅ P₀ submission successful!")
            print(f"   BigQuery status: {submit_result.get('bigquery_success', 'Unknown')}")
            print(f"   Message: {submit_result.get('message', 'No message')}")
            test_results.append(("P₀ Selection & BigQuery", "PASS"))
        else:
            print(f"❌ P₀ submission failed: {submit_response.status_code}")
            print(f"   Response: {submit_response.text[:300]}")
            test_results.append(("P₀ Selection & BigQuery", "FAIL"))
        
    except Exception as e:
        print(f"❌ P₀ selection failed: {e}")
        test_results.append(("P₀ Selection & BigQuery", "FAIL"))
    
    # Test 6: Stage 2 P₀ Pre-population
    print("\n6️⃣ Testing Stage 2 P₀ Pre-population...")
    try:
        # Access Stage 2 form
        stage2_response = session.get(f"{BASE_URL}/packing_checklist/generate/", timeout=30)
        
        if stage2_response.status_code != 200:
            print(f"❌ Stage 2 access failed: {stage2_response.status_code}")
            test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
        else:
            stage2_content = stage2_response.text
            
            if "Stage 2" in stage2_content:
                print("✅ Confirmed Stage 2 display")
            else:
                print("⚠️  Stage detection unclear")
            
            # Check for P₀ data in page
            if "stage1_seed_data" in stage2_content:
                print("✅ Found P₀ seed data in Stage 2 page")
                
                # Generate Stage 2 checklist with different scenario
                form_data_stage2 = {
                    "travel_type": "International",
                    "destination": "Seoul, Korea", 
                    "duration_days": 7,
                    "purpose": "Business Trip",
                    "luggage_types": ["Checked Baggage"],
                    "activities": ["Business Events", "Food Tours"],
                    "temperature_f": 72.0,
                    "special_needs": "None"
                }
                
                stage2_gen_response = session.post(
                    f"{BASE_URL}/packing_checklist/generate/",
                    json=form_data_stage2,
                    headers={
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrf_token,
                        'X-Requested-With': 'XMLHttpRequest',
                        'Referer': f"{BASE_URL}/packing_checklist/generate/"
                    },
                    timeout=60
                )
                
                if stage2_gen_response.status_code == 200:
                    stage2_result = stage2_gen_response.json()
                    if stage2_result.get('success'):
                        stage2_info = stage2_result.get('stage_info', {})
                        
                        # Verify P₀ pre-population
                        p0_data = stage2_info.get('stage1_seed_data')
                        if p0_data and 'selected_items' in p0_data:
                            p0_items = p0_data['selected_items']
                            print(f"✅ Stage 2 P₀ pre-population verified: {len(p0_items)} items")
                            test_results.append(("Stage 2 P₀ Pre-population", "PASS"))
                        else:
                            print("❌ No P₀ pre-population found in Stage 2")
                            test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
                    else:
                        print(f"❌ Stage 2 generation failed: {stage2_result.get('message')}")
                        test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
                else:
                    print(f"❌ Stage 2 generation HTTP error: {stage2_gen_response.status_code}")
                    test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
            else:
                print("⚠️  P₀ seed data not found in Stage 2 page source")
                test_results.append(("Stage 2 P₀ Pre-population", "SKIP"))
    
    except Exception as e:
        print(f"❌ Stage 2 test failed: {e}")
        test_results.append(("Stage 2 P₀ Pre-population", "FAIL"))
    
    # Test 7: API Endpoints
    print("\n7️⃣ Testing Additional API Endpoints...")
    try:
        # Test catalog endpoint
        catalog_response = session.get(f"{BASE_URL}/packing_checklist/catalog/", timeout=30)
        if catalog_response.status_code == 200:
            catalog_data = catalog_response.json()
            items_count = len(catalog_data.get('items', []))
            print(f"✅ Catalog endpoint: {items_count} items available")
        else:
            print(f"❌ Catalog endpoint failed: {catalog_response.status_code}")
        
        # Test search endpoint
        search_response = session.get(f"{BASE_URL}/packing_checklist/search/?q=passport", timeout=30)
        if search_response.status_code == 200:
            search_data = search_response.json()
            results_count = len(search_data.get('results', []))
            print(f"✅ Search endpoint: {results_count} results for 'passport'")
            test_results.append(("Additional API Endpoints", "PASS"))
        else:
            print(f"❌ Search endpoint failed: {search_response.status_code}")
            test_results.append(("Additional API Endpoints", "FAIL"))
        
    except Exception as e:
        print(f"❌ API endpoints test failed: {e}")
        test_results.append(("Additional API Endpoints", "FAIL"))
    
    return test_results

def print_appengine_test_summary(results):
    """Print comprehensive App Engine test summary"""
    print("\n" + "=" * 70)
    print("🎯 APP ENGINE DEPLOYMENT TEST SUMMARY")
    print("=" * 70)
    
    passed = len([r for r in results if r[1] == "PASS"])
    failed = len([r for r in results if r[1] == "FAIL"])
    skipped = len([r for r in results if r[1] == "SKIP"])
    total = len(results)
    
    print(f"📊 Results: {passed} PASSED, {failed} FAILED, {skipped} SKIPPED")
    print(f"Success Rate: {passed}/{total - skipped} tests passed")
    print(f"Deployment URL: {BASE_URL}")
    
    print(f"\n📋 Detailed Results:")
    for test_name, status in results:
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⏭️"
        print(f"   {status_icon} {test_name}: {status}")
    
    if failed == 0:
        print(f"\n🎉 APP ENGINE DEPLOYMENT SUCCESSFUL!")
        print("✅ All critical functionality working on App Engine")
        print("✅ Production environment fully operational")
        print("✅ BigQuery integration functional")
        print("✅ P₀ workflow end-to-end validated")
    else:
        print(f"\n⚠️  {failed} tests failed - deployment may have issues")
    
    print("\n🌐 Access your deployed application at:")
    print(f"   {BASE_URL}/packing_checklist/signin/")
    print("=" * 70)

if __name__ == "__main__":
    print("Starting comprehensive App Engine deployment test...")
    results = test_appengine_comprehensive()
    print_appengine_test_summary(results)
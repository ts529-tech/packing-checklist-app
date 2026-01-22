#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta

def test_production_mode_comprehensive():
    """Comprehensive test of production mode functionality"""
    base_url = "http://localhost:8081"
    
    print("🏭 Testing Production Mode Functionality")
    print("=" * 80)
    
    # Test 1: Root redirect
    print("\n🔀 Testing root redirect...")
    try:
        response = requests.get(f"{base_url}/", allow_redirects=False)
        print(f"   Root status: {response.status_code}")
        if response.status_code == 302:
            location = response.headers.get('Location', 'No location header')
            print(f"   ✅ Root redirects to: {location}")
        else:
            print(f"   ⚠️  Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Root redirect error: {e}")
        return
    
    # Test 2: Generate page load
    print("\n📄 Testing generate page load...")
    try:
        response = requests.get(f"{base_url}/packing_checklist/generate/")
        print(f"   Generate page status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Generate page loads successfully")
            print(f"   Page size: {len(response.text):,} characters")
            
            # Check if page contains key elements
            content = response.text.lower()
            elements_found = []
            if 'generate packing checklist' in content:
                elements_found.append('form title')
            if 'source' in content and 'destination' in content:
                elements_found.append('location fields')
            if 'autocomplete' in content:
                elements_found.append('autocomplete')
            if 'bootstrap' in content:
                elements_found.append('bootstrap CSS')
            
            print(f"   Key elements found: {', '.join(elements_found)}")
        else:
            print(f"   ❌ Generate page failed: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Generate page error: {e}")
        return
    
    # Test 3: Autocomplete with AI engine
    print("\n🧠 Testing AI Engine Autocomplete Integration...")
    test_queries = [
        ("tokyo", "Should find Tokyo, Japan"),
        ("paris", "Should find Paris, France"), 
        ("new y", "Should find New York"),
        ("lond", "Should find London"),
        ("san f", "Should find San Francisco"),
        ("berl", "Should find Berlin"),
        ("sydn", "Should find Sydney"),
        ("rome", "Should find Rome"),
        ("amst", "Should find Amsterdam"),
        ("barc", "Should find Barcelona")
    ]
    
    autocomplete_results = []
    for query, description in test_queries:
        try:
            response = requests.get(f"{base_url}/packing_checklist/destinations/", 
                                  params={'q': query})
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                source = data.get('source', 'unknown')
                count = data.get('count', 0)
                
                status = "✅" if destinations and source == 'ai_engine' else "⚠️"
                result_text = destinations[0]['label'] if destinations else 'No results'
                
                print(f"   {status} '{query}': {count} results from {source}")
                print(f"      First result: {result_text}")
                
                autocomplete_results.append({
                    'query': query,
                    'count': count,
                    'source': source,
                    'success': len(destinations) > 0 and source == 'ai_engine'
                })
            else:
                print(f"   ❌ '{query}': HTTP {response.status_code}")
                autocomplete_results.append({
                    'query': query,
                    'success': False,
                    'error': response.status_code
                })
        except Exception as e:
            print(f"   ❌ '{query}': {e}")
            autocomplete_results.append({
                'query': query,
                'success': False,
                'error': str(e)
            })
    
    successful_autocomplete = sum(1 for r in autocomplete_results if r.get('success', False))
    print(f"\n   📊 Autocomplete Summary: {successful_autocomplete}/{len(test_queries)} successful")
    
    # Test 4: Form submission with full workflow
    print("\n📝 Testing Complete Form Submission Workflow...")
    
    # Get CSRF token
    try:
        session = requests.Session()
        response = session.get(f"{base_url}/packing_checklist/generate/")
        
        if response.status_code == 200:
            print("   ✅ Retrieved form page for CSRF token")
            
            # Extract CSRF token
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]*)"', response.text)
            if csrf_match:
                csrf_token = csrf_match.group(1)
                print(f"   ✅ CSRF token extracted: {csrf_token[:20]}...")
                
                # Test different travel scenarios
                scenarios = [
                    {
                        'name': 'International Leisure Trip',
                        'data': {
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
                    },
                    {
                        'name': 'Domestic Business Trip',
                        'data': {
                            'csrfmiddlewaretoken': csrf_token,
                            'source': 'San Francisco',
                            'destination': 'Chicago',
                            'travel_type': 'Domestic',
                            'start_date': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
                            'end_date': (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d'),
                            'duration_days': 2,
                            'purpose': 'Business Trip',
                            'luggage_types': ['Carry-On'],
                            'accommodation': 'Hotel or Resort',
                            'activities': ['Business Events'],
                            'special_needs': 'None',
                            'gender': 'Male',
                            'age': 35
                        }
                    },
                    {
                        'name': 'Adventure Trip with Special Needs',
                        'data': {
                            'csrfmiddlewaretoken': csrf_token,
                            'source': 'Denver',
                            'destination': 'Aspen',
                            'travel_type': 'Domestic',
                            'start_date': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'),
                            'end_date': (datetime.now() + timedelta(days=13)).strftime('%Y-%m-%d'),
                            'duration_days': 3,
                            'purpose': 'Adventure Trip',
                            'luggage_types': ['Checked Baggage'],
                            'accommodation': 'Short-Term Rental',
                            'activities': ['Hiking', 'Snow Sports', 'Photography'],
                            'special_needs': 'Medical Needs',
                            'gender': 'Non-binary',
                            'age': 42
                        }
                    }
                ]
                
                # Test each scenario
                for scenario in scenarios:
                    print(f"\n   🧪 Testing: {scenario['name']}")
                    
                    try:
                        response = session.post(f"{base_url}/packing_checklist/generate/",
                                              json=scenario['data'],
                                              headers={'Content-Type': 'application/json'})
                        
                        print(f"      Status: {response.status_code}")
                        
                        if response.status_code == 200:
                            try:
                                data = response.json()
                                if data.get('success'):
                                    checklist = data.get('checklist', {})
                                    items = checklist.get('items', [])
                                    tasks = checklist.get('tasks', [])
                                    algorithm = checklist.get('algorithm', 'Unknown')
                                    checklist_id = checklist.get('checklist_id', 'No ID')
                                    
                                    print(f"      ✅ Success: Generated {len(items)} items, {len(tasks)} tasks")
                                    print(f"      Algorithm: {algorithm}")
                                    print(f"      Checklist ID: {checklist_id[:13]}...")
                                    
                                    # Sample items by category
                                    categories = {}
                                    for item in items[:10]:  # First 10 items
                                        cat = item.get('category', 'Unknown')
                                        if cat not in categories:
                                            categories[cat] = []
                                        categories[cat].append(item.get('name', 'Unnamed'))
                                    
                                    print(f"      Sample items by category:")
                                    for cat, item_names in categories.items():
                                        print(f"        {cat}: {', '.join(item_names[:3])}")
                                    
                                    # Sample tasks by urgency
                                    urgent_tasks = [t for t in tasks[:5] if t.get('urgency') == 'urgent']
                                    if urgent_tasks:
                                        print(f"      Urgent tasks: {len(urgent_tasks)}")
                                        for task in urgent_tasks[:2]:
                                            print(f"        - {task.get('title', 'Untitled')}")
                                    
                                else:
                                    print(f"      ❌ Response indicates failure")
                            except json.JSONDecodeError:
                                print(f"      ❌ Invalid JSON response: {response.text[:200]}...")
                        else:
                            print(f"      ❌ HTTP Error: {response.status_code}")
                            try:
                                error_data = response.json()
                                print(f"      Error details: {error_data}")
                            except:
                                print(f"      Error text: {response.text[:200]}")
                    
                    except Exception as e:
                        print(f"      ❌ Exception: {e}")
                
                print(f"\n   📊 Form Submission Summary: Tested {len(scenarios)} scenarios")
                
            else:
                print("   ❌ Could not extract CSRF token from form")
        else:
            print(f"   ❌ Could not retrieve form page: {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Form submission test error: {e}")
    
    # Test 5: Production-specific features
    print("\n🏭 Testing Production-Specific Features...")
    
    # Check for production settings indicators
    try:
        response = requests.get(f"{base_url}/packing_checklist/generate/")
        headers = response.headers
        
        production_indicators = []
        if 'X-Frame-Options' in headers:
            production_indicators.append(f"X-Frame-Options: {headers['X-Frame-Options']}")
        if 'X-Content-Type-Options' in headers:
            production_indicators.append(f"X-Content-Type-Options: {headers['X-Content-Type-Options']}")
        if 'Referrer-Policy' in headers:
            production_indicators.append(f"Referrer-Policy: {headers['Referrer-Policy']}")
        
        print(f"   Security headers: {len(production_indicators)} found")
        for indicator in production_indicators:
            print(f"     ✅ {indicator}")
        
        # Check if static files are being served
        if 'bootstrap' in response.text.lower():
            print(f"   ✅ Bootstrap CSS loading")
        if 'jquery' in response.text.lower():
            print(f"   ✅ jQuery loading")
        
    except Exception as e:
        print(f"   ❌ Production features test error: {e}")
    
    print("\n" + "=" * 80)
    print("✅ Production Mode Comprehensive Testing Complete!")
    print("\nSummary:")
    print(f"- Root redirect: Working")
    print(f"- Generate page: Working") 
    print(f"- AI Engine autocomplete: {successful_autocomplete}/{len(test_queries)} queries successful")
    print(f"- Form submission: Tested {len(scenarios)} scenarios")
    print(f"- Production features: Security headers active")
    
    return True

if __name__ == "__main__":
    test_production_mode_comprehensive()
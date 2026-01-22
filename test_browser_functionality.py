#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta

def test_browser_functionality():
    """Test browser functionality including autocomplete and form submission"""
    base_url = "http://localhost:8081"
    
    print("🌐 Testing Browser Functionality")
    print("=" * 60)
    
    # Test 1: Check if main page loads
    print("\n📄 Testing main page load...")
    try:
        response = requests.get(f"{base_url}/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 302:
            print("   ✅ Root redirects properly")
        
        response = requests.get(f"{base_url}/packing_checklist/generate/")
        print(f"   Generate page status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Generate page loads successfully")
            print(f"   Page size: {len(response.text)} characters")
        else:
            print(f"   ❌ Generate page failed: {response.text[:200]}")
            return
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return
    
    # Test 2: Autocomplete functionality
    print("\n🔍 Testing autocomplete with AI engine...")
    test_queries = ["tokyo", "paris", "new york", "london"]
    
    for query in test_queries:
        try:
            response = requests.get(f"{base_url}/packing_checklist/destinations/", 
                                  params={'q': query})
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                source = data.get('source', 'unknown')
                
                print(f"   '{query}': {len(destinations)} results from {source}")
                if destinations:
                    print(f"      First result: {destinations[0]['label']}")
            else:
                print(f"   ❌ '{query}': {response.status_code}")
        except Exception as e:
            print(f"   ❌ '{query}': {e}")
    
    # Test 3: Form submission test
    print("\n📝 Testing form submission...")
    
    # Get CSRF token first
    try:
        session = requests.Session()
        response = session.get(f"{base_url}/packing_checklist/generate/")
        
        if response.status_code == 200:
            print("   ✅ Got form page with CSRF token")
            
            # Extract CSRF token from HTML
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]*)"', response.text)
            if csrf_match:
                csrf_token = csrf_match.group(1)
                print(f"   CSRF token: {csrf_token[:20]}...")
                
                # Prepare form data
                tomorrow = datetime.now() + timedelta(days=1)
                next_week = tomorrow + timedelta(days=7)
                duration = (next_week - tomorrow).days
                
                form_data = {
                    'csrfmiddlewaretoken': csrf_token,
                    'source': 'New York',
                    'destination': 'Tokyo',
                    'travel_type': 'International',  # Required field
                    'start_date': tomorrow.strftime('%Y-%m-%d'),
                    'end_date': next_week.strftime('%Y-%m-%d'),
                    'duration_days': duration,  # Required field
                    'purpose': 'Leisure Trip',
                    'luggage_types': ['Carry-On', 'Personal Item'],
                    'accommodation': 'Hotel or Resort',
                    'activities': ['Photography', 'Hiking'],
                    'special_needs': 'None',  # Required field (string for none)
                    'gender': 'Female',
                    'age': 25
                }
                
                # Submit form
                response = session.post(f"{base_url}/packing_checklist/generate/", 
                                      json=form_data,
                                      headers={'Content-Type': 'application/json'})
                
                print(f"   Form submission status: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        checklist = data.get('checklist', {})
                        items = checklist.get('items', [])
                        tasks = checklist.get('tasks', [])
                        
                        print(f"   ✅ Form submission successful!")
                        print(f"   Generated items: {len(items)}")
                        print(f"   Generated tasks: {len(tasks)}")
                        
                        if items:
                            print(f"   Sample items:")
                            for i, item in enumerate(items[:5], 1):
                                print(f"     {i}. {item.get('name', 'Unknown')}")
                        
                        if tasks:
                            print(f"   Sample tasks:")
                            for i, task in enumerate(tasks[:3], 1):
                                print(f"     {i}. {task.get('description', 'Unknown')}")
                        
                    except json.JSONDecodeError:
                        print(f"   ⚠️  Response not JSON: {response.text[:200]}...")
                else:
                    print(f"   ❌ Form submission failed: {response.text[:200]}...")
                    
            else:
                print("   ⚠️  Could not find CSRF token in page")
        else:
            print(f"   ❌ Could not get form page: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Form submission error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Browser functionality testing complete")

if __name__ == "__main__":
    test_browser_functionality()
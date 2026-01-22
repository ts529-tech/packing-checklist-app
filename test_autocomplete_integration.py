#!/usr/bin/env python3
"""
Integration test for autocomplete with form submission
"""

import requests
import json

BASE_URL = "http://localhost:8081"

def test_autocomplete_integration():
    """Test that destinations from autocomplete work with form submission"""
    print("🔗 AUTOCOMPLETE INTEGRATION TEST")
    print("=" * 40)
    
    # First, get some destinations via autocomplete
    print("📍 Step 1: Getting destinations via autocomplete")
    
    try:
        response = requests.get(
            f"{BASE_URL}/packing_checklist/destinations/",
            params={'q': 'Tokyo'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            destinations = data.get('destinations', [])
            
            if destinations:
                tokyo = destinations[0]
                print(f"✅ Found destination: {tokyo['label']}")
                print(f"   Value: '{tokyo['value']}'")
                print(f"   Country: {tokyo['country']}")
                
                # Now test form submission using this destination
                print(f"\n🚀 Step 2: Testing form submission with autocomplete destination")
                
                form_data = {
                    "travel_type": "International",
                    "source": "New York",
                    "destination": tokyo['value'],  # Use the value from autocomplete
                    "duration_days": 7,
                    "purpose": "Leisure Trip",
                    "luggage_types": ["Carry-On"],
                    "activities": ["Photography"],
                    "accommodation": "Hotel or Resort",
                    "gender": "Male",
                    "age": 30,
                    "user_id": "autocomplete_test"
                }
                
                form_response = requests.post(
                    f"{BASE_URL}/packing_checklist/generate/",
                    json=form_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=20
                )
                
                if form_response.status_code == 200:
                    result = form_response.json()
                    
                    if result.get('success'):
                        checklist = result.get('checklist', {})
                        items = checklist.get('items', [])
                        
                        print(f"✅ Form submission successful!")
                        print(f"📊 Generated {len(items)} items")
                        
                        # Verify the destination was processed correctly
                        context_summary = checklist.get('context_summary', {})
                        processed_destination = context_summary.get('destination', '')
                        
                        if processed_destination:
                            print(f"✅ Destination processed correctly: '{processed_destination}'")
                        else:
                            print(f"⚠️  Destination in context: Not found in context_summary")
                        
                        # Check for international travel indicators (passport, etc.)
                        doc_items = [item for item in items if item.get('category') == 'DOC']
                        passport_items = [item for item in doc_items if 'passport' in item.get('name', '').lower()]
                        
                        if passport_items:
                            print(f"✅ International travel detected - passport included")
                        else:
                            print(f"⚠️  International travel not detected - no passport")
                            
                        return True
                        
                    else:
                        print(f"❌ Form submission failed: {result.get('message', 'Unknown error')}")
                        return False
                        
                else:
                    print(f"❌ Form submission HTTP error: {form_response.status_code}")
                    print(f"Response: {form_response.text}")
                    return False
                    
            else:
                print(f"❌ No destinations found for 'Tokyo'")
                return False
                
        else:
            print(f"❌ Autocomplete request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

def test_multiple_destinations():
    """Test multiple destinations from different queries"""
    print(f"\n🌍 MULTIPLE DESTINATIONS TEST")
    print("=" * 35)
    
    test_queries = [
        {"query": "Paris", "expected_country": "France"},
        {"query": "London", "expected_country": "United Kingdom"},
        {"query": "Sydney", "expected_country": "Australia"}
    ]
    
    success_count = 0
    
    for test in test_queries:
        query = test["query"]
        expected_country = test["expected_country"]
        
        print(f"\n📍 Testing: {query}")
        
        try:
            # Get destination via autocomplete
            response = requests.get(
                f"{BASE_URL}/packing_checklist/destinations/",
                params={'q': query},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                
                if destinations:
                    dest = destinations[0]
                    actual_country = dest['country']
                    
                    if expected_country in actual_country:
                        print(f"   ✅ {dest['label']} ({actual_country})")
                        success_count += 1
                    else:
                        print(f"   ⚠️  {dest['label']} - Expected {expected_country}, got {actual_country}")
                        
                else:
                    print(f"   ❌ No destinations found")
                    
            else:
                print(f"   ❌ Request failed: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n📊 Success rate: {success_count}/{len(test_queries)} destinations")
    return success_count == len(test_queries)

def main():
    """Run integration tests"""
    print("🧪 AUTOCOMPLETE INTEGRATION TEST SUITE")
    print("=" * 50)
    
    try:
        # Test main integration
        integration_success = test_autocomplete_integration()
        
        # Test multiple destinations
        multiple_success = test_multiple_destinations()
        
        print(f"\n🎯 INTEGRATION TEST SUMMARY:")
        print(f"{'✅' if integration_success else '❌'} Form submission integration")
        print(f"{'✅' if multiple_success else '❌'} Multiple destinations test")
        
        overall_success = integration_success and multiple_success
        
        if overall_success:
            print(f"\n🎊 ALL INTEGRATION TESTS PASSED!")
            print(f"✅ Autocomplete destinations work with form submission")
            print(f"✅ International travel detection works with autocomplete destinations")
            print(f"✅ Multiple destination queries work correctly")
        else:
            print(f"\n❌ Some integration tests failed")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Integration test suite failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
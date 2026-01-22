#!/usr/bin/env python3
"""
Test the new autocomplete functionality for destinations
"""

import requests
import json

BASE_URL = "http://localhost:8081"

def test_destination_autocomplete():
    """Test destination autocomplete endpoint"""
    print("🔍 DESTINATION AUTOCOMPLETE TEST")
    print("=" * 50)
    
    test_queries = [
        "New",      # Should match New York, New Delhi, etc.
        "Tokyo",    # Should match Tokyo, Japan
        "Paris",    # Should match Paris, France
        "Lond",     # Should match London
        "Aust",     # Should match Australia cities
        "xyz",      # Should return empty or no matches
        "a",        # Single character
        ""          # Empty query
    ]
    
    for query in test_queries:
        print(f"\n📝 Testing query: '{query}'")
        
        try:
            response = requests.get(
                f"{BASE_URL}/packing_checklist/destinations/",
                params={'q': query},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                count = data.get('count', 0)
                
                print(f"✅ Status: {response.status_code}")
                print(f"📊 Results: {len(destinations)} destinations returned")
                
                if destinations:
                    print(f"🌍 Top 5 results:")
                    for i, dest in enumerate(destinations[:5]):
                        print(f"   {i+1}. {dest['label']} (value: {dest['value']})")
                        
                    # Verify data structure
                    first_dest = destinations[0]
                    required_fields = ['value', 'label', 'country']
                    missing_fields = [field for field in required_fields if field not in first_dest]
                    
                    if missing_fields:
                        print(f"⚠️  Missing required fields: {missing_fields}")
                    else:
                        print(f"✅ All required fields present")
                else:
                    print(f"📭 No results found")
                    
            else:
                print(f"❌ Status: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return True

def test_autocomplete_edge_cases():
    """Test edge cases for autocomplete"""
    print(f"\n🧪 EDGE CASE TESTING")
    print("=" * 30)
    
    edge_cases = [
        {"q": "tokyo", "description": "lowercase query"},
        {"q": "PARIS", "description": "uppercase query"},
        {"q": "New York", "description": "query with space"},
        {"q": "São Paulo", "description": "query with special characters"},
        {"q": "üäö", "description": "unicode characters"},
        {"q": "123", "description": "numeric query"},
        {"q": "a" * 100, "description": "very long query"}
    ]
    
    for case in edge_cases:
        query = case["q"]
        desc = case["description"]
        
        print(f"\n📝 Testing {desc}: '{query[:20]}{'...' if len(query) > 20 else ''}'")
        
        try:
            response = requests.get(
                f"{BASE_URL}/packing_checklist/destinations/",
                params={'q': query},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                print(f"✅ Status: {response.status_code} ({len(destinations)} results)")
            else:
                print(f"❌ Status: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def test_performance():
    """Test autocomplete performance"""
    print(f"\n⚡ PERFORMANCE TEST")
    print("=" * 25)
    
    import time
    
    queries = ["New", "Tokyo", "Paris", "London", "Sydney"]
    total_time = 0
    
    for query in queries:
        start_time = time.time()
        
        try:
            response = requests.get(
                f"{BASE_URL}/packing_checklist/destinations/",
                params={'q': query},
                timeout=10
            )
            
            end_time = time.time()
            response_time = end_time - start_time
            total_time += response_time
            
            if response.status_code == 200:
                data = response.json()
                count = len(data.get('destinations', []))
                print(f"✅ '{query}': {response_time:.3f}s ({count} results)")
            else:
                print(f"❌ '{query}': {response_time:.3f}s (HTTP {response.status_code})")
                
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            total_time += response_time
            print(f"❌ '{query}': {response_time:.3f}s (Error: {e})")
    
    avg_time = total_time / len(queries)
    print(f"\n📊 Average response time: {avg_time:.3f}s")
    print(f"{'✅ GOOD' if avg_time < 0.5 else '⚠️  SLOW' if avg_time < 1.0 else '❌ VERY SLOW'} (target: <0.5s)")

def main():
    """Run all autocomplete tests"""
    print("🧪 AUTOCOMPLETE FUNCTIONALITY TEST SUITE")
    print("=" * 60)
    
    try:
        # Test basic functionality
        test_destination_autocomplete()
        
        # Test edge cases
        test_autocomplete_edge_cases()
        
        # Test performance
        test_performance()
        
        print(f"\n🎯 AUTOCOMPLETE TEST SUMMARY:")
        print(f"✅ Basic functionality test completed")
        print(f"✅ Edge case testing completed") 
        print(f"✅ Performance testing completed")
        print(f"\n🎊 All autocomplete tests finished!")
        
        return True
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
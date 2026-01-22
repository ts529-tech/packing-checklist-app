#!/usr/bin/env python3

import requests
import json

def test_autocomplete_endpoint():
    """Test the destination autocomplete with AI engine integration"""
    base_url = "http://localhost:8081"
    
    # Test cases
    test_queries = [
        ("tok", "Should find Tokyo"),
        ("par", "Should find Paris"),
        ("new", "Should find New York"),
        ("lon", "Should find London"),
        ("san", "Should find San Francisco, etc."),
        ("jap", "Should find cities in Japan"),
        ("fran", "Should find France/French cities"),
        ("unit", "Should find United States cities"),
        ("", "Should return empty list for empty query"),
    ]
    
    print("🧪 Testing Autocomplete with AI Engine Integration")
    print("=" * 60)
    
    for query, expected in test_queries:
        print(f"\n🔍 Testing query: '{query}' ({expected})")
        
        try:
            # Test the autocomplete endpoint
            response = requests.get(f"{base_url}/packing_checklist/destinations/", 
                                  params={'q': query})
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                destinations = data.get('destinations', [])
                count = data.get('count', 0)
                source = data.get('source', 'unknown')
                
                print(f"   Source: {source}")
                print(f"   Count: {count} destinations found")
                print(f"   Results: {len(destinations)} returned (limit 20)")
                
                if destinations:
                    print("   Top results:")
                    for i, dest in enumerate(destinations[:5], 1):
                        print(f"     {i}. {dest['label']} ({dest['value']}) - {dest['country']}")
                    
                    if len(destinations) > 5:
                        print(f"     ... and {len(destinations) - 5} more")
                else:
                    print("   No results found")
                    
            else:
                print(f"   ❌ Error: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ Connection Error: Server not running on port 8081")
            break
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    
    # Additional test: verify we're getting AI engine data
    print("\n🤖 Testing AI Engine Integration")
    try:
        response = requests.get(f"{base_url}/packing_checklist/destinations/", 
                              params={'q': 'alamogordo'})  # This city is in AI engine data
        
        if response.status_code == 200:
            data = response.json()
            if data.get('source') == 'ai_engine' and data.get('destinations'):
                print("   ✅ Successfully using AI engine data")
                dest = data['destinations'][0]
                print(f"   Found: {dest['label']}")
            else:
                print("   ⚠️  Not using AI engine data or no results")
        else:
            print(f"   ❌ Error testing AI integration: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_autocomplete_endpoint()
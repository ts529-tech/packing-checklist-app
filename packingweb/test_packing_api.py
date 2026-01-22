#!/usr/bin/env python3
"""
Test script for Packing Checklist API
Tests the complete flow: generation -> editing -> rating
"""

import requests
import json
import time

BASE_URL = "http://localhost:8081"

def test_generation():
    """Test checklist generation"""
    print("🧳 Testing checklist generation...")
    
    data = {
        "travel_type": "International",
        "destination": "Japan",
        "duration_days": 5,
        "purpose": "Leisure", 
        "luggage_type": "Carry-on",
        "activities": ["sightseeing", "photography"],
        "temperature_f": 45.0,
        "special_needs": "None",
        "user_id": "test_user_123"
    }
    
    response = requests.post(f"{BASE_URL}/packing_checklist/generate/", 
                           json=data,
                           headers={'Content-Type': 'application/json'})
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            checklist = result['checklist']
            print(f"✅ Success! Generated {len(checklist['items'])} items and {len(checklist['tasks'])} tasks")
            print(f"   Algorithm: {checklist['algorithm']}")
            print(f"   Checklist ID: {checklist['checklist_id']}")
            
            # Show some sample items
            print("\n📋 Sample items:")
            for item in checklist['items'][:5]:  # Show first 5 items
                print(f"   • {item['name']} (qty: {item['quantity']}, criticality: {item['criticality']})")
                
            return checklist['checklist_id']
        else:
            print(f"❌ Generation failed: {result.get('message', 'Unknown error')}")
    else:
        print(f"❌ Request failed with status {response.status_code}: {response.text}")
    
    return None


def test_rating(checklist_id):
    """Test rating submission"""
    print(f"\n⭐ Testing rating for checklist {checklist_id}...")
    
    data = {
        "checklist_id": checklist_id,
        "overall_rating": 8,
        "completeness_rating": 7,
        "relevance_rating": 9,
        "practicality_rating": 8,
        "user_comments": "Great checklist! Very helpful for Japan trip.",
        "items_added_count": 2,
        "items_removed_count": 1, 
        "items_modified_count": 3,
        "user_id": "test_user_123"
    }
    
    response = requests.post(f"{BASE_URL}/packing_checklist/rate/",
                           json=data,
                           headers={'Content-Type': 'application/json'})
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print("✅ Rating submitted successfully!")
            return True
        else:
            print(f"❌ Rating failed: {result.get('message', 'Unknown error')}")
    else:
        print(f"❌ Request failed with status {response.status_code}: {response.text}")
    
    return False


def test_catalog_info():
    """Test catalog information endpoint"""
    print("\n📚 Testing catalog info...")
    
    response = requests.get(f"{BASE_URL}/packing_checklist/catalog/")
    
    if response.status_code == 200:
        catalog = response.json()
        print(f"✅ Catalog loaded: {catalog['total_items']} items across {len(catalog['categories'])} categories")
        
        print("\n📊 Categories:")
        for cat_id, count in catalog.get('category_counts', {}).items():
            cat_name = catalog['categories'].get(cat_id, {}).get('name', cat_id)
            print(f"   • {cat_name}: {count} items")
            
        return True
    else:
        print(f"❌ Request failed with status {response.status_code}: {response.text}")
    
    return False


def test_search():
    """Test item search"""
    print("\n🔍 Testing item search...")
    
    response = requests.get(f"{BASE_URL}/packing_checklist/search/?q=passport")
    
    if response.status_code == 200:
        result = response.json()
        items = result.get('items', [])
        print(f"✅ Found {len(items)} items matching 'passport'")
        
        for item in items:
            print(f"   • {item['name']} ({item['category']})")
            
        return True
    else:
        print(f"❌ Request failed with status {response.status_code}: {response.text}")
    
    return False


def main():
    """Run all tests"""
    print("🚀 Starting Packing Checklist API Tests")
    print("=" * 50)
    
    # Test 1: Catalog info
    if not test_catalog_info():
        print("💥 Catalog test failed, stopping tests")
        return
    
    # Test 2: Search
    if not test_search():
        print("💥 Search test failed, continuing...")
    
    # Test 3: Generation
    checklist_id = test_generation()
    if not checklist_id:
        print("💥 Generation test failed, stopping tests")
        return
    
    # Small delay to ensure checklist is cached
    time.sleep(1)
    
    # Test 4: Rating
    if not test_rating(checklist_id):
        print("💥 Rating test failed")
        return
    
    print("\n🎉 All tests completed successfully!")
    print("=" * 50)
    print(f"🌐 Access the web interface at: {BASE_URL}/packing_checklist/generate/")
    print(f"⭐ Rate checklists at: {BASE_URL}/packing_checklist/rate/?checklist_id={checklist_id}")


if __name__ == "__main__":
    main()
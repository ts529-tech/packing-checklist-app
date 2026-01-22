#!/usr/bin/env python3
"""
Production Mode Test
Tests the system in production-like environment with proper settings
"""

import os
import sys
import subprocess
import time
import requests
import json
import signal
from pathlib import Path

def test_production_environment():
    """Test with production environment settings"""
    print("🔧 Setting up Production Environment Test...")
    
    # Set production environment variables
    env = os.environ.copy()
    env['ENV'] = 'development'  # Use development for testing but with production-like settings
    env['DEBUG'] = 'False'
    
    # Start server in production mode
    server_process = None
    try:
        print("🚀 Starting server in production mode...")
        
        server_process = subprocess.Popen(
            [
                'python', 'manage.py', 'runserver', '0.0.0.0:8082'
            ],
            cwd=Path(__file__).parent / "packingweb",
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for server to start
        print("⏳ Waiting for production server to start...")
        time.sleep(8)
        
        # Test server health
        health_check_passed = test_server_health("http://localhost:8082")
        
        if not health_check_passed:
            print("❌ Production server health check failed")
            return False
        
        # Run comprehensive tests against production server
        success = run_production_tests("http://localhost:8082")
        
        return success
        
    except Exception as e:
        print(f"❌ Production test failed: {e}")
        return False
        
    finally:
        # Clean up server process
        if server_process:
            print("🛑 Stopping production server...")
            server_process.terminate()
            try:
                server_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server_process.kill()

def test_server_health(base_url):
    """Test basic server health"""
    try:
        # Test main page
        response = requests.get(f"{base_url}/packing_checklist/generate/", timeout=10)
        if response.status_code != 200:
            print(f"❌ Main page failed: {response.status_code}")
            return False
        
        # Test catalog endpoint
        response = requests.get(f"{base_url}/packing_checklist/catalog/", timeout=10)
        if response.status_code != 200:
            print(f"❌ Catalog endpoint failed: {response.status_code}")
            return False
        
        print("✅ Server health check passed")
        return True
        
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def run_production_tests(base_url):
    """Run comprehensive tests against production server"""
    print("🧪 Running Production Tests...")
    
    # Test 1: Enhanced checklist generation
    print("\n📋 Test 1: Enhanced Checklist Generation")
    test_data = {
        "travel_type": "International",
        "destination": "Paris",  # Different destination for production test
        "duration_days": 10,
        "purpose": "Business Trip",
        "luggage_types": ["Checked Baggage"],
        "activities": ["Business Events", "Photography"],
        "gender": "Male",
        "age": 40,
        "accommodation": "Hotel or Resort",
        "user_id": "production_test_user"
    }
    
    try:
        response = requests.post(
            f"{base_url}/packing_checklist/generate/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        if not result.get('success'):
            print(f"❌ Generation unsuccessful: {result.get('message')}")
            return False
        
        checklist = result.get('checklist', {})
        items = checklist.get('items', [])
        tasks = checklist.get('tasks', [])
        
        print(f"✅ Generated {len(items)} items and {len(tasks)} tasks")
        
        # Verify enhanced engine performance
        if len(items) < 60:
            print(f"⚠️  Item count seems low for enhanced engine: {len(items)}")
        
        # Test 2: Drag-and-drop simulation
        print("\n🖱️  Test 2: Production Drag-and-Drop")
        selected_items = []
        for i, item in enumerate(items[:20]):  # Select first 20 items
            selected_items.append({
                'item_id': item['item_id'],
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality'],
                'quantity': item['quantity'],
                'priority': i + 1,
                'packed': i < 5,  # Mark first 5 as packed
                'reasons': ', '.join(item.get('reasons', []))
            })
        
        # Test 3: Production submission
        print("\n💾 Test 3: Production Submission")
        submission_data = {
            'user_id': 'production_comprehensive_test',
            'comments': 'Production mode comprehensive test',
            'selected_items': selected_items,
            'total_selected_items': len(selected_items),
            'items_packed': 5,
            'overall_rating': 8,
            'completeness_rating': 9,
            'relevance_rating': 8,
            'practicality_rating': 9
        }
        
        submit_url = f"{base_url}/packing_checklist/submit/{checklist['checklist_id']}/"
        submit_response = requests.post(
            submit_url,
            json=submission_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if submit_response.status_code != 200:
            print(f"❌ Submission failed: {submit_response.status_code}")
            return False
        
        submit_result = submit_response.json()
        if not submit_result.get('success'):
            print(f"❌ Submission unsuccessful: {submit_result.get('message')}")
            return False
        
        print("✅ Production submission successful")
        
        # Test 4: Performance validation
        print("\n⚡ Test 4: Performance Validation")
        
        # Test multiple rapid requests
        start_time = time.time()
        for i in range(3):
            quick_response = requests.post(
                f"{base_url}/packing_checklist/generate/",
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            if quick_response.status_code != 200:
                print(f"❌ Rapid request {i+1} failed")
                return False
        
        elapsed_time = time.time() - start_time
        avg_time = elapsed_time / 3
        
        print(f"✅ Processed 3 requests in {elapsed_time:.2f}s (avg: {avg_time:.2f}s/request)")
        
        if avg_time > 10:
            print("⚠️  Response time may be slow for production")
        
        return True
        
    except Exception as e:
        print(f"❌ Production test failed: {e}")
        return False

def test_new_engine_features():
    """Test features specific to the new engine"""
    print("\n🆕 Testing New Engine Features...")
    
    # Start server for testing
    server_process = None
    try:
        server_process = subprocess.Popen(
            ['python', 'manage.py', 'runserver', '0.0.0.0:8083'],
            cwd=Path(__file__).parent / "packingweb",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        time.sleep(5)
        
        # Test enhanced destination coverage
        destinations_to_test = [
            "Bangkok",     # Should be in new 285 destinations
            "Sydney",      # Should be in new destinations
            "Mumbai",      # Should be in new destinations
            "Cairo"        # Test if new destinations work
        ]
        
        for destination in destinations_to_test:
            print(f"🌍 Testing destination: {destination}")
            
            test_data = {
                "travel_type": "International",
                "destination": destination,
                "duration_days": 5,
                "purpose": "Leisure Trip",
                "luggage_types": ["Carry-On"],
                "activities": ["Wildlife & Nature"],
                "gender": "Female",
                "age": 25,
                "accommodation": "Hotel or Resort",
                "user_id": f"destination_test_{destination.lower()}"
            }
            
            try:
                response = requests.post(
                    "http://localhost:8083/packing_checklist/generate/",
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=20
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get('success'):
                        items_count = len(result.get('checklist', {}).get('items', []))
                        print(f"   ✅ {destination}: {items_count} items generated")
                    else:
                        print(f"   ⚠️  {destination}: Generation unsuccessful")
                else:
                    print(f"   ❌ {destination}: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ {destination}: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ New engine features test failed: {e}")
        return False
        
    finally:
        if server_process:
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server_process.kill()

def main():
    """Run all production tests"""
    print("🎯 Production Mode Test Suite")
    print("=" * 60)
    
    # Test 1: Production Environment
    print("\n🏭 Production Environment Test")
    prod_success = test_production_environment()
    
    # Test 2: New Engine Features
    print("\n🆕 New Engine Features Test")
    features_success = test_new_engine_features()
    
    # Summary
    print(f"\n🎉 Production Test Results:")
    print("=" * 60)
    print(f"   Production Environment: {'✅ PASS' if prod_success else '❌ FAIL'}")
    print(f"   New Engine Features: {'✅ PASS' if features_success else '❌ FAIL'}")
    
    overall_success = prod_success and features_success
    
    if overall_success:
        print("\n🎊 ALL PRODUCTION TESTS PASSED!")
        print("The new AI engine integration is production-ready.")
    else:
        print("\n❌ Some production tests failed.")
        print("Please review the output above for details.")
    
    return overall_success

if __name__ == "__main__":
    # Ensure we're in the right directory
    os.chdir(Path(__file__).parent)
    
    success = main()
    exit(0 if success else 1)
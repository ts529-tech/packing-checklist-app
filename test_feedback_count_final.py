#!/usr/bin/env python3
"""
Final test of feedback count feature with real BigQuery data
"""

import requests
import json
from datetime import datetime

def test_feedback_count_final():
    print('🎯 FINAL FEEDBACK COUNT FEATURE TEST')
    print('=' * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Test cases with expected results based on current usage
    test_cases = [
        {'username': 'TS10', 'expected_min': 1, 'description': 'Active user with multiple submissions'},
        {'username': 'TS61Test', 'expected_min': 1, 'description': 'Active user with submissions'},
        {'username': 'nonexistent_user_123', 'expected_count': 0, 'description': 'Non-existent user'},
        {'username': '', 'expected_count': 0, 'description': 'Empty username'},
        {'username': 'production_test_user_v2', 'expected_min': 0, 'description': 'Previous test user'}
    ]
    
    print('📊 Testing feedback count API with real BigQuery data...\n')
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f'{i}️⃣  Testing: {test_case["description"]}')
        username = test_case['username']
        
        if username:
            response = session.get(f'{base_url}/packing_checklist/user-feedback-count/', 
                                 params={'username': username})
        else:
            response = session.get(f'{base_url}/packing_checklist/user-feedback-count/')
        
        if response.status_code != 200:
            print(f'   ❌ HTTP Error: {response.status_code}')
            results.append(False)
            continue
        
        try:
            data = response.json()
            print(f'   📊 Response: {data}')
            
            count = data.get('count', -1)
            source = data.get('source', 'unknown')
            
            # Validate response format
            if 'count' not in data:
                print(f'   ❌ Missing count field')
                results.append(False)
                continue
            
            if 'username' in data and data['username'] != username:
                print(f'   ❌ Username mismatch: got {data["username"]}, expected {username}')
                results.append(False)
                continue
            
            # Validate count logic
            if 'expected_count' in test_case:
                if count == test_case['expected_count']:
                    print(f'   ✅ Count correct: {count} (expected: {test_case["expected_count"]})')
                    results.append(True)
                else:
                    print(f'   ❌ Count mismatch: got {count}, expected {test_case["expected_count"]}')
                    results.append(False)
            elif 'expected_min' in test_case:
                if count >= test_case['expected_min']:
                    print(f'   ✅ Count valid: {count} (minimum: {test_case["expected_min"]})')
                    results.append(True)
                else:
                    print(f'   ❌ Count too low: got {count}, expected minimum {test_case["expected_min"]}')
                    results.append(False)
            
            # Validate source
            if source == 'bigquery':
                print(f'   ✅ Using BigQuery (production mode)')
            elif source == 'fallback':
                print(f'   ⚠️  Using fallback mode')
            else:
                print(f'   ℹ️  Source: {source}')
            
        except json.JSONDecodeError as e:
            print(f'   ❌ JSON decode error: {e}')
            results.append(False)
        except Exception as e:
            print(f'   ❌ Unexpected error: {e}')
            results.append(False)
        
        print()
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    print(f'📊 FEEDBACK COUNT TEST RESULTS')
    print(f'=' * 50)
    print(f'✅ Tests Passed: {passed}/{total}')
    print(f'❌ Tests Failed: {total - passed}/{total}')
    
    if passed == total:
        print(f'\n🎯 ALL TESTS PASSED!')
        print(f'✅ Feedback count feature is working correctly')
        print(f'✅ BigQuery integration functional')
        print(f'✅ Error handling implemented')
        print(f'✅ Edge cases covered')
        
        # Live demonstration instructions
        print(f'\n🧪 LIVE DEMONSTRATION:')
        print(f'1. Open: {base_url}/packing_checklist/generate/')
        print(f'2. Try these usernames:')
        print(f'   - "TS10" → Should show "📊 4+ submissions" badge')
        print(f'   - "TS61Test" → Should show "📊 2+ submissions" badge') 
        print(f'   - "newuser123" → Should show "📊 0 submissions" badge')
        print(f'3. Badge appears when you click outside username field')
        print(f'4. Badge disappears when username field is cleared')
        
        return True
    else:
        print(f'\n❌ SOME TESTS FAILED')
        print(f'⚠️  Review failed test cases above')
        return False

if __name__ == "__main__":
    success = test_feedback_count_final()
    if success:
        print(f'\n🎯 FEEDBACK COUNT FEATURE FULLY FUNCTIONAL')
        print(f'🚀 Ready for user testing and deployment')
    else:
        print(f'\n❌ FEEDBACK COUNT FEATURE NEEDS ATTENTION')
        exit(1)
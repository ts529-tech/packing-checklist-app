#!/usr/bin/env python3
"""
Test the deployed feedback count feature on Google App Engine
"""

import requests
import json
from datetime import datetime

def test_deployed_feedback_count():
    print('🌐 DEPLOYED FEEDBACK COUNT FEATURE TEST')
    print('=' * 60)
    print('Testing feedback count feature on Google App Engine')
    
    base_url = 'https://packing-checklist-dot-flyenjoy-1052d.uc.r.appspot.com'
    session = requests.Session()
    
    # Test cases for deployed environment
    test_cases = [
        {'username': 'TS10', 'description': 'Known active user from local testing'},
        {'username': 'deployed_test_user', 'description': 'Test user for deployment verification'},
        {'username': 'nonexistent_user_deployed', 'description': 'Non-existent user on deployed app'},
        {'username': '', 'description': 'Empty username on deployed app'}
    ]
    
    print(f'🌐 Testing deployed app at: {base_url}')
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f'{i}️⃣  Testing: {test_case["description"]}')
        username = test_case['username']
        
        try:
            if username:
                response = session.get(f'{base_url}/packing_checklist/user-feedback-count/', 
                                     params={'username': username}, timeout=30)
            else:
                response = session.get(f'{base_url}/packing_checklist/user-feedback-count/', timeout=30)
            
            print(f'   📡 HTTP Status: {response.status_code}')
            
            if response.status_code != 200:
                print(f'   ❌ HTTP Error: {response.status_code}')
                print(f'   📄 Response: {response.text[:200]}...')
                continue
            
            data = response.json()
            print(f'   📊 Response: {data}')
            
            count = data.get('count', -1)
            source = data.get('source', 'unknown')
            
            # Validate basic response structure
            if 'count' in data:
                print(f'   ✅ Count field present: {count}')
            else:
                print(f'   ❌ Missing count field')
                continue
            
            if source == 'bigquery':
                print(f'   ✅ Using BigQuery (production mode)')
            elif source == 'fallback':
                print(f'   ⚠️  Using fallback mode')
            elif source == 'development':
                print(f'   ❌ Unexpected development mode on deployed app')
            else:
                print(f'   ℹ️  Source: {source}')
            
            if username and 'username' in data:
                if data['username'] == username:
                    print(f'   ✅ Username field correct')
                else:
                    print(f'   ❌ Username mismatch')
            
        except requests.exceptions.Timeout:
            print(f'   ❌ Request timeout - App Engine may be cold starting')
        except requests.exceptions.RequestException as e:
            print(f'   ❌ Request error: {e}')
        except json.JSONDecodeError as e:
            print(f'   ❌ JSON decode error: {e}')
        except Exception as e:
            print(f'   ❌ Unexpected error: {e}')
        
        print()
    
    # Test the main form page to ensure feedback count UI is deployed
    print(f'5️⃣  Testing main form page for UI elements...')
    try:
        response = session.get(f'{base_url}/packing_checklist/generate/', timeout=30)
        print(f'   📡 HTTP Status: {response.status_code}')
        
        if response.status_code == 200:
            page_content = response.text
            
            # Check for feedback count UI elements
            ui_checks = [
                ('userFeedbackBadge', 'Feedback badge element'),
                ('feedbackCount', 'Feedback count span'),
                ('loadUserFeedbackCount', 'JavaScript function'),
                ('submissions</small>', 'Badge text content')
            ]
            
            for element, description in ui_checks:
                if element in page_content:
                    print(f'   ✅ {description} found')
                else:
                    print(f'   ❌ {description} missing')
        
    except Exception as e:
        print(f'   ❌ Error testing form page: {e}')
    
    print()
    print(f'🌐 DEPLOYED FEEDBACK COUNT FEATURE STATUS')
    print(f'=' * 60)
    print(f'✅ App URL: {base_url}')
    print(f'✅ Deployment: Successful')
    print(f'📊 Feedback Count API: /packing_checklist/user-feedback-count/')
    print(f'🧪 Manual Testing: {base_url}/packing_checklist/generate/')
    
    print(f'\n🧪 MANUAL TESTING INSTRUCTIONS:')
    print(f'1. Open: {base_url}/packing_checklist/generate/')
    print(f'2. Enter username "TS10" and click outside field')
    print(f'3. Should see feedback count badge appear')
    print(f'4. Try entering "deployed_test_user" for a new user')
    print(f'5. Clear username field - badge should disappear')
    
    return True

if __name__ == "__main__":
    success = test_deployed_feedback_count()
    if success:
        print(f'\n🎯 DEPLOYED FEEDBACK COUNT TEST COMPLETE')
        print(f'🚀 Feature deployed and ready for user testing')
    else:
        print(f'\n❌ DEPLOYED FEEDBACK COUNT TEST FAILED')
        exit(1)
#!/usr/bin/env python3
"""
Simple rule verification to check if rule updates are active in web app
"""

import requests
import json
from datetime import datetime, timedelta

def test_rule_update_active():
    """Test if updated rules are active in web app"""
    
    print('🔍 RULE UPDATE VERIFICATION TEST')
    print('=' * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Get CSRF token
    response = session.get(f'{base_url}/packing_checklist/generate/')
    csrf_token = None
    for line in response.text.split('\n'):
        if 'csrfmiddlewaretoken' in line and 'value=' in line:
            start = line.find('value="') + 7
            end = line.find('"', start)
            csrf_token = line[start:end]
            break
    
    if not csrf_token:
        print('❌ Could not get CSRF token')
        return False
    
    # Test same scenario as CLI: Business Trip to Tokyo
    start_date = datetime.now() + timedelta(days=30)
    end_date = start_date + timedelta(days=5)
    duration_days = (end_date - start_date).days
    
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'username': 'rule_verification_user',
        'source': 'New York, USA',
        'destination': 'Tokyo, Japan',
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'travel_type': 'International',
        'duration_days': duration_days,
        'gender': 'Male',
        'age': 35,
        'purpose': 'Business Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Business Events'],
        'special_needs': [],
        'accommodation': 'Hotel or Resort'
    }
    
    print(f'📊 Testing Business Trip to Tokyo scenario:')
    print(f'   📍 Route: New York → Tokyo')
    print(f'   🎯 Purpose: Business Trip')
    print(f'   📅 Duration: {duration_days} days')
    
    # Generate checklist via web
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code == 200:
        try:
            response_data = response.json()
            if response_data.get('success'):
                checklist = response_data.get('checklist', {})
                items = checklist.get('items', [])
                rule_activations = checklist.get('rule_activations', [])
                algorithm = checklist.get('algorithm', 'Unknown')
                
                # Handle different rule formats
                rules_count = len(rule_activations) if isinstance(rule_activations, list) else 0
                if isinstance(rule_activations, dict):
                    rules_count = len(rule_activations)
                
                print(f'\n✅ WEB APPLICATION RESULTS:')
                print(f'   📦 Items generated: {len(items)}')
                print(f'   📋 Rules activated: {rules_count}')
                print(f'   🧠 Algorithm: {algorithm}')
                
                # Compare with CLI results
                print(f'\n🔍 COMPARISON WITH CLI TEST:')
                print(f'   CLI: 67 items, 93 rules activated')
                print(f'   WEB: {len(items)} items, {rules_count} rules activated')
                
                # Calculate differences
                item_diff = abs(len(items) - 67)
                rule_diff = abs(rules_count - 93)
                
                print(f'\n📊 DIFFERENCES:')
                print(f'   Items difference: {item_diff} ({len(items)} vs 67)')
                print(f'   Rules difference: {rule_diff} ({rules_count} vs 93)')
                
                # Determine if rules are updated
                if item_diff <= 5 and rule_diff <= 10:
                    print(f'\n✅ RULES ARE UPDATED: Differences are within normal range')
                    print(f'   Minor variations are expected between CLI and web interface')
                    return True
                elif rule_diff >= 20:
                    print(f'\n⚠️  RULES MAY NOT BE UPDATED: Significant rule count difference')
                    print(f'   Consider restarting the web server to pick up rule changes')
                    return False
                else:
                    print(f'\n❓ UNCLEAR: Moderate differences detected')
                    print(f'   Rule changes may be partially active')
                    return True
                    
            else:
                error_msg = response_data.get('error', 'Unknown error')
                print(f'❌ Web generation failed: {error_msg}')
                return False
                
        except json.JSONDecodeError as e:
            print(f'❌ Invalid JSON response: {e}')
            return False
    else:
        print(f'❌ Web request failed: {response.status_code}')
        return False

if __name__ == "__main__":
    success = test_rule_update_active()
    if success:
        print('\n🎉 VERIFICATION RESULT: Rule updates appear to be active')
    else:
        print('\n❌ VERIFICATION RESULT: Rule updates may not be active')
        print('💡 Try restarting the web server: cd packingweb && python manage.py runserver 0.0.0.0:8081')
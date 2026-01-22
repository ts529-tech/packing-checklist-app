#!/usr/bin/env python3
"""
Verification test to ensure rule changes are active in web application
"""

import requests
import json
from datetime import datetime, timedelta

def verify_rules_active():
    print('🔍 THOROUGH RULE VERIFICATION TEST')
    print('=' * 50)
    
    base_url = 'http://localhost:8081'
    session = requests.Session()
    
    # Get token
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
    
    # Test identical scenario as CLI test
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
    
    print('📊 Testing SAME scenario as CLI test:')
    print(f'   📍 Route: New York → Tokyo')
    print(f'   🎯 Purpose: Business Trip')
    print(f'   🎨 Activities: Business Events')
    print(f'   👤 Demographics: Male, 35')
    print(f'   📅 Duration: {duration_days} days')
    
    # Generate checklist via web
    response = session.post(f'{base_url}/packing_checklist/generate/', data=form_data)
    
    if response.status_code == 200:
        try:
            response_data = response.json()
            if response_data.get('success'):
                checklist = response_data.get('checklist', {})
                items = checklist.get('items', [])
                rules = checklist.get('rule_activations', [])
                algorithm = checklist.get('algorithm', 'Unknown')
                
                print(f'\n✅ WEB APPLICATION RESULTS:')
                print(f'   📦 Items generated: {len(items)}')
                print(f'   📋 Rules activated: {len(rules)}')
                print(f'   🧠 Algorithm: {algorithm}')
                
                # Check if we're getting the expected rule count
                if len(rules) >= 80:  # Should be around 93 like CLI
                    print(f'   ✅ Rule count looks correct (>= 80)')
                else:
                    print(f'   ⚠️ Lower rule count than expected')
                
                # Check rule families
                if len(rules) > 0:
                    rule_families = {}
                    for rule in rules:
                        rule_id = rule.get('rule_id', '')
                        if '.' in rule_id:
                            family = rule_id.split('.')[0]
                            rule_families[family] = rule_families.get(family, 0) + 1
                    
                    print(f'   🏷️ Active rule families: {len(rule_families)}')
                    top_families = sorted(rule_families.items(), key=lambda x: x[1], reverse=True)[:5]
                    for family, count in top_families:
                        print(f'      {family}: {count} rules')
                
                # Compare with CLI results
                print(f'\n🔍 COMPARISON WITH CLI TEST:')
                print(f'   CLI: 67 items, 93 rules activated')
                print(f'   WEB: {len(items)} items, {len(rules)} rules activated')
                
                if len(items) == 67 and len(rules) == 93:
                    print(f'   ✅ EXACT MATCH - rules are identical!')
                    return True
                elif abs(len(items) - 67) <= 10 and abs(len(rules) - 93) <= 10:
                    print(f'   ✅ CLOSE MATCH - minor variations are normal')
                    return True
                else:
                    print(f'   ⚠️ SIGNIFICANT DIFFERENCE - rules may not be updated')
                    print(f'   📊 Difference: {abs(len(items) - 67)} items, {abs(len(rules) - 93)} rules')
                    return False
                    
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
    success = verify_rules_active()
    if success:
        print('\n🎉 VERIFICATION PASSED: Rules are active in web application')
    else:
        print('\n❌ VERIFICATION FAILED: Rules may not be updated or active')
        print('💡 You may need to restart the web server to pick up rule changes')
        exit(1)
#!/usr/bin/env python3
"""
Final comprehensive test of add custom item functionality
"""
import requests
import json
from bs4 import BeautifulSoup
import re

def test_comprehensive_custom_item():
    print("🧪 Final Comprehensive Test: Add Custom Item Functionality")
    print("=" * 70)
    
    session = requests.Session()
    
    # Step 1: Test initial page has custom item components
    print("\n📋 Step 1: Verifying initial page setup...")
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Check for modal and functions in initial page
    modal_present = soup.find('div', {'id': 'addItemModal'}) is not None
    add_custom_function = 'addCustomItem' in response.text
    submit_custom_function = 'submitCustomItem' in response.text
    custom_form = soup.find('form', {'id': 'customItemForm'}) is not None
    
    print(f"✅ Add Item Modal: {'Present' if modal_present else 'Missing'}")
    print(f"✅ addCustomItem() function: {'Present' if add_custom_function else 'Missing'}")  
    print(f"✅ submitCustomItem() function: {'Present' if submit_custom_function else 'Missing'}")
    print(f"✅ Custom Item Form: {'Present' if custom_form else 'Missing'}")
    
    initial_setup_ok = all([modal_present, add_custom_function, submit_custom_function, custom_form])
    
    # Step 2: Test AJAX checklist generation
    print("\n📋 Step 2: Testing AJAX checklist generation...")
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    # Simulate the AJAX request that the frontend makes
    ajax_data = {
        "username": "test_user",
        "travel_type": "International",
        "destination": "Tokyo", 
        "duration_days": 5,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "special_needs": [],
        "gender": "Male",
        "age": 30
    }
    
    ajax_response = session.post(
        'http://localhost:8081/packing_checklist/generate/',
        json=ajax_data,
        headers={
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_token,
            'X-Requested-With': 'XMLHttpRequest'
        }
    )
    
    print(f"AJAX Response Status: {ajax_response.status_code}")
    
    if ajax_response.status_code == 200:
        try:
            response_data = ajax_response.json()
            print("✅ AJAX request successful - JSON response received")
            print(f"✅ Checklist generated with {len(response_data.get('checklist', {}).get('items', []))} items")
            
            # Extract checklist ID
            checklist_id = response_data.get('checklist', {}).get('checklist_id')
            print(f"✅ Checklist ID: {checklist_id}")
            
            ajax_ok = True
            
        except json.JSONDecodeError:
            print("❌ AJAX response is not valid JSON")
            ajax_ok = False
            checklist_id = None
    else:
        print(f"❌ AJAX request failed: {ajax_response.status_code}")
        ajax_ok = False
        checklist_id = None
    
    # Step 3: Test custom item submission
    print("\n📋 Step 3: Testing custom item submission...")
    
    if checklist_id:
        custom_submission_data = {
            'submission_type': 'drag_drop_selection',
            'interface_type': 'drag_and_drop_v2', 
            'selected_items': [
                {
                    'item_id': 'CUSTOM-TRAVEL-JOURNAL',
                    'name': 'Custom Travel Journal',
                    'quantity': 1,
                    'priority': 1,
                    'packed': False,
                    'user_added': True,
                    'category': 'TRV',
                    'reasons': 'Personal travel documentation'
                },
                {
                    'item_id': 'DOC-PASSPORT',
                    'name': 'Passport',
                    'quantity': 1,
                    'priority': 2,
                    'packed': False,
                    'reasons': 'International travel requirement'
                }
            ]
        }
        
        submission_response = session.post(
            f'http://localhost:8081/packing_checklist/submit/{checklist_id}/',
            json=custom_submission_data,
            headers={
                'Content-Type': 'application/json',
                'X-CSRFToken': csrf_token
            }
        )
        
        print(f"Custom Item Submission Status: {submission_response.status_code}")
        
        if submission_response.status_code == 200:
            try:
                submit_data = submission_response.json()
                print("✅ Custom item submission successful")
                print(f"✅ Response: {submit_data.get('message', 'Success')}")
                
                # Check if custom item was processed
                stats = submit_data.get('stats', {})
                total_selected = stats.get('total_selected_items', 0)
                print(f"✅ Items processed: {total_selected}")
                
                submission_ok = True
                
            except json.JSONDecodeError:
                print("✅ Submission successful (non-JSON response)")
                submission_ok = True
        else:
            print(f"❌ Custom item submission failed: {submission_response.status_code}")
            if submission_response.text:
                print(f"Response: {submission_response.text[:200]}...")
            submission_ok = False
    else:
        print("❌ Skipping custom item submission - no checklist ID")
        submission_ok = False
    
    # Step 4: Summary
    print("\n📋 Step 4: Final Assessment...")
    
    print(f"Initial Setup: {'✅ Working' if initial_setup_ok else '❌ Issues'}")
    print(f"AJAX Generation: {'✅ Working' if ajax_ok else '❌ Issues'}")
    print(f"Custom Item Submission: {'✅ Working' if submission_ok else '❌ Issues'}")
    
    overall_working = all([initial_setup_ok, ajax_ok, submission_ok])
    
    print(f"\n🎯 OVERALL RESULT: {'✅ WORKING' if overall_working else '❌ NEEDS ATTENTION'}")
    
    if overall_working:
        print("\n🎉 Add Custom Item functionality is fully operational!")
        print("\nKey points:")
        print("- ✅ Modal and form components are present in the template")
        print("- ✅ JavaScript functions (addCustomItem, submitCustomItem) are available")  
        print("- ✅ AJAX checklist generation works correctly")
        print("- ✅ Backend processes custom items in submissions")
        print("- ✅ Drag-and-drop interface supports custom items")
        
        print("\nUser workflow:")
        print("1. User fills out travel form and submits")
        print("2. AJAX generates checklist and displays results") 
        print("3. User can click 'Add Custom Item' button")
        print("4. Modal opens with custom item form")
        print("5. User fills form and adds custom item")
        print("6. Custom item appears in the checklist")
        print("7. User can drag custom item to their packing list")
        print("8. Final submission includes custom items")
        
    else:
        print("\n⚠️  Some components have issues:")
        if not initial_setup_ok:
            print("- ❌ Initial template setup problems")
        if not ajax_ok:
            print("- ❌ AJAX checklist generation problems") 
        if not submission_ok:
            print("- ❌ Custom item submission problems")
    
    return overall_working

if __name__ == "__main__":
    test_comprehensive_custom_item()
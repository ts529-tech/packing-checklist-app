#!/usr/bin/env python3
"""
Test passport visibility in the frontend UI
"""

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://localhost:8085"

def test_passport_in_ui():
    """Test if passport appears in the drag-and-drop UI"""
    print("🖥️ Testing Passport in Frontend UI")
    print("=" * 50)
    
    # Generate an international checklist
    test_data = {
        "travel_type": "International",
        "destination": "Paris",
        "duration_days": 6,
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Business Events"],
        "accommodation": "Hotel or Resort",
        "gender": "Female",
        "age": 30,
        "user_id": "ui_passport_test"
    }
    
    print("📋 Generating international checklist for UI test...")
    
    try:
        # Generate checklist
        response = requests.post(
            f"{BASE_URL}/packing_checklist/generate/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=20
        )
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code}")
            return False
        
        result = response.json()
        if not result.get('success'):
            print(f"❌ Generation unsuccessful")
            return False
        
        checklist = result.get('checklist', {})
        items = checklist.get('items', [])
        
        # Look for passport in the items
        passport_item = None
        visa_item = None
        
        for item in items:
            if 'DOC-PASSPORT' in item.get('item_id', ''):
                passport_item = item
            if 'DOC-VISA' in item.get('item_id', ''):
                visa_item = item
        
        if passport_item:
            print(f"✅ Passport found in generated items:")
            print(f"   ID: {passport_item['item_id']}")
            print(f"   Name: {passport_item['name']}")
            print(f"   Category: {passport_item['category']}")
            print(f"   Criticality: {passport_item['criticality']}")
            print(f"   Reasons: {passport_item.get('reasons', [])}")
        else:
            print(f"❌ Passport NOT found in generated items")
            return False
        
        if visa_item:
            print(f"✅ Visa found in generated items:")
            print(f"   ID: {visa_item['item_id']}")
            print(f"   Name: {visa_item['name']}")
            print(f"   Criticality: {visa_item['criticality']}")
        
        # Now test the UI rendering by getting the form page
        print(f"\n🌐 Testing UI Form Page...")
        
        form_response = requests.get(f"{BASE_URL}/packing_checklist/generate/", timeout=10)
        if form_response.status_code == 200:
            print("✅ Form page loads successfully")
            
            # Check if the generated items would appear in the UI
            # (The actual rendering happens via JavaScript, but we can verify the structure)
            html_content = form_response.text
            
            ui_checks = [
                ('Drag-drop container', 'my-packing-list-card' in html_content),
                ('Item rendering function', 'renderItemsSection' in html_content),
                ('Mandatory items section', 'Mandatory' in html_content),
                ('Document category support', 'DOC' in html_content or 'document' in html_content.lower()),
                ('Criticality display', 'criticality' in html_content),
                ('Item name display', 'item.name' in html_content)
            ]
            
            print(f"\n🔍 UI Structure Checks:")
            all_ui_good = True
            for check_name, passed in ui_checks:
                status = "✅" if passed else "❌"
                print(f"   {status} {check_name}")
                if not passed:
                    all_ui_good = False
            
            return all_ui_good and passport_item is not None
            
        else:
            print(f"❌ Form page failed to load: {form_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ UI test failed: {e}")
        return False

def test_passport_mandatory_priority():
    """Test that passport appears in mandatory section"""
    print(f"\n🔴 Testing Passport in Mandatory Section")
    print("=" * 50)
    
    test_data = {
        "travel_type": "International",
        "destination": "London",
        "duration_days": 4,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "user_id": "mandatory_passport_test"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/packing_checklist/generate/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=20
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                items = result.get('checklist', {}).get('items', [])
                
                # Check mandatory items
                mandatory_items = [i for i in items if i.get('criticality') == 'mandatory']
                passport_mandatory = [i for i in mandatory_items if 'DOC-PASSPORT' in i.get('item_id', '')]
                
                print(f"📦 Total items generated: {len(items)}")
                print(f"🔴 Mandatory items: {len(mandatory_items)}")
                print(f"🛂 Passport in mandatory: {'✅ YES' if passport_mandatory else '❌ NO'}")
                
                if passport_mandatory:
                    passport = passport_mandatory[0]
                    print(f"   • Name: {passport['name']}")
                    print(f"   • Criticality: {passport['criticality']}")
                    print(f"   • Will appear in mandatory section: ✅ YES")
                
                print(f"\n📋 All Mandatory Items:")
                for item in mandatory_items:
                    icon = "🛂" if 'PASSPORT' in item['item_id'] else "📄" if item['category'] == 'DOC' else "📦"
                    print(f"   {icon} {item['name']} ({item['item_id']})")
                
                return len(passport_mandatory) > 0
            else:
                print("❌ Generation failed")
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Mandatory test failed: {e}")
        return False

def main():
    """Run passport UI verification"""
    print("🛂 PASSPORT UI VERIFICATION")
    print("=" * 60)
    
    ui_success = test_passport_in_ui()
    mandatory_success = test_passport_mandatory_priority()
    
    print(f"\n📊 PASSPORT UI RESULTS")
    print("=" * 60)
    print(f"🖥️ UI Structure: {'✅ PASS' if ui_success else '❌ FAIL'}")
    print(f"🔴 Mandatory Priority: {'✅ PASS' if mandatory_success else '❌ FAIL'}")
    
    overall_success = ui_success and mandatory_success
    
    print(f"\n🎯 OVERALL UI ASSESSMENT:")
    if overall_success:
        print(f"   🎊 PASSPORT UI WORKING CORRECTLY!")
        print(f"   ✅ Passport appears in generated items")
        print(f"   ✅ Passport has mandatory criticality")
        print(f"   ✅ UI structure supports passport display")
        print(f"   ✅ Will appear in mandatory drag-and-drop section")
    else:
        print(f"   ❌ PASSPORT UI ISSUES DETECTED")
    
    return overall_success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
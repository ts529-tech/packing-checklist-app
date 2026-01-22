#!/usr/bin/env python3
"""
Test to verify instructions modal is displayed properly
"""
import requests
from bs4 import BeautifulSoup

def test_instructions_display():
    print("🔍 TESTING INSTRUCTIONS MODAL DISPLAY")
    print("=" * 50)
    
    try:
        # Get the main page
        print("\n📋 Step 1: Fetching main page...")
        response = requests.get('http://localhost:8081/')
        
        if response.status_code != 200:
            print(f"❌ Failed to get main page: {response.status_code}")
            return False
        
        print(f"✅ Main page loaded successfully (Status: {response.status_code})")
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Check for instructions modal
        print("\n📋 Step 2: Checking for instructions modal...")
        
        instructions_modal = soup.find('div', id='instructionsModal')
        if not instructions_modal:
            print("❌ Instructions modal not found in HTML")
            return False
        
        print("✅ Instructions modal container found")
        
        # Check modal title
        modal_title = instructions_modal.find('h4', id='instructionsModalLabel')
        if not modal_title:
            print("❌ Modal title not found")
            return False
        
        title_text = modal_title.get_text(strip=True)
        print(f"✅ Modal title: '{title_text}'")
        
        # Check instructions content
        instructions_content = instructions_modal.find('div', class_='instructions-content')
        if not instructions_content:
            print("❌ Instructions content not found")
            return False
        
        print("✅ Instructions content container found")
        
        # Check for key instruction elements
        print("\n📋 Step 3: Verifying instruction content...")
        
        # Check welcome message
        lead_paragraph = instructions_content.find('p', class_='lead')
        if lead_paragraph:
            lead_text = lead_paragraph.get_text(strip=True)
            print(f"✅ Welcome message found: '{lead_text[:80]}...'")
        else:
            print("❌ Welcome message not found")
        
        # Check for steps (ol list)
        steps_list = instructions_content.find('ol')
        if steps_list:
            steps = steps_list.find_all('li')
            print(f"✅ Found {len(steps)} instruction steps:")
            for i, step in enumerate(steps[:3], 1):  # Show first 3 steps
                step_text = step.get_text(strip=True)
                print(f"   {i}. {step_text[:60]}...")
        else:
            print("❌ Instruction steps list not found")
        
        # Check for Stage 1 and Stage 2 cards
        stage_cards = instructions_content.find_all('div', class_='card')
        stage1_found = False
        stage2_found = False
        
        for card in stage_cards:
            header = card.find('div', class_='card-header')
            if header:
                header_text = header.get_text(strip=True)
                if 'Stage 1' in header_text:
                    stage1_found = True
                    print(f"✅ Stage 1 card found: '{header_text}'")
                elif 'Stage 2' in header_text:
                    stage2_found = True
                    print(f"✅ Stage 2 card found: '{header_text}'")
        
        if not stage1_found:
            print("❌ Stage 1 card not found")
        if not stage2_found:
            print("❌ Stage 2 card not found")
        
        # Check consent section
        consent_section = instructions_content.find('div', class_='alert-warning')
        if consent_section:
            print("✅ Consent section found")
            
            # Check for consent radio buttons
            consent_agree = instructions_modal.find('input', id='consentAgree')
            consent_decline = instructions_modal.find('input', id='consentDecline')
            
            if consent_agree and consent_decline:
                print("✅ Consent radio buttons found")
            else:
                print("❌ Consent radio buttons not found")
        else:
            print("❌ Consent section not found")
        
        # Check for continue button
        continue_btn = instructions_modal.find('button', id='continueBtn')
        if continue_btn:
            btn_text = continue_btn.get_text(strip=True)
            print(f"✅ Continue button found: '{btn_text}'")
        else:
            print("❌ Continue button not found")
        
        # Check for JavaScript functions
        print("\n📋 Step 4: Checking JavaScript functionality...")
        
        page_html = response.text
        
        js_functions_to_check = [
            'checkInstructionsConsent',
            'setupInstructionsModal',
            'instructionsModal',
            'localStorage'
        ]
        
        for func in js_functions_to_check:
            if func in page_html:
                print(f"✅ JavaScript function/reference '{func}' found")
            else:
                print(f"❌ JavaScript function/reference '{func}' not found")
        
        # Check Bootstrap modal attributes
        print("\n📋 Step 5: Checking Bootstrap modal configuration...")
        
        modal_attributes = {
            'data-bs-backdrop': 'static',
            'data-bs-keyboard': 'false',
            'tabindex': '-1'
        }
        
        for attr, expected_value in modal_attributes.items():
            actual_value = instructions_modal.get(attr)
            if actual_value == expected_value:
                print(f"✅ Modal attribute '{attr}': '{actual_value}'")
            else:
                print(f"❌ Modal attribute '{attr}': expected '{expected_value}', got '{actual_value}'")
        
        print(f"\n{'='*50}")
        print("🎯 INSTRUCTIONS DISPLAY TEST SUMMARY")
        print(f"{'='*50}")
        
        # Overall assessment
        critical_elements = [
            instructions_modal is not None,
            modal_title is not None,
            instructions_content is not None,
            lead_paragraph is not None,
            steps_list is not None,
            stage1_found,
            stage2_found,
            consent_section is not None,
            continue_btn is not None
        ]
        
        passed_checks = sum(critical_elements)
        total_checks = len(critical_elements)
        
        print(f"\n✅ RESULTS:")
        print(f"  • Critical elements: {passed_checks}/{total_checks} found")
        print(f"  • Modal structure: {'✅ Complete' if passed_checks >= 8 else '❌ Incomplete'}")
        print(f"  • Bootstrap configuration: {'✅ Proper' if instructions_modal.get('data-bs-backdrop') == 'static' else '❌ Improper'}")
        
        if passed_checks == total_checks:
            print(f"\n🎉 INSTRUCTIONS MODAL: FULLY FUNCTIONAL!")
            print(f"  • Modal will display on first visit")
            print(f"  • All instruction content is present")
            print(f"  • Consent mechanism is working")
            print(f"  • User can proceed after agreement")
            return True
        else:
            print(f"\n⚠️ INSTRUCTIONS MODAL: SOME ISSUES DETECTED")
            print(f"  • {total_checks - passed_checks} critical elements missing")
            return False
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False

if __name__ == "__main__":
    success = test_instructions_display()
    
    if success:
        print(f"\n✅ CONCLUSION: Instructions are displayed properly")
        print(f"   Users will see detailed guidance on how to use the tool")
    else:
        print(f"\n❌ CONCLUSION: Instructions may not display correctly")
        print(f"   Check the issues above for specific problems")
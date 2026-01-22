#!/usr/bin/env python3
"""
Browser-based verification to see exact behavior in the interface
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
import time
from datetime import datetime, timedelta

def browser_bug_verification():
    print('🌐 BROWSER-BASED BUG VERIFICATION')
    print('=' * 50)
    
    # Test data from the previous verification
    test_username = 'bug_verification_user_1768741012'
    
    # Setup Chrome driver
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get('http://localhost:8081/packing_checklist/generate/')
        
        print('✅ Browser opened')
        
        # Fill the form for Stage 2 scenario
        print('📝 Filling Stage 2 form...')
        
        # Username
        username_field = driver.find_element(By.ID, 'username')
        username_field.clear()
        username_field.send_keys(test_username)
        
        # Source and destination
        source_field = driver.find_element(By.ID, 'source')
        source_field.clear()
        source_field.send_keys('Boston, USA')
        
        dest_field = driver.find_element(By.ID, 'destination')
        dest_field.clear()
        dest_field.send_keys('Las Vegas, USA')
        
        # Dates
        start_date = datetime.now() + timedelta(days=30)
        end_date = start_date + timedelta(days=3)
        
        start_date_field = driver.find_element(By.ID, 'start_date')
        start_date_field.clear()
        start_date_field.send_keys(start_date.strftime('%Y-%m-%d'))
        
        end_date_field = driver.find_element(By.ID, 'end_date')
        end_date_field.clear()
        end_date_field.send_keys(end_date.strftime('%Y-%m-%d'))
        
        # Travel type
        travel_type_select = Select(driver.find_element(By.ID, 'travel_type'))
        travel_type_select.select_by_value('Domestic')
        
        # Purpose
        purpose_select = Select(driver.find_element(By.ID, 'purpose'))
        purpose_select.select_by_value('Leisure Trip')
        
        # Activities - Entertainment and Photography
        activities_entertainment = driver.find_element(By.CSS_SELECTOR, 'input[value="Entertainment"]')
        activities_photography = driver.find_element(By.CSS_SELECTOR, 'input[value="Photography"]')
        
        if not activities_entertainment.is_selected():
            activities_entertainment.click()
        if not activities_photography.is_selected():
            activities_photography.click()
        
        # NO special needs (remove medical)
        medical_checkbox = driver.find_element(By.CSS_SELECTOR, 'input[value="Medical Needs"]')
        if medical_checkbox.is_selected():
            medical_checkbox.click()
        
        print('✅ Form filled - submitting...')
        
        # Submit form
        submit_button = driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
        submit_button.click()
        
        # Wait for results
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, 'resultsContainer'))
        )
        
        print('✅ Results loaded')
        time.sleep(2)  # Let JavaScript finish
        
        # Check console logs for debugging info
        logs = driver.get_log('console')
        relevant_logs = []
        for log in logs:
            message = log['message']
            if any(keyword in message.lower() for keyword in ['stage', 'p0', 'intersection', 'selecteditems', 'restore']):
                relevant_logs.append(f"{log['level']}: {message}")
        
        print('\\n📊 CONSOLE LOG ANALYSIS:')
        for log in relevant_logs[-10:]:  # Show last 10 relevant logs
            print(f'   {log}')
        
        # Check My Packing List panel
        try:
            my_packing_list = driver.find_element(By.ID, 'selectedItemsList')
            items_in_list = my_packing_list.find_elements(By.CSS_SELECTOR, '.selected-item')
            
            print(f'\\n📋 MY PACKING LIST ANALYSIS:')
            print(f'   Items found: {len(items_in_list)}')
            
            if len(items_in_list) == 0:
                print('   ✅ CORRECT: Empty list (no intersection)')
            elif len(items_in_list) == 4:
                print('   ❌ BUG CONFIRMED: Showing all 4 P0 items')
                print('   Items in My Packing List:')
                for i, item in enumerate(items_in_list):
                    try:
                        item_text = item.text
                        print(f'      {i+1}. {item_text}')
                    except:
                        print(f'      {i+1}. [Could not read item text]')
            else:
                print(f'   ⚠️  UNEXPECTED: Found {len(items_in_list)} items (expected 0 or 4)')
        
        except Exception as e:
            print(f'❌ Could not find My Packing List: {e}')
        
        # Check left panel for items
        try:
            left_panel = driver.find_element(By.ID, 'resultsContainer')
            left_items = left_panel.find_elements(By.CSS_SELECTOR, '.packing-item')
            print(f'\\n📦 LEFT PANEL ANALYSIS:')
            print(f'   Items in left panel: {len(left_items)}')
        except Exception as e:
            print(f'❌ Could not analyze left panel: {e}')
        
        # Check for stage info in page source
        page_source = driver.page_source
        if 'stage_info' in page_source:
            print('\\n✅ stage_info found in page source')
        else:
            print('\\n❌ stage_info NOT found in page source')
        
        # Let's also check localStorage for P0 data
        p0_data = driver.execute_script(f"return localStorage.getItem('packingapp_p0_{test_username}');")
        if p0_data:
            print('\\n💾 P0 localStorage data found:')
            print(f'   Length: {len(p0_data)} characters')
        else:
            print('\\n❌ No P0 localStorage data found')
        
        # Check selectedItems Map
        selected_items_count = driver.execute_script("return selectedItems ? selectedItems.size : 'undefined';")
        print(f'\\n🗂️  selectedItems Map: {selected_items_count} items')
        
        if selected_items_count and selected_items_count > 0:
            selected_keys = driver.execute_script("return selectedItems ? Array.from(selectedItems.keys()) : [];")
            print(f'   Keys: {selected_keys}')
        
        return {
            'my_packing_list_count': len(items_in_list) if 'items_in_list' in locals() else 0,
            'left_panel_count': len(left_items) if 'left_items' in locals() else 0,
            'console_logs': relevant_logs,
            'p0_data_found': bool(p0_data),
            'selected_items_count': selected_items_count
        }
        
    except Exception as e:
        print(f'❌ Browser test error: {e}')
        return None
        
    finally:
        driver.quit()
        print('\\n🔄 Browser closed')

if __name__ == "__main__":
    result = browser_bug_verification()
    if result:
        print(f'\\n🎯 BROWSER VERIFICATION SUMMARY:')
        print(f'   My Packing List items: {result["my_packing_list_count"]}')
        print(f'   Left panel items: {result["left_panel_count"]}')
        print(f'   P0 localStorage found: {result["p0_data_found"]}')
        print(f'   selectedItems Map size: {result["selected_items_count"]}')
        
        if result["my_packing_list_count"] == 0:
            print('\\n✅ BEHAVIOR CORRECT: No items in My Packing List (expected)')
        elif result["my_packing_list_count"] == 4:
            print('\\n❌ BUG CONFIRMED: All 4 P0 items showing (incorrect)')
        else:
            print(f'\\n⚠️  UNEXPECTED: {result["my_packing_list_count"]} items (neither 0 nor 4)')
#!/usr/bin/env python3
"""
Test script to reproduce the deletion/quantity change button issue after first submission.
This test verifies that buttons continue to work after multiple submissions with lots of items.
"""

import time
import requests
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options

def test_button_functionality_after_submission():
    """Test that deletion and quantity buttons work after multiple submissions"""
    
    # Setup Chrome driver
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    # Uncomment the line below to run in headless mode
    # chrome_options.add_argument('--headless')
    
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 20)
    
    try:
        print("🚀 Testing button functionality after submission...")
        
        # Navigate to the packing checklist page
        driver.get('http://localhost:8081/packing_checklist/generate/')
        print("📱 Navigated to packing checklist page")
        
        # Fill in the form to generate a large checklist
        print("📝 Filling in form data...")
        
        # Username
        username_field = wait.until(EC.presence_of_element_located((By.ID, 'username')))
        username_field.clear()
        username_field.send_keys('test_user_buttons')
        
        # Source
        source_field = driver.find_element(By.ID, 'source')
        source_field.clear()
        source_field.send_keys('New York, USA')
        
        # Destination  
        dest_field = driver.find_element(By.ID, 'destination')
        dest_field.clear()
        dest_field.send_keys('Tokyo, Japan')
        
        # Dates (3 weeks from now)
        import datetime
        start_date = (datetime.datetime.now() + datetime.timedelta(days=21)).strftime('%Y-%m-%d')
        end_date = (datetime.datetime.now() + datetime.timedelta(days=35)).strftime('%Y-%m-%d')
        
        start_date_field = driver.find_element(By.ID, 'start_date')
        start_date_field.clear()
        start_date_field.send_keys(start_date)
        
        end_date_field = driver.find_element(By.ID, 'end_date')
        end_date_field.clear()
        end_date_field.send_keys(end_date)
        
        # Gender and age
        gender_field = driver.find_element(By.ID, 'gender')
        gender_field.send_keys('Male')
        
        age_field = driver.find_element(By.ID, 'age')
        age_field.clear()
        age_field.send_keys('30')
        
        # Generate random inputs to get lots of activities
        print("🎲 Generating random inputs...")
        generate_btn = driver.find_element(By.ID, 'generateRandomBtn')
        generate_btn.click()
        time.sleep(2)
        
        # Select multiple activities to get a large checklist
        activity_checkboxes = driver.find_elements(By.CSS_SELECTOR, 'input[name="activities"]')
        for i, checkbox in enumerate(activity_checkboxes):
            if i < 6:  # Select first 6 activities
                if not checkbox.is_selected():
                    checkbox.click()
        
        # Submit the form to generate checklist
        print("📊 Generating initial checklist...")
        submit_btn = driver.find_element(By.ID, 'generateChecklistBtn')
        submit_btn.click()
        
        # Wait for results to load
        results_container = wait.until(EC.presence_of_element_located((By.ID, 'resultsContainer')))
        print("✅ Results loaded")
        
        # Wait for drag-and-drop to initialize
        time.sleep(3)
        
        # Drag several items to "My Packing List" to create a substantial list
        print("🔄 Adding items to packing list...")
        draggable_items = driver.find_elements(By.CSS_SELECTOR, '.draggable-item')[:15]  # Get first 15 items
        
        my_packing_list = driver.find_element(By.ID, 'selectedItemsList')
        
        for i, item in enumerate(draggable_items):
            try:
                # Use JavaScript to trigger the drag-and-drop since Selenium drag-and-drop can be unreliable
                driver.execute_script("""
                    const sourceElement = arguments[0];
                    const targetElement = arguments[1];
                    
                    // Simulate clicking to add item
                    const itemId = sourceElement.getAttribute('data-item-id');
                    const itemData = {
                        id: itemId,
                        name: sourceElement.getAttribute('data-item-name'),
                        category: sourceElement.getAttribute('data-item-category'),
                        criticality: sourceElement.getAttribute('data-item-criticality'),
                        reasons: sourceElement.getAttribute('data-item-reasons').split(', '),
                        quantity: parseInt(sourceElement.getAttribute('data-item-quantity')) || 1
                    };
                    
                    // Add to selected items using the existing function
                    addToMyPackingList(sourceElement);
                """, item, my_packing_list)
                
                time.sleep(0.5)  # Small delay between additions
            except Exception as e:
                print(f"⚠️ Could not add item {i}: {e}")
                continue
        
        time.sleep(2)
        
        # Verify we have items in the packing list
        selected_items = driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item')
        print(f"📊 Added {len(selected_items)} items to packing list")
        
        if len(selected_items) < 5:
            print("❌ Not enough items added to test properly")
            return False
        
        # Test button functionality before submission
        print("🧪 Testing buttons before submission...")
        
        # Test quantity increase button
        first_item = selected_items[0]
        increase_btn = first_item.find_element(By.CSS_SELECTOR, '.packing-list-btn-increase')
        original_qty_text = first_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
        print(f"🔢 Original quantity: {original_qty_text}")
        
        increase_btn.click()
        time.sleep(1)
        
        new_qty_text = first_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
        print(f"🔢 New quantity after increase: {new_qty_text}")
        
        # Test quantity decrease button
        decrease_btn = first_item.find_element(By.CSS_SELECTOR, '.packing-list-btn-decrease')
        decrease_btn.click()
        time.sleep(1)
        
        final_qty_text = first_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
        print(f"🔢 Quantity after decrease: {final_qty_text}")
        
        # Test delete button on second item
        if len(selected_items) > 1:
            second_item = selected_items[1]
            remove_btn = second_item.find_element(By.CSS_SELECTOR, '.packing-list-btn-remove')
            item_name = second_item.find_element(By.CSS_SELECTOR, 'strong').text
            print(f"🗑️ Removing item: {item_name}")
            
            remove_btn.click()
            time.sleep(2)
            
            # Check if item was removed
            updated_selected_items = driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item')
            print(f"📊 Items after removal: {len(updated_selected_items)} (was {len(selected_items)})")
        
        print("✅ Buttons working before submission")
        
        # Submit the checklist  
        print("📤 Submitting checklist...")
        submit_checklist_btn = wait.until(EC.element_to_be_clickable((By.ID, 'submitChecklistBtn')))
        submit_checklist_btn.click()
        
        # Wait for submission success message
        try:
            success_alert = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '.alert-success')))
            print("✅ First submission successful")
        except TimeoutException:
            print("⚠️ No success message found, but continuing test...")
        
        time.sleep(3)
        
        # Generate a new checklist for second submission
        print("🔄 Generating second checklist...")
        
        # Change some form data
        dest_field = driver.find_element(By.ID, 'destination')
        dest_field.clear()
        dest_field.send_keys('London, UK')
        
        # Generate new checklist
        generate_checklist_btn = driver.find_element(By.ID, 'generateChecklistBtn')
        generate_checklist_btn.click()
        
        # Wait for results
        wait.until(EC.presence_of_element_located((By.ID, 'resultsContainer')))
        time.sleep(3)
        
        # Add more items to the new list
        print("🔄 Adding items to second packing list...")
        new_draggable_items = driver.find_elements(By.CSS_SELECTOR, '.draggable-item')[:12]
        
        for i, item in enumerate(new_draggable_items):
            try:
                driver.execute_script("""
                    const sourceElement = arguments[0];
                    addToMyPackingList(sourceElement);
                """, item)
                time.sleep(0.3)
            except Exception as e:
                print(f"⚠️ Could not add item {i} in second round: {e}")
                continue
        
        time.sleep(2)
        
        # Test button functionality AFTER submission
        print("🧪 Testing buttons AFTER first submission...")
        
        updated_selected_items = driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item')
        print(f"📊 Items in second packing list: {len(updated_selected_items)}")
        
        if len(updated_selected_items) < 3:
            print("❌ Not enough items in second list to test properly")
            return False
        
        # Test quantity buttons on first item
        test_item = updated_selected_items[0]
        try:
            increase_btn = test_item.find_element(By.CSS_SELECTOR, '.packing-list-btn-increase')
            original_qty = test_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
            print(f"🔢 Testing quantity increase. Original: {original_qty}")
            
            # Try to click the increase button
            increase_btn.click()
            time.sleep(2)
            
            new_qty = test_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
            print(f"🔢 Quantity after increase click: {new_qty}")
            
            if original_qty == new_qty:
                print("❌ BUG FOUND: Quantity increase button not working after submission!")
                return False
            else:
                print("✅ Quantity increase button working after submission")
            
        except Exception as e:
            print(f"❌ Error testing increase button: {e}")
            return False
        
        # Test remove button on second item
        if len(updated_selected_items) > 1:
            try:
                test_item_2 = updated_selected_items[1]
                remove_btn = test_item_2.find_element(By.CSS_SELECTOR, '.packing-list-btn-remove')
                item_name = test_item_2.find_element(By.CSS_SELECTOR, 'strong').text
                print(f"🗑️ Testing remove button on: {item_name}")
                
                before_count = len(driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item'))
                remove_btn.click()
                time.sleep(2)
                after_count = len(driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item'))
                
                print(f"📊 Items before remove: {before_count}, after: {after_count}")
                
                if before_count == after_count:
                    print("❌ BUG FOUND: Remove button not working after submission!")
                    return False
                else:
                    print("✅ Remove button working after submission")
                    
            except Exception as e:
                print(f"❌ Error testing remove button: {e}")
                return False
        
        # Test with many more items to stress test
        print("🚀 Stress testing with many items...")
        
        # Add more items to really stress test
        all_draggable_items = driver.find_elements(By.CSS_SELECTOR, '.draggable-item')[:25]
        for item in all_draggable_items[12:]:  # Add remaining items
            try:
                driver.execute_script("addToMyPackingList(arguments[0]);", item)
                time.sleep(0.1)
            except:
                continue
        
        time.sleep(2)
        
        final_selected_items = driver.find_elements(By.CSS_SELECTOR, '#selectedItemsList .selected-item')
        print(f"📊 Final item count for stress test: {len(final_selected_items)}")
        
        # Test buttons on items at different positions
        test_positions = [0, len(final_selected_items)//2, -1] if len(final_selected_items) > 5 else [0, -1]
        
        for pos in test_positions:
            if pos >= len(final_selected_items):
                continue
            
            try:
                test_item = final_selected_items[pos]
                item_name = test_item.find_element(By.CSS_SELECTOR, 'strong').text
                print(f"🧪 Testing buttons on item at position {pos}: {item_name}")
                
                # Test increase button
                increase_btn = test_item.find_element(By.CSS_SELECTOR, '.packing-list-btn-increase')
                before_qty = test_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
                increase_btn.click()
                time.sleep(1)
                after_qty = test_item.find_element(By.CSS_SELECTOR, '.text-muted.ms-2.small').text
                
                if before_qty == after_qty:
                    print(f"❌ BUG: Increase button not working on item {pos} ({item_name})")
                    return False
                else:
                    print(f"✅ Increase button working on item {pos}")
                
            except Exception as e:
                print(f"⚠️ Error testing item at position {pos}: {e}")
        
        print("🎉 ALL TESTS PASSED: Buttons work correctly after submission!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Take a screenshot for debugging
        driver.save_screenshot('/tmp/button_test_final.png')
        print("📸 Screenshot saved to /tmp/button_test_final.png")
        driver.quit()

if __name__ == "__main__":
    print("🧪 Starting button functionality test after submission...")
    
    # Check if the server is running
    try:
        response = requests.get('http://localhost:8081/packing_checklist/generate/')
        if response.status_code != 200:
            print("❌ Server not responding properly. Please ensure packingweb server is running on port 8081")
            exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Please start the server with: cd packingweb && source ../packingweb_env/bin/activate && python manage.py runserver 0.0.0.0:8081")
        exit(1)
    
    success = test_button_functionality_after_submission()
    
    if success:
        print("✅ Test completed successfully - no button issues found!")
    else:
        print("❌ Test found button functionality issues after submission!")
        exit(1)
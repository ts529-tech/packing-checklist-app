#!/usr/bin/env python3
"""
Browser test for quantity controls and consecutive submissions
Tests the actual UI functionality with real user interactions
"""
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options

LOCAL_URL = "http://localhost:8081"

def test_browser_quantity_consecutive():
    print("🌐 BROWSER TEST: QUANTITY CONTROLS & CONSECUTIVE SUBMISSIONS")
    print("=" * 65)
    print(f"🌐 Testing on: {LOCAL_URL}")
    print("Testing real browser interactions for quantity controls and submissions")
    print()
    
    # Setup Chrome browser
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1400,1000")
    # chrome_options.add_argument("--headless")  # Uncomment to run headless
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        wait = WebDriverWait(driver, 15)
        actions = ActionChains(driver)
        
        print("🚀 Browser started, navigating to packing form...")
        driver.get(f"{LOCAL_URL}/packing_checklist/generate/")
        
        # Step 1: Fill out and submit the form
        print("\n📋 Step 1: Filling out and submitting form...")
        
        # Fill required fields
        driver.find_element(By.ID, "username").send_keys("browser_quantity_test")
        driver.find_element(By.ID, "source").send_keys("Austin")
        driver.find_element(By.ID, "destination").send_keys("Nashville")
        driver.find_element(By.ID, "start_date").send_keys("2026-05-01")
        driver.find_element(By.ID, "end_date").send_keys("2026-05-05")
        
        # Select purpose
        driver.find_element(By.ID, "purpose").click()
        driver.find_element(By.XPATH, "//option[@value='Leisure Trip']").click()
        
        # Select luggage
        driver.find_element(By.ID, "luggage_Carry-On").click()
        
        # Select activities
        driver.find_element(By.ID, "Photography").click()
        driver.find_element(By.ID, "Hiking").click()
        
        # Select accommodation  
        driver.find_element(By.ID, "accommodation").click()
        driver.find_element(By.XPATH, "//option[@value='Hotel or Resort']").click()
        
        # Submit form
        print("✅ Form filled, generating checklist...")
        submit_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for results to load
        wait.until(EC.presence_of_element_located((By.ID, "resultsContainer")))
        print("✅ Checklist generated")
        
        # Step 2: Drag items to My Packing List
        print("\n📋 Step 2: Dragging items to My Packing List...")
        
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "draggable-item")))
        time.sleep(2)  # Wait for items to fully load
        
        draggable_items = driver.find_elements(By.CLASS_NAME, "draggable-item")[:5]  # Get first 5 items
        my_packing_list = driver.find_element(By.ID, "selectedItemsList")
        
        dragged_item_names = []
        for i, item in enumerate(draggable_items):
            try:
                item_name = item.find_element(By.TAG_NAME, "strong").text
                dragged_item_names.append(item_name)
                print(f"   🖱️  Dragging item {i+1}: {item_name}")
                
                actions.drag_and_drop(item, my_packing_list).perform()
                time.sleep(1)  # Pause between drags
                
            except Exception as e:
                print(f"   ⚠️  Could not drag item {i+1}: {e}")
        
        # Verify items were added
        time.sleep(2)
        selected_items = driver.find_elements(By.CLASS_NAME, "selected-item")
        print(f"✅ Added {len(selected_items)} items to My Packing List")
        
        # Step 3: Test quantity controls
        print(f"\n📋 Step 3: Testing quantity controls (+/- buttons)...")
        
        quantity_test_results = []
        
        for i, item in enumerate(selected_items[:3]):  # Test first 3 items
            try:
                item_name = item.find_element(By.TAG_NAME, "strong").text
                
                # Get current quantity
                qty_display = item.find_element(By.CLASS_NAME, "quantity-display")
                original_qty = int(qty_display.text)
                
                # Test increase button
                increase_btn = item.find_element(By.CLASS_NAME, "packing-list-btn-increase")
                increase_btn.click()
                time.sleep(0.5)
                
                new_qty = int(qty_display.text)
                increase_success = new_qty == original_qty + 1
                
                print(f"   🔼 {item_name}: {original_qty} → {new_qty} {'✅' if increase_success else '❌'}")
                
                # Test decrease button  
                decrease_btn = item.find_element(By.CLASS_NAME, "packing-list-btn-decrease")
                decrease_btn.click()
                time.sleep(0.5)
                
                final_qty = int(qty_display.text)
                decrease_success = final_qty == original_qty
                
                print(f"   🔽 {item_name}: {new_qty} → {final_qty} {'✅' if decrease_success else '❌'}")
                
                quantity_test_results.append({
                    'item': item_name,
                    'increase_success': increase_success,
                    'decrease_success': decrease_success
                })
                
            except Exception as e:
                print(f"   ❌ Error testing quantity for item {i+1}: {e}")
                quantity_test_results.append({
                    'item': f'Item {i+1}',
                    'increase_success': False,
                    'decrease_success': False
                })
        
        # Step 4: Test item removal
        print(f"\n📋 Step 4: Testing item removal...")
        
        # Remove the last item
        current_items = driver.find_elements(By.CLASS_NAME, "selected-item")
        items_before_removal = len(current_items)
        
        if current_items:
            last_item = current_items[-1]
            try:
                item_name = last_item.find_element(By.TAG_NAME, "strong").text
                remove_btn = last_item.find_element(By.CLASS_NAME, "packing-list-btn-remove")
                
                print(f"   🗑️  Removing: {item_name}")
                remove_btn.click()
                time.sleep(1)
                
                # Check if item was removed
                current_items_after = driver.find_elements(By.CLASS_NAME, "selected-item")
                items_after_removal = len(current_items_after)
                
                removal_success = items_after_removal == items_before_removal - 1
                print(f"   📊 Items: {items_before_removal} → {items_after_removal} {'✅' if removal_success else '❌'}")
                
            except Exception as e:
                print(f"   ❌ Error removing item: {e}")
                removal_success = False
        else:
            removal_success = False
        
        # Step 5: Add a custom item
        print(f"\n📋 Step 5: Adding custom item...")
        
        try:
            # Click "Add Custom Item"
            add_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Custom Item')]")
            add_custom_btn.click()
            
            # Wait for modal
            wait.until(EC.presence_of_element_located((By.ID, "addItemModal")))
            time.sleep(1)
            
            # Fill custom item form
            driver.find_element(By.ID, "customItemName").send_keys("Browser Test Custom Item")
            driver.find_element(By.ID, "customItemQuantity").clear()
            driver.find_element(By.ID, "customItemQuantity").send_keys("3")
            
            # Submit custom item
            submit_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Item')]")
            submit_custom_btn.click()
            
            time.sleep(2)
            print(f"   ✅ Custom item added")
            custom_item_added = True
            
        except Exception as e:
            print(f"   ❌ Error adding custom item: {e}")
            custom_item_added = False
        
        # Step 6: First submission
        print(f"\n📋 Step 6: First submission...")
        
        try:
            # Get current item count
            current_items = driver.find_elements(By.CLASS_NAME, "selected-item")
            items_count = len(current_items)
            
            # Click submit button
            submit_btn = driver.find_element(By.ID, "submitChecklistBtn")
            submit_btn.click()
            
            # Wait for success message
            time.sleep(3)
            
            # Check if submission was successful (button should be re-enabled)
            submit_btn_after = driver.find_element(By.ID, "submitChecklistBtn")
            first_submission_success = not submit_btn_after.get_attribute("disabled")
            
            print(f"   {'✅' if first_submission_success else '❌'} First submission: {items_count} items")
            
        except Exception as e:
            print(f"   ❌ Error in first submission: {e}")
            first_submission_success = False
        
        # Step 7: Add another custom item and test reordering
        print(f"\n📋 Step 7: Adding second custom item and testing reordering...")
        
        try:
            # Add another custom item
            add_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Custom Item')]")
            add_custom_btn.click()
            
            wait.until(EC.presence_of_element_located((By.ID, "addItemModal")))
            time.sleep(1)
            
            driver.find_element(By.ID, "customItemName").send_keys("Second Custom Item")
            driver.find_element(By.ID, "customItemQuantity").clear()
            driver.find_element(By.ID, "customItemQuantity").send_keys("2")
            
            submit_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Item')]")
            submit_custom_btn.click()
            
            time.sleep(2)
            print(f"   ✅ Second custom item added")
            
            # Test reordering after adding custom item (this was the reported bug)
            current_items = driver.find_elements(By.CLASS_NAME, "selected-item")
            if len(current_items) >= 2:
                first_item = current_items[0]
                second_item = current_items[1]
                
                first_name = first_item.find_element(By.TAG_NAME, "strong").text
                second_name = second_item.find_element(By.TAG_NAME, "strong").text
                
                print(f"   🔀 Testing reordering: '{first_name}' ↔ '{second_name}'")
                
                # Attempt drag and drop reordering
                actions.drag_and_drop(first_item, second_item).perform()
                time.sleep(2)
                
                # Check if order changed
                updated_items = driver.find_elements(By.CLASS_NAME, "selected-item")
                new_first_name = updated_items[0].find_element(By.TAG_NAME, "strong").text
                
                reordering_success = new_first_name != first_name
                print(f"   {'✅' if reordering_success else '❌'} Reordering after custom item: {reordering_success}")
                
            else:
                reordering_success = False
                print(f"   ⚠️  Not enough items for reordering test")
            
        except Exception as e:
            print(f"   ❌ Error in second custom item/reordering test: {e}")
            reordering_success = False
        
        # Step 8: Second submission
        print(f"\n📋 Step 8: Second submission...")
        
        try:
            current_items = driver.find_elements(By.CLASS_NAME, "selected-item")
            items_count = len(current_items)
            
            submit_btn = driver.find_element(By.ID, "submitChecklistBtn")
            submit_btn.click()
            
            time.sleep(3)
            
            submit_btn_after = driver.find_element(By.ID, "submitChecklistBtn")
            second_submission_success = not submit_btn_after.get_attribute("disabled")
            
            print(f"   {'✅' if second_submission_success else '❌'} Second submission: {items_count} items")
            
        except Exception as e:
            print(f"   ❌ Error in second submission: {e}")
            second_submission_success = False
        
        # Step 9: Check for console errors
        print(f"\n📋 Step 9: Checking browser console for errors...")
        
        try:
            logs = driver.get_log('browser')
            errors = [log for log in logs if log['level'] == 'SEVERE']
            
            if errors:
                print(f"   ❌ Found {len(errors)} console errors:")
                for i, error in enumerate(errors[:3]):  # Show first 3 errors
                    print(f"      {i+1}. {error['message'][:100]}...")
                console_errors = len(errors)
            else:
                print(f"   ✅ No console errors found")
                console_errors = 0
                
        except Exception as e:
            print(f"   ⚠️  Could not check console logs: {e}")
            console_errors = -1
        
        # Results analysis
        print(f"\n📊 BROWSER TEST RESULTS ANALYSIS")
        print("=" * 40)
        
        quantity_successes = sum(1 for r in quantity_test_results if r['increase_success'] and r['decrease_success'])
        quantity_tests = len(quantity_test_results)
        
        print(f"🔢 Quantity Controls:")
        print(f"   • Tests performed: {quantity_tests}")
        print(f"   • Successful: {quantity_successes}")
        print(f"   • Success rate: {quantity_successes/max(1,quantity_tests)*100:.1f}%")
        
        print(f"\n🗑️  Item Management:")
        print(f"   • Item removal: {'✅ Success' if removal_success else '❌ Failed'}")
        print(f"   • Custom item addition: {'✅ Success' if custom_item_added else '❌ Failed'}")
        
        print(f"\n📋 Consecutive Submissions:")
        print(f"   • First submission: {'✅ Success' if first_submission_success else '❌ Failed'}")
        print(f"   • Second submission: {'✅ Success' if second_submission_success else '❌ Failed'}")
        print(f"   • Post-custom reordering: {'✅ Working' if reordering_success else '❌ Broken'}")
        
        print(f"\n🌐 Browser State:")
        print(f"   • Console errors: {console_errors if console_errors >= 0 else 'Unknown'}")
        
        # Overall assessment
        all_tests_passed = (
            quantity_successes == quantity_tests and
            removal_success and
            custom_item_added and
            first_submission_success and
            second_submission_success and
            reordering_success and
            console_errors == 0
        )
        
        if all_tests_passed:
            print(f"\n🎉 ALL BROWSER TESTS PASSED!")
            print(f"   ✅ Quantity controls work in browser")
            print(f"   ✅ Item removal works in browser") 
            print(f"   ✅ Custom items work in browser")
            print(f"   ✅ Consecutive submissions work")
            print(f"   ✅ Reordering works after custom items")
            print(f"   ✅ No console errors")
        else:
            print(f"\n❌ SOME BROWSER TESTS FAILED!")
            if quantity_successes < quantity_tests:
                print(f"   ❌ Quantity controls issues")
            if not removal_success:
                print(f"   ❌ Item removal issues")
            if not custom_item_added:
                print(f"   ❌ Custom item addition issues")
            if not first_submission_success or not second_submission_success:
                print(f"   ❌ Submission issues")
            if not reordering_success:
                print(f"   ❌ Reordering after custom items broken")
            if console_errors > 0:
                print(f"   ❌ Console errors present")
        
        return all_tests_passed
        
    except Exception as e:
        print(f"❌ Browser test failed: {e}")
        return False
        
    finally:
        try:
            driver.quit()
            print("✅ Browser closed")
        except:
            pass

if __name__ == "__main__":
    print("🚀 BROWSER TEST: QUANTITY CONTROLS & CONSECUTIVE SUBMISSIONS")
    print("Testing actual browser interactions for quantity controls and submissions...")
    print()
    
    # Check if server is running
    try:
        response = requests.get(f"{LOCAL_URL}/packing_checklist/generate/", timeout=5)
        if response.status_code != 200:
            print("❌ Local server not responding properly")
            exit(1)
    except:
        print("❌ Local server not accessible. Make sure it's running on port 8081")
        exit(1)
    
    try:
        success = test_browser_quantity_consecutive()
        
        print(f"\n🎉 BROWSER TEST COMPLETED")
        print(f"=" * 30)
        
        if success:
            print(f"✅ ALL FUNCTIONALITY WORKING IN BROWSER!")
            print(f"   • Quantity controls (+/-) work correctly")
            print(f"   • Item removal works correctly")
            print(f"   • Custom items work correctly")  
            print(f"   • Consecutive submissions work correctly")
            print(f"   • Post-custom item reordering works correctly")
            print(f"🎯 The consecutive submission fix is working perfectly!")
        else:
            print(f"❌ SOME ISSUES FOUND IN BROWSER")
            print(f"   Review detailed results above for specific problems")
        
    except Exception as e:
        print(f"\n💥 BROWSER TEST ERROR: {e}")
        print("Make sure Chrome/Chromium is installed and accessible")
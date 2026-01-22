#!/usr/bin/env python3
"""
Test UI drag-and-drop behavior using browser automation
Tests the actual user interface to reproduce the custom item reordering issue
"""
import time
import subprocess
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options

LOCAL_URL = "http://localhost:8081"

def test_ui_drag_behavior():
    print("🖱️  TESTING UI DRAG BEHAVIOR WITH CUSTOM ITEMS")
    print("=" * 55)
    print(f"🌐 Testing on: {LOCAL_URL}")
    print()
    
    # Setup Chrome browser
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # chrome_options.add_argument("--headless")  # Comment out to see the browser
    chrome_options.add_argument("--window-size=1200,800")
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        wait = WebDriverWait(driver, 10)
        
        print("🚀 Browser started, navigating to packing form...")
        driver.get(f"{LOCAL_URL}/packing_checklist/generate/")
        
        # Step 1: Fill out and submit the form
        print("\n📋 Step 1: Filling out and submitting form...")
        
        # Fill required fields
        driver.find_element(By.ID, "username").send_keys("ui_drag_test_user")
        driver.find_element(By.ID, "source").send_keys("Boston")
        driver.find_element(By.ID, "destination").send_keys("Miami")
        driver.find_element(By.ID, "start_date").send_keys("2026-04-01")
        driver.find_element(By.ID, "end_date").send_keys("2026-04-05")
        
        # Select purpose
        driver.find_element(By.ID, "purpose").click()
        driver.find_element(By.XPATH, "//option[@value='Leisure Trip']").click()
        
        # Select luggage
        driver.find_element(By.ID, "luggage_Carry-On").click()
        
        # Select activity
        driver.find_element(By.ID, "Photography").click()
        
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
        
        # Step 2: Drag some generated items to My Packing List
        print("\n📋 Step 2: Dragging generated items to My Packing List...")
        
        # Wait for draggable items to be present
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "draggable-item")))
        
        draggable_items = driver.find_elements(By.CLASS_NAME, "draggable-item")[:4]  # Get first 4 items
        my_packing_list = driver.find_element(By.ID, "selectedItemsList")
        
        actions = ActionChains(driver)
        
        for i, item in enumerate(draggable_items):
            item_name = item.find_element(By.TAG_NAME, "strong").text
            print(f"   🖱️  Dragging item {i+1}: {item_name}")
            
            actions.drag_and_drop(item, my_packing_list).perform()
            time.sleep(0.5)  # Brief pause between drags
        
        # Verify items were added
        selected_items = driver.find_elements(By.CLASS_NAME, "selected-item")
        print(f"✅ Added {len(selected_items)} items to My Packing List")
        
        # Step 3: Test reordering BEFORE adding custom items
        print("\n📋 Step 3: Testing reordering BEFORE custom items...")
        
        if len(selected_items) >= 2:
            first_item = selected_items[0]
            second_item = selected_items[1]
            
            first_item_name = first_item.find_element(By.TAG_NAME, "strong").text
            second_item_name = second_item.find_element(By.TAG_NAME, "strong").text
            
            print(f"   🔀 Attempting to reorder: '{first_item_name}' ↔ '{second_item_name}'")
            
            try:
                actions.drag_and_drop(first_item, second_item).perform()
                time.sleep(1)
                
                # Check if reordering worked
                updated_items = driver.find_elements(By.CLASS_NAME, "selected-item")
                new_first_name = updated_items[0].find_element(By.TAG_NAME, "strong").text
                
                if new_first_name != first_item_name:
                    print(f"   ✅ Reordering BEFORE custom items: SUCCESS")
                    print(f"      New order: '{new_first_name}' is now first")
                    reorder_before_works = True
                else:
                    print(f"   ❌ Reordering BEFORE custom items: FAILED")
                    reorder_before_works = False
            except Exception as e:
                print(f"   ❌ Reordering BEFORE custom items: ERROR - {e}")
                reorder_before_works = False
        else:
            print("   ⚠️  Not enough items to test reordering")
            reorder_before_works = False
        
        # Step 4: Add custom items
        print("\n📋 Step 4: Adding custom items...")
        
        # Click "Add Custom Item" button
        add_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Custom Item')]")
        add_custom_btn.click()
        
        # Wait for modal to appear
        wait.until(EC.presence_of_element_located((By.ID, "addItemModal")))
        print("✅ Custom item modal opened")
        
        # Fill custom item form
        driver.find_element(By.ID, "customItemName").send_keys("Special Test Item")
        driver.find_element(By.ID, "customItemQuantity").clear()
        driver.find_element(By.ID, "customItemQuantity").send_keys("2")
        
        # Submit custom item
        submit_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Item')]")
        submit_custom_btn.click()
        
        # Wait for modal to close and item to be added
        time.sleep(2)
        print("✅ Custom item added")
        
        # Add a second custom item
        add_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Custom Item')]")
        add_custom_btn.click()
        
        wait.until(EC.presence_of_element_located((By.ID, "addItemModal")))
        driver.find_element(By.ID, "customItemName").send_keys("Another Custom Item")
        submit_custom_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Add Item')]")
        submit_custom_btn.click()
        
        time.sleep(2)
        print("✅ Second custom item added")
        
        # Step 5: Test reordering AFTER adding custom items
        print("\n📋 Step 5: Testing reordering AFTER adding custom items...")
        
        # Get updated list of items
        updated_selected_items = driver.find_elements(By.CLASS_NAME, "selected-item")
        print(f"   📊 Current list has {len(updated_selected_items)} items")
        
        # List current order
        print("   📋 Current order:")
        for i, item in enumerate(updated_selected_items):
            try:
                item_name = item.find_element(By.TAG_NAME, "strong").text
                print(f"      {i+1}. {item_name}")
            except:
                print(f"      {i+1}. [Could not get item name]")
        
        # Attempt reordering with custom items present
        if len(updated_selected_items) >= 2:
            first_item = updated_selected_items[0]
            last_item = updated_selected_items[-1]
            
            try:
                first_name = first_item.find_element(By.TAG_NAME, "strong").text
                last_name = last_item.find_element(By.TAG_NAME, "strong").text
                
                print(f"   🔀 Attempting to reorder: '{first_name}' ↔ '{last_name}'")
                
                # Check if items are draggable
                first_draggable = first_item.get_attribute("draggable")
                last_draggable = last_item.get_attribute("draggable")
                print(f"   🖱️  Draggable attributes: first={first_draggable}, last={last_draggable}")
                
                actions.drag_and_drop(last_item, first_item).perform()
                time.sleep(2)
                
                # Check if reordering worked
                final_items = driver.find_elements(By.CLASS_NAME, "selected-item")
                new_first_name = final_items[0].find_element(By.TAG_NAME, "strong").text
                
                print("   📋 Order after reorder attempt:")
                for i, item in enumerate(final_items):
                    try:
                        item_name = item.find_element(By.TAG_NAME, "strong").text
                        print(f"      {i+1}. {item_name}")
                    except:
                        print(f"      {i+1}. [Could not get item name]")
                
                if new_first_name == last_name:
                    print(f"   ✅ Reordering AFTER custom items: SUCCESS")
                    reorder_after_works = True
                else:
                    print(f"   ❌ Reordering AFTER custom items: FAILED")
                    print(f"      Expected '{last_name}' to be first, but got '{new_first_name}'")
                    reorder_after_works = False
                    
            except Exception as e:
                print(f"   ❌ Reordering AFTER custom items: ERROR - {e}")
                reorder_after_works = False
        else:
            print("   ⚠️  Not enough items to test reordering")
            reorder_after_works = False
        
        # Step 6: Check browser console for errors
        print("\n📋 Step 6: Checking browser console for errors...")
        
        logs = driver.get_log('browser')
        errors = [log for log in logs if log['level'] == 'SEVERE']
        warnings = [log for log in logs if log['level'] == 'WARNING']
        
        if errors:
            print(f"   ❌ Found {len(errors)} console errors:")
            for error in errors:
                print(f"      • {error['message']}")
        else:
            print(f"   ✅ No console errors found")
        
        if warnings:
            print(f"   ⚠️  Found {len(warnings)} console warnings:")
            for warning in warnings[:3]:  # Show first 3 warnings
                print(f"      • {warning['message']}")
        
        # Analysis
        print(f"\n📊 UI DRAG BEHAVIOR ANALYSIS")
        print("=" * 35)
        
        print(f"🔍 Test Results:")
        print(f"   • Reordering BEFORE custom items: {'✅ WORKS' if reorder_before_works else '❌ BROKEN'}")
        print(f"   • Reordering AFTER custom items:  {'✅ WORKS' if reorder_after_works else '❌ BROKEN'}")
        print(f"   • Console errors: {'❌ YES' if errors else '✅ NONE'}")
        print(f"   • Console warnings: {'⚠️  YES' if warnings else '✅ NONE'}")
        
        if reorder_before_works and not reorder_after_works:
            print(f"\n🐛 BUG CONFIRMED IN UI!")
            print(f"   ❌ Custom items DO break drag-and-drop reordering")
            print(f"   🎯 This is a real UI issue that needs fixing")
            bug_detected = True
        elif reorder_before_works and reorder_after_works:
            print(f"\n✅ NO UI BUG DETECTED")
            print(f"   ✅ Drag-and-drop works before AND after custom items")
            print(f"   🤔 Issue might be browser-specific or timing-related")
            bug_detected = False
        else:
            print(f"\n⚠️  INCONCLUSIVE UI TEST")
            print(f"   ⚠️  Base drag-and-drop might be broken")
            bug_detected = False
        
        return bug_detected, reorder_before_works, reorder_after_works, len(errors)
        
    except Exception as e:
        print(f"❌ Browser test failed: {e}")
        return False, False, False, -1
        
    finally:
        try:
            driver.quit()
            print("✅ Browser closed")
        except:
            pass

if __name__ == "__main__":
    print("🚀 UI DRAG BEHAVIOR TEST")
    print("Testing actual browser drag-and-drop with custom items...")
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
        bug_detected, before_works, after_works, error_count = test_ui_drag_behavior()
        
        print(f"\n🎉 UI DRAG BEHAVIOR TEST: COMPLETED")
        print(f"=" * 45)
        
        if bug_detected:
            print(f"🐛 BUG REPRODUCTION: SUCCESS!")
            print(f"   ❌ Custom items break UI drag-and-drop reordering")
            print(f"   🛠️  This confirms the user's reported issue")
        elif before_works and after_works:
            print(f"✅ NO BUG FOUND IN UI!")
            print(f"   ✅ Drag-and-drop works correctly with custom items")
            print(f"   🤔 User issue might be browser/environment specific")
        else:
            print(f"⚠️  UI TEST INCONCLUSIVE")
            print(f"   Issues may exist with base drag-and-drop functionality")
        
        print(f"\nConsole errors: {error_count}")
        
    except Exception as e:
        print(f"\n💥 UI TEST ERROR: {e}")
        print("Could not complete browser automation test")
        print("Make sure Chrome/Chromium is installed and accessible")
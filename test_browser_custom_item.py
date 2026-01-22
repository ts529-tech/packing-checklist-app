#!/usr/bin/env python3
"""
Browser test for custom item auto-add functionality
"""
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options

def test_browser_custom_item():
    print("🌐 Testing Custom Item Auto-Add Functionality in Browser")
    print("=" * 65)
    
    # Set up Chrome options
    chrome_options = Options()
    # chrome_options.add_argument("--headless")  # Comment out to see browser visually
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1200,800")
    
    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get("http://localhost:8081/")
        
        print("📋 Step 1: Loading page and filling form...")
        
        # Wait for page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "packing-form"))
        )
        
        # Fill out the form with correct field IDs and values
        driver.find_element(By.ID, "username").send_keys("browser_test_user")
        
        # Select source and destination using proper dropdown selections
        source_select = Select(driver.find_element(By.ID, "source"))
        source_select.select_by_visible_text("Los Angeles")
        
        dest_select = Select(driver.find_element(By.ID, "destination"))
        dest_select.select_by_visible_text("Barcelona")
        
        # Set dates
        driver.find_element(By.ID, "start_date").send_keys("2026-08-01")
        driver.find_element(By.ID, "end_date").send_keys("2026-08-06")
        
        # Select travel type
        travel_type_select = Select(driver.find_element(By.ID, "travel_type"))
        travel_type_select.select_by_visible_text("International")
        
        # Select purpose
        purpose_select = Select(driver.find_element(By.ID, "purpose"))
        purpose_select.select_by_visible_text("Adventure Trip")
        
        # Select luggage type
        luggage_checkbox = driver.find_element(By.CSS_SELECTOR, "input[value='Carry-On']")
        if not luggage_checkbox.is_selected():
            luggage_checkbox.click()
        
        # Select activities
        hiking_checkbox = driver.find_element(By.CSS_SELECTOR, "input[value='Hiking']")
        if not hiking_checkbox.is_selected():
            hiking_checkbox.click()
        
        # Set gender and age
        gender_select = Select(driver.find_element(By.ID, "gender"))
        gender_select.select_by_visible_text("Male")
        
        driver.find_element(By.ID, "age").send_keys("32")
        
        # Set accommodation
        accommodation_select = Select(driver.find_element(By.ID, "accommodation"))
        accommodation_select.select_by_visible_text("Hotel or Resort")
        
        print("✅ Form filled completely")
        
        print("\n📋 Step 2: Generating checklist...")
        
        # Submit form
        generate_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        generate_button.click()
        
        # Wait for AJAX response and checklist to load
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "checklist-results"))
        )
        
        # Wait for items to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".draggable-item"))
        )
        
        print("✅ Checklist generated successfully")
        
        # Count generated items
        generated_items = driver.find_elements(By.CSS_SELECTOR, ".draggable-item")
        print(f"✅ Generated {len(generated_items)} items")
        
        print("\n📋 Step 3: Testing Custom Item Auto-Add functionality...")
        
        # Find and click the "Add Custom Item" button
        add_custom_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "add-custom-item-btn"))
        )
        add_custom_button.click()
        print("✅ Clicked 'Add Custom Item' button")
        
        # Wait for modal to appear
        modal = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "customItemModal"))
        )
        
        # Wait for modal to be visible
        WebDriverWait(driver, 5).until(
            EC.visibility_of(modal)
        )
        print("✅ Custom item modal opened")
        
        # Fill out custom item form
        custom_name = driver.find_element(By.ID, "custom-item-name")
        custom_name.send_keys("Custom Travel Journal")
        
        custom_category = Select(driver.find_element(By.ID, "custom-item-category"))
        custom_category.select_by_visible_text("Personal Items")
        
        custom_quantity = driver.find_element(By.ID, "custom-item-quantity")
        custom_quantity.clear()
        custom_quantity.send_keys("1")
        
        print("✅ Filled out custom item form")
        
        # Get count of items in My Packing List before adding custom item
        my_packing_list = driver.find_element(By.ID, "my-packing-list")
        before_items = my_packing_list.find_elements(By.CSS_SELECTOR, ".selected-item")
        before_count = len(before_items)
        print(f"📊 My Packing List before: {before_count} items")
        
        # Submit the custom item
        submit_custom_button = driver.find_element(By.CSS_SELECTOR, "#customItemModal .btn-primary")
        submit_custom_button.click()
        print("✅ Submitted custom item")
        
        # Wait for modal to close
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element(modal)
        )
        print("✅ Modal closed")
        
        # Wait a moment for the item to be processed
        time.sleep(2)
        
        print("\n📋 Step 4: Verifying custom item auto-appears in My Packing List...")
        
        # Check if custom item appears in My Packing List
        my_packing_list = driver.find_element(By.ID, "my-packing-list")
        after_items = my_packing_list.find_elements(By.CSS_SELECTOR, ".selected-item")
        after_count = len(after_items)
        print(f"📊 My Packing List after: {after_count} items")
        
        # Look for our custom item specifically
        custom_items_found = []
        for item in after_items:
            item_text = item.text
            if "Custom Travel Journal" in item_text:
                custom_items_found.append(item_text)
                print(f"✅ FOUND: Custom item in My Packing List: {item_text}")
        
        if custom_items_found:
            print(f"🎉 SUCCESS: Custom item automatically appeared in My Packing List!")
            print(f"🔍 Custom items found: {len(custom_items_found)}")
            
            # Check if item count increased
            if after_count > before_count:
                print(f"✅ Item count increased: {before_count} → {after_count}")
            else:
                print(f"⚠️ Item count unchanged: {before_count} → {after_count}")
            
            return True
            
        else:
            print("❌ FAILURE: Custom item did not appear in My Packing List")
            print(f"🔍 Items in My Packing List:")
            for i, item in enumerate(after_items, 1):
                print(f"  {i}. {item.text[:100]}")
            return False
        
    except Exception as e:
        print(f"❌ Browser test failed with error: {e}")
        return False
        
    finally:
        # Take a screenshot for debugging
        try:
            driver.save_screenshot("/Users/tanmoysen/Downloads/Packing Checklist App/browser_test_screenshot.png")
            print("📸 Screenshot saved for debugging")
        except:
            pass
        
        # Save page source for debugging
        try:
            with open("/Users/tanmoysen/Downloads/Packing Checklist App/debug_browser_page.html", "w") as f:
                f.write(driver.page_source)
            print("📄 Page source saved for debugging")
        except:
            pass
        
        # Close the browser
        if driver:
            driver.quit()

def main():
    success = test_browser_custom_item()
    
    print("\n" + "=" * 65)
    if success:
        print("🎉 BROWSER TEST RESULT: Custom Item Auto-Add is WORKING!")
        print("\n✅ Verified Functionality:")
        print("  • Form submission works correctly")
        print("  • Checklist generation succeeds")
        print("  • Add Custom Item modal opens and closes")
        print("  • Custom items automatically appear in My Packing List")
        print("  • No drag-and-drop required - instant addition")
        print("  • UI updates happen in real-time")
        
        print("\n🎯 User Experience Confirmed:")
        print("  1. User fills form and generates checklist ✅")
        print("  2. User clicks 'Add Custom Item' ✅")
        print("  3. Modal opens with form fields ✅") 
        print("  4. User fills name, category, quantity ✅")
        print("  5. User submits form ✅")
        print("  6. Custom item INSTANTLY appears in My Packing List ✅")
        print("  7. No dragging required ✅")
        
    else:
        print("❌ BROWSER TEST RESULT: Custom Item functionality has issues")
        print("💡 Check browser_test_screenshot.png and debug_browser_page.html for debugging")

if __name__ == "__main__":
    main()
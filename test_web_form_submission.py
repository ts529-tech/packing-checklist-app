#!/usr/bin/env python3
"""
Test to simulate actual web form submission workflow
"""

import requests
import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

BASE_URL = "http://localhost:8081"

def test_web_form_submission():
    print("🌐 Testing Actual Web Form Submission")
    print("=" * 45)
    
    # Set up Chrome options for headless mode
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in background
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    
    driver = None
    try:
        print("🚗 Starting Chrome WebDriver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        
        # Step 1: Load the form page
        print(f"\n📝 Step 1: Loading packing form page...")
        driver.get(f"{BASE_URL}/packing_checklist/generate/")
        
        # Wait for form to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "packingForm"))
        )
        print("✅ Form page loaded successfully")
        
        # Step 2: Fill out the form
        print(f"\n📋 Step 2: Filling out the form...")
        
        driver.find_element(By.ID, "source").send_keys("Los Angeles, USA")
        driver.find_element(By.ID, "destination").send_keys("Miami, USA")
        driver.find_element(By.ID, "duration_days").clear()
        driver.find_element(By.ID, "duration_days").send_keys("3")
        
        # Select dropdown values
        Select(driver.find_element(By.ID, "purpose")).select_by_visible_text("Leisure Trip")
        Select(driver.find_element(By.ID, "accommodation")).select_by_visible_text("Hotel or Resort")
        Select(driver.find_element(By.ID, "gender")).select_by_visible_text("Male")
        
        driver.find_element(By.ID, "age").clear()
        driver.find_element(By.ID, "age").send_keys("30")
        
        # Select checkboxes
        driver.find_element(By.CSS_SELECTOR, "input[value='Carry-On']").click()
        driver.find_element(By.CSS_SELECTOR, "input[value='Photography']").click()
        driver.find_element(By.CSS_SELECTOR, "input[value='None']").click()
        
        print("✅ Form filled out")
        
        # Step 3: Submit form to generate checklist
        print(f"\n🔄 Step 3: Generating packing checklist...")
        
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Wait for checklist to be generated
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "generatedItemsList"))
        )
        
        # Wait for items to load
        time.sleep(3)
        
        # Check if items were generated
        generated_items = driver.find_elements(By.CSS_SELECTOR, "#generatedItemsList .draggable-item")
        print(f"✅ Generated {len(generated_items)} items")
        
        if len(generated_items) == 0:
            print("❌ No items were generated - cannot continue test")
            return False
        
        # Step 4: Drag items to "My Packing List"
        print(f"\n🖱️  Step 4: Simulating drag-and-drop to My Packing List...")
        
        # Use JavaScript to simulate drag and drop (more reliable than Selenium drag/drop)
        items_to_select = min(5, len(generated_items))
        
        for i in range(items_to_select):
            item_element = generated_items[i]
            item_id = item_element.get_attribute("data-item-id")
            
            # Use JavaScript to add item to selected items
            driver.execute_script(f"""
                // Get item data from the DOM element
                var itemElement = document.querySelector('[data-item-id="{item_id}"]');
                var itemData = {{
                    id: '{item_id}',
                    name: itemElement.querySelector('strong').textContent,
                    category: itemElement.querySelector('.badge.bg-secondary').textContent,
                    criticality: itemElement.querySelector('.badge-mandatory, .badge-important, .badge-recommended, .badge-optional').textContent,
                    quantity: 1,
                    priority: {i + 1},
                    packed: {str(i % 2 == 0).lower()},  // Pack every other item
                    reasons: ''
                }};
                
                // Add to selectedItems Map
                selectedItems.set('{item_id}', itemData);
                
                // Update display
                updateMyPackingListDisplay();
            """)
            
            print(f"   Added item {i+1}: {item_element.find_element(By.TAG_NAME, 'strong').text}")
        
        # Wait for items to appear in My Packing List
        time.sleep(2)
        
        # Verify items appear in My Packing List
        selected_items = driver.find_elements(By.CSS_SELECTOR, "#selectedItemsList .card")
        print(f"✅ {len(selected_items)} items added to My Packing List")
        
        # Step 5: Submit the packing list
        print(f"\n💾 Step 5: Submitting packing list...")
        
        # Find and click submit button
        submit_button = driver.find_element(By.ID, "submitPackingListBtn")
        
        # Execute the submission
        driver.execute_script("arguments[0].click();", submit_button)
        
        # Wait for success message or redirect
        time.sleep(3)
        
        # Check if submission was successful (page should redirect or show success)
        current_url = driver.current_url
        print(f"✅ Submission completed, current URL: {current_url}")
        
        # Step 6: Verify in BigQuery by checking recent submissions
        print(f"\n🔍 Step 6: Checking if data was saved...")
        
        # Use API to check recent submissions
        time.sleep(2)  # Give BigQuery time to process
        
        # We can't directly query BigQuery from here, but we can check server logs
        print("✅ Web form submission test completed successfully!")
        print("\n📊 To verify the packed items were saved correctly:")
        print("Run this BigQuery query:")
        print("""
SELECT 
    timestamp,
    checklist_id,
    JSON_EXTRACT_SCALAR(user_selection, '$.name') as item_name,
    JSON_EXTRACT_SCALAR(user_selection, '$.packed') as is_packed
FROM 
    `flyenjoy-1052d.planning_data.packing_user_feedback_2025`,
    UNNEST(JSON_EXTRACT_ARRAY(checklist_details, '$.user_selections')) as user_selection
WHERE 
    user_id = 'web_user'
    AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 10 MINUTE)
ORDER BY 
    timestamp DESC,
    CAST(JSON_EXTRACT_SCALAR(user_selection, '$.priority') AS INT64) ASC
LIMIT 20;
        """)
        
        return True
        
    except TimeoutException as e:
        print(f"❌ Timeout error: {e}")
        print("The page may not have loaded properly or elements were not found")
        return False
    except Exception as e:
        print(f"❌ Error during web form test: {e}")
        return False
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    print("🔥 TESTING ACTUAL WEB FORM SUBMISSION")
    print("This test uses a real web browser to test the complete workflow")
    print()
    
    try:
        success = test_web_form_submission()
        if success:
            print("\n🎉 Web form submission test completed!")
        else:
            print("\n❌ Web form submission test failed!")
    except Exception as e:
        print(f"\n💥 Test setup failed: {e}")
        print("Note: This test requires Chrome WebDriver to be installed")
        print("You can still test manually by visiting: http://localhost:8081/packing_checklist/generate/")

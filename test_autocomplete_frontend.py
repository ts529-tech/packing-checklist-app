#!/usr/bin/env python3
"""
Test the frontend autocomplete by checking the form page loads correctly
"""

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://localhost:8081"

def test_form_page_loads():
    """Test that the form page loads with autocomplete elements"""
    print("🌐 FRONTEND AUTOCOMPLETE TEST")
    print("=" * 40)
    
    try:
        response = requests.get(f"{BASE_URL}/packing_checklist/generate/", timeout=10)
        
        if response.status_code == 200:
            print("✅ Form page loaded successfully")
            
            # Parse HTML to check for autocomplete elements
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Check for source field with autocomplete wrapper
            source_wrapper = soup.find('div', class_='autocomplete-wrapper')
            source_input = soup.find('input', {'id': 'source'})
            source_dropdown = soup.find('div', {'id': 'sourceAutocomplete'})
            
            if source_wrapper and source_input and source_dropdown:
                print("✅ Source field autocomplete elements found")
                print(f"   - Autocomplete wrapper: ✅")
                print(f"   - Source input field: ✅")
                print(f"   - Source dropdown div: ✅")
            else:
                print("❌ Source field autocomplete elements missing")
                print(f"   - Autocomplete wrapper: {'✅' if source_wrapper else '❌'}")
                print(f"   - Source input: {'✅' if source_input else '❌'}")
                print(f"   - Source dropdown: {'✅' if source_dropdown else '❌'}")
            
            # Check for destination field with autocomplete wrapper
            dest_wrapper = soup.find_all('div', class_='autocomplete-wrapper')[1] if len(soup.find_all('div', class_='autocomplete-wrapper')) > 1 else None
            dest_input = soup.find('input', {'id': 'destination'})
            dest_dropdown = soup.find('div', {'id': 'destinationAutocomplete'})
            
            if dest_wrapper and dest_input and dest_dropdown:
                print("✅ Destination field autocomplete elements found")
                print(f"   - Autocomplete wrapper: ✅")
                print(f"   - Destination input field: ✅") 
                print(f"   - Destination dropdown div: ✅")
            else:
                print("❌ Destination field autocomplete elements missing")
                print(f"   - Autocomplete wrapper: {'✅' if dest_wrapper else '❌'}")
                print(f"   - Destination input: {'✅' if dest_input else '❌'}")
                print(f"   - Destination dropdown: {'✅' if dest_dropdown else '❌'}")
            
            # Check for JavaScript setup function
            page_content = response.text
            if 'setupAutocomplete()' in page_content:
                print("✅ JavaScript setupAutocomplete() function call found")
            else:
                print("❌ JavaScript setupAutocomplete() function call missing")
            
            # Check for autocomplete CSS styles
            if 'autocomplete-dropdown' in page_content:
                print("✅ Autocomplete CSS styles found")
            else:
                print("❌ Autocomplete CSS styles missing")
            
            # Check for destinations endpoint reference
            if '/packing_checklist/destinations/' in page_content:
                print("✅ Destinations API endpoint reference found")
            else:
                print("❌ Destinations API endpoint reference missing")
                
            return True
            
        else:
            print(f"❌ Form page failed to load: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error loading form page: {e}")
        return False

def test_autocomplete_javascript_functions():
    """Test that JavaScript autocomplete functions are present"""
    print(f"\n⚡ JAVASCRIPT FUNCTION TEST")
    print("=" * 35)
    
    try:
        response = requests.get(f"{BASE_URL}/packing_checklist/generate/", timeout=10)
        
        if response.status_code == 200:
            page_content = response.text
            
            js_functions = [
                'setupAutocomplete',
                'setupFieldAutocomplete',
                'fetchDestinations',
                'displayDestinations', 
                'selectDestination',
                'showDropdown',
                'hideDropdown'
            ]
            
            missing_functions = []
            
            for func in js_functions:
                if f'function {func}(' in page_content:
                    print(f"✅ {func}() function found")
                else:
                    print(f"❌ {func}() function missing")
                    missing_functions.append(func)
            
            if not missing_functions:
                print(f"\n✅ All JavaScript functions present")
                return True
            else:
                print(f"\n❌ Missing JavaScript functions: {missing_functions}")
                return False
                
        else:
            print(f"❌ Could not load page to check JavaScript")
            return False
            
    except Exception as e:
        print(f"❌ Error checking JavaScript: {e}")
        return False

def main():
    """Run frontend autocomplete tests"""
    print("🧪 FRONTEND AUTOCOMPLETE TEST SUITE")
    print("=" * 50)
    
    try:
        # Test form page loads with autocomplete elements
        frontend_success = test_form_page_loads()
        
        # Test JavaScript functions
        js_success = test_autocomplete_javascript_functions()
        
        print(f"\n🎯 FRONTEND AUTOCOMPLETE TEST SUMMARY:")
        print(f"{'✅' if frontend_success else '❌'} HTML elements test")
        print(f"{'✅' if js_success else '❌'} JavaScript functions test")
        
        overall_success = frontend_success and js_success
        
        if overall_success:
            print(f"\n🎊 ALL FRONTEND AUTOCOMPLETE TESTS PASSED!")
            print(f"📝 Next steps:")
            print(f"   1. Open browser to: {BASE_URL}/packing_checklist/generate/")
            print(f"   2. Start typing in Source or Destination fields")
            print(f"   3. Verify dropdown appears with suggestions")
            print(f"   4. Test keyboard navigation (arrow keys, enter, escape)")
            print(f"   5. Test clicking on suggestions")
        else:
            print(f"\n❌ Some frontend tests failed")
        
        return overall_success
        
    except Exception as e:
        print(f"❌ Frontend test suite failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
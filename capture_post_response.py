#!/usr/bin/env python3
"""
Capture the POST response after form submission
"""
import requests
from bs4 import BeautifulSoup

def capture_post_response():
    session = requests.Session()
    
    # Get initial page
    print("Getting initial page...")
    response = session.get('http://localhost:8081/')
    soup = BeautifulSoup(response.content, 'html.parser')
    csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})['value']
    
    # Submit form and capture response
    print("Submitting form...")
    form_data = {
        'csrfmiddlewaretoken': csrf_token,
        'travel_type': 'International',
        'destination': 'Tokyo',
        'duration_days': 5,
        'purpose': 'Leisure Trip',
        'luggage_types': ['Carry-On'],
        'activities': ['Photography'],
        'special_needs': []
    }
    
    post_response = session.post('http://localhost:8081/packing_checklist/generate/', data=form_data)
    
    # Save the response
    with open('post_response.html', 'w', encoding='utf-8') as f:
        f.write(post_response.text)
    
    print(f"POST response saved to post_response.html")
    print(f"Response length: {len(post_response.text)} chars")
    
    # Count custom item references
    content = post_response.text
    custom_form_count = content.count('customItemForm')
    custom_item_count = content.count('Add Custom Item')
    add_custom_count = content.count('addCustomItem')
    
    print(f"customItemForm count: {custom_form_count}")
    print(f"'Add Custom Item' count: {custom_item_count}")
    print(f"addCustomItem count: {add_custom_count}")
    
    return post_response

if __name__ == "__main__":
    capture_post_response()
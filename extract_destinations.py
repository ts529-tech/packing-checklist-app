#!/usr/bin/env python3
"""
Extract destinations from the new AI engine for autocomplete functionality
"""

import json
from pathlib import Path

def extract_destinations():
    """Extract all destinations from the new AI engine"""
    destinations_file = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "contexts" / "destinations.json"
    
    with open(destinations_file, 'r') as f:
        data = json.load(f)
    
    destinations = []
    countries = set()
    
    for dest_name, dest_info in data['destinations'].items():
        city = dest_info.get('city', dest_name)
        region = dest_info.get('region', '')
        country = dest_info.get('country', '')
        
        # Create display string
        if region and region != country:
            display_name = f"{city}, {region}, {country}"
        else:
            display_name = f"{city}, {country}"
        
        destinations.append({
            'city': city,
            'region': region,
            'country': country,
            'display_name': display_name,
            'search_terms': f"{city} {region} {country}".lower()
        })
        
        countries.add(country)
    
    # Sort destinations
    destinations.sort(key=lambda x: x['display_name'])
    countries = sorted(list(countries))
    
    print(f"📍 Extracted {len(destinations)} destinations from {len(countries)} countries")
    
    # Show sample
    print(f"\n🌍 Sample destinations:")
    for dest in destinations[:10]:
        print(f"   • {dest['display_name']}")
    
    print(f"\n🌍 Countries available:")
    for country in countries[:10]:
        print(f"   • {country}")
    if len(countries) > 10:
        print(f"   ... and {len(countries) - 10} more")
    
    return destinations, countries

def save_destinations_for_web():
    """Save destinations in format suitable for web autocomplete"""
    destinations, countries = extract_destinations()
    
    # Save to web app
    web_data = {
        'destinations': destinations,
        'countries': countries,
        'count': len(destinations),
        'updated': '2026-01-12'
    }
    
    output_file = Path(__file__).parent / "packingweb" / "packing_checklist" / "data" / "destinations_autocomplete.json"
    
    # Create directory if it doesn't exist
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(web_data, f, indent=2)
    
    print(f"\n💾 Saved autocomplete data to: {output_file}")
    
    return web_data

if __name__ == "__main__":
    save_destinations_for_web()
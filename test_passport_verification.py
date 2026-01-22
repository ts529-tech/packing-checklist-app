#!/usr/bin/env python3
"""
Passport Generation Verification Test
Check if passport is generated for international travel in both direct engine and web app
"""

import sys
import requests
import json
from pathlib import Path

# Add the new AI engine to path for direct testing
sys.path.insert(0, str(Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "src"))

from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

BASE_URL = "http://localhost:8085"

def test_direct_engine_passport():
    """Test passport generation in direct engine"""
    print("🔧 Testing Direct AI Engine - Passport Generation")
    print("-" * 60)
    
    # Load the engine
    catalog_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    task_catalog_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(task_catalog_path)
    
    rules_dir = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "rules"
    compiler = RuleCompiler(task_catalog=task_catalog)
    rules = compiler.load_rules_from_catalogs(str(rules_dir))
    
    engine = SymbolicEngine(catalog, rules)
    
    # Test international context (should generate passport)
    international_context = {
        "origin": "New York",
        "destination": "Tokyo",
        "travel_date": "2026-03-15",
        "duration_days": 7,
        "luggage": "Carry-On",
        "purpose": "Business Trip",
        "activities": ["Business Events"],
        "gender": "Male",
        "age": 35,
        "accommodation": "Hotel or Resort"
    }
    
    print(f"🌍 Testing International Travel:")
    print(f"   Route: {international_context['origin']} → {international_context['destination']}")
    print(f"   Duration: {international_context['duration_days']} days")
    
    try:
        output = engine.infer(international_context)
        
        # Look for passport-related items
        passport_items = []
        visa_items = []
        document_items = []
        
        for item_id, candidate in output.items.items():
            item_name = catalog.get(item_id).name if catalog.get(item_id) else item_id
            
            if 'passport' in item_name.lower() or 'DOC-PASSPORT' in item_id:
                passport_items.append({
                    'id': item_id,
                    'name': item_name,
                    'criticality': candidate.criticality,
                    'reasons': candidate.reasons
                })
            
            if 'visa' in item_name.lower() or 'DOC-VISA' in item_id:
                visa_items.append({
                    'id': item_id,
                    'name': item_name,
                    'criticality': candidate.criticality,
                    'reasons': candidate.reasons
                })
            
            if item_id.startswith('DOC-'):
                document_items.append({
                    'id': item_id,
                    'name': item_name,
                    'criticality': candidate.criticality
                })
        
        print(f"\n📋 Generated {len(output.items)} total items")
        print(f"📄 Document items found: {len(document_items)}")
        
        print(f"\n🛂 PASSPORT Items:")
        if passport_items:
            for item in passport_items:
                print(f"   ✅ {item['id']}: {item['name']} ({item['criticality']})")
                for reason in item['reasons']:
                    print(f"      → {reason}")
        else:
            print(f"   ❌ NO PASSPORT ITEMS FOUND")
        
        print(f"\n🛂 VISA Items:")
        if visa_items:
            for item in visa_items:
                print(f"   ✅ {item['id']}: {item['name']} ({item['criticality']})")
                for reason in item['reasons']:
                    print(f"      → {reason}")
        else:
            print(f"   ❌ NO VISA ITEMS FOUND")
        
        print(f"\n📄 ALL Document Items:")
        for item in document_items:
            print(f"   • {item['id']}: {item['name']} ({item['criticality']})")
        
        return len(passport_items) > 0, len(visa_items) > 0, document_items
        
    except Exception as e:
        print(f"❌ Direct engine test failed: {e}")
        return False, False, []

def test_web_app_passport():
    """Test passport generation in web app"""
    print(f"\n🌐 Testing Web App - Passport Generation")
    print("-" * 60)
    
    # Test international travel request
    test_data = {
        "travel_type": "International",
        "destination": "Tokyo",
        "duration_days": 7,
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Business Events"],
        "special_needs": "None",
        "accommodation": "Hotel or Resort",
        "gender": "Male",
        "age": 35,
        "user_id": "passport_verification_test"
    }
    
    print(f"🌍 Testing International Web Request:")
    print(f"   Destination: {test_data['destination']}")
    print(f"   Type: {test_data['travel_type']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/packing_checklist/generate/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=20
        )
        
        if response.status_code != 200:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return False, False, []
        
        result = response.json()
        if not result.get('success'):
            print(f"❌ Generation failed: {result.get('message')}")
            return False, False, []
        
        checklist = result.get('checklist', {})
        items = checklist.get('items', [])
        
        # Look for passport and visa items
        passport_items = []
        visa_items = []
        document_items = []
        
        for item in items:
            item_id = item.get('item_id', '')
            item_name = item.get('name', '')
            
            if 'passport' in item_name.lower() or 'DOC-PASSPORT' in item_id:
                passport_items.append(item)
            
            if 'visa' in item_name.lower() or 'DOC-VISA' in item_id:
                visa_items.append(item)
            
            if item.get('category') == 'DOC':
                document_items.append(item)
        
        print(f"\n📋 Generated {len(items)} total items")
        print(f"📄 Document items found: {len(document_items)}")
        
        print(f"\n🛂 PASSPORT Items in Web App:")
        if passport_items:
            for item in passport_items:
                print(f"   ✅ {item['item_id']}: {item['name']} ({item['criticality']})")
                reasons = item.get('reasons', [])
                if isinstance(reasons, list):
                    for reason in reasons:
                        print(f"      → {reason}")
                else:
                    print(f"      → {reasons}")
        else:
            print(f"   ❌ NO PASSPORT ITEMS FOUND")
        
        print(f"\n🛂 VISA Items in Web App:")
        if visa_items:
            for item in visa_items:
                print(f"   ✅ {item['item_id']}: {item['name']} ({item['criticality']})")
                reasons = item.get('reasons', [])
                if isinstance(reasons, list):
                    for reason in reasons:
                        print(f"      → {reason}")
                else:
                    print(f"      → {reasons}")
        else:
            print(f"   ❌ NO VISA ITEMS FOUND")
        
        print(f"\n📄 ALL Document Items in Web App:")
        for item in document_items:
            print(f"   • {item['item_id']}: {item['name']} ({item['criticality']})")
        
        return len(passport_items) > 0, len(visa_items) > 0, items
        
    except Exception as e:
        print(f"❌ Web app test failed: {e}")
        return False, False, []

def test_domestic_vs_international():
    """Test domestic vs international to confirm passport logic"""
    print(f"\n🏠 Testing Domestic vs International Comparison")
    print("-" * 60)
    
    # Test domestic travel (should NOT have passport)
    domestic_data = {
        "travel_type": "Domestic",
        "destination": "Los Angeles",
        "duration_days": 5,
        "purpose": "Leisure Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Photography"],
        "user_id": "domestic_test"
    }
    
    print("🏠 Testing Domestic Travel (should NOT have passport):")
    
    try:
        response = requests.post(
            f"{BASE_URL}/packing_checklist/generate/",
            json=domestic_data,
            headers={'Content-Type': 'application/json'},
            timeout=20
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                items = result.get('checklist', {}).get('items', [])
                domestic_passport_items = [i for i in items if 'passport' in i.get('name', '').lower()]
                domestic_doc_count = len([i for i in items if i.get('category') == 'DOC'])
                
                print(f"   📋 Total items: {len(items)}")
                print(f"   📄 Document items: {domestic_doc_count}")
                print(f"   🛂 Passport items: {len(domestic_passport_items)}")
                
                if domestic_passport_items:
                    print("   ⚠️ WARNING: Passport found in domestic travel!")
                    for item in domestic_passport_items:
                        print(f"      • {item['name']}")
                else:
                    print("   ✅ Correctly NO passport for domestic travel")
                    
                return len(domestic_passport_items) == 0
            else:
                print("   ❌ Domestic generation failed")
                return False
        else:
            print(f"   ❌ Domestic HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Domestic test failed: {e}")
        return False

def run_passport_verification():
    """Run complete passport verification"""
    print("🛂 PASSPORT GENERATION VERIFICATION")
    print("=" * 70)
    print("Checking if passport is properly generated for international travel")
    print()
    
    # Test direct engine
    direct_passport, direct_visa, direct_docs = test_direct_engine_passport()
    
    # Test web app
    web_passport, web_visa, web_docs = test_web_app_passport()
    
    # Test domestic vs international
    domestic_correct = test_domestic_vs_international()
    
    # Summary
    print(f"\n📊 PASSPORT VERIFICATION RESULTS")
    print("=" * 70)
    print(f"🔧 Direct Engine:")
    print(f"   Passport Generated: {'✅ YES' if direct_passport else '❌ NO'}")
    print(f"   Visa Generated: {'✅ YES' if direct_visa else '❌ NO'}")
    
    print(f"\n🌐 Web Application:")
    print(f"   Passport Generated: {'✅ YES' if web_passport else '❌ NO'}")
    print(f"   Visa Generated: {'✅ YES' if web_visa else '❌ NO'}")
    
    print(f"\n🏠 Domestic Logic:")
    print(f"   Correctly NO passport: {'✅ YES' if domestic_correct else '❌ NO'}")
    
    overall_success = direct_passport and web_passport and domestic_correct
    
    print(f"\n🎯 OVERALL ASSESSMENT:")
    if overall_success:
        print(f"   🎊 PASSPORT LOGIC WORKING CORRECTLY!")
        print(f"   ✅ International travel generates passport")
        print(f"   ✅ Domestic travel does not generate passport")
        print(f"   ✅ Both direct engine and web app consistent")
    else:
        print(f"   ❌ PASSPORT LOGIC ISSUES DETECTED!")
        if not direct_passport:
            print(f"   • Direct engine not generating passport for international")
        if not web_passport:
            print(f"   • Web app not generating passport for international")
        if not domestic_correct:
            print(f"   • Domestic travel incorrectly generating passport")
    
    return overall_success

if __name__ == "__main__":
    success = run_passport_verification()
    exit(0 if success else 1)
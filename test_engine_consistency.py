#!/usr/bin/env python3
"""
Comprehensive test to verify consistency between direct engine usage and form-based API
"""

import sys
import json
import requests
from pathlib import Path
from datetime import datetime

# Add the new AI engine to path for direct testing
sys.path.insert(0, str(Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "src"))

from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

def test_direct_engine(test_context):
    """Test the AI engine directly"""
    print("🔧 Testing Direct AI Engine...")
    
    # Load engine components
    catalog_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    task_catalog_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(task_catalog_path)
    
    rules_dir = Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "data" / "rules"
    compiler = RuleCompiler(task_catalog=task_catalog)
    rules = compiler.load_rules_from_catalogs(str(rules_dir))
    
    # Create engine
    engine = SymbolicEngine(catalog, rules)
    
    # Generate checklist
    output = engine.infer(test_context)
    
    return {
        'total_items': len(output.items),
        'total_tasks': len(output.tasks),
        'items': {item_id: {
            'name': catalog.get(item_id).name if catalog.get(item_id) else item_id,
            'category': candidate.item_id.split('-')[0] if '-' in candidate.item_id else 'UNK',
            'criticality': candidate.criticality,
            'confidence': candidate.confidence,
            'reasons': candidate.reasons
        } for item_id, candidate in output.items.items()},
        'mandatory_items': [item_id for item_id, candidate in output.items.items() if candidate.criticality == 'mandatory'],
        'rule_activations': len(output.rule_activations),
        'raw_output': output
    }

def test_form_api(test_data):
    """Test the form-based API"""
    print("🌐 Testing Form API...")
    
    try:
        response = requests.post(
            "http://localhost:8081/packing_checklist/generate/",
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        
        if not result.get('success'):
            raise Exception(f"API returned failure: {result.get('message')}")
            
        checklist = result.get('checklist', {})
        items = checklist.get('items', [])
        
        return {
            'total_items': len(items),
            'total_tasks': len(checklist.get('tasks', [])),
            'items': {item['item_id']: {
                'name': item['name'],
                'category': item['category'],
                'criticality': item['criticality'],
                'confidence': item['confidence'],
                'reasons': item['reasons']
            } for item in items},
            'mandatory_items': [item['item_id'] for item in items if item['criticality'] == 'mandatory'],
            'checklist_id': checklist.get('checklist_id'),
            'raw_response': result
        }
        
    except requests.RequestException as e:
        print(f"❌ API Request failed: {e}")
        return None

def compare_outputs(direct_result, api_result):
    """Compare outputs from direct engine vs API"""
    print("\n📊 Comparing Outputs...")
    
    comparison = {
        'items_match': True,
        'mandatory_items_match': True,
        'differences': [],
        'summary': {}
    }
    
    # Compare total counts
    comparison['summary'] = {
        'direct_total_items': direct_result['total_items'],
        'api_total_items': api_result['total_items'],
        'direct_total_tasks': direct_result['total_tasks'],
        'api_total_tasks': api_result['total_tasks'],
        'direct_rule_activations': direct_result['rule_activations']
    }
    
    # Compare mandatory items
    direct_mandatory = set(direct_result['mandatory_items'])
    api_mandatory = set(api_result['mandatory_items'])
    
    if direct_mandatory != api_mandatory:
        comparison['mandatory_items_match'] = False
        comparison['differences'].append({
            'type': 'mandatory_items',
            'direct_only': list(direct_mandatory - api_mandatory),
            'api_only': list(api_mandatory - direct_mandatory)
        })
    
    # Compare all items
    direct_items = set(direct_result['items'].keys())
    api_items = set(api_result['items'].keys())
    
    if direct_items != api_items:
        comparison['items_match'] = False
        comparison['differences'].append({
            'type': 'item_lists',
            'direct_only': list(direct_items - api_items),
            'api_only': list(api_items - direct_items)
        })
    
    # Compare item details for common items
    common_items = direct_items & api_items
    for item_id in common_items:
        direct_item = direct_result['items'][item_id]
        api_item = api_result['items'][item_id]
        
        if direct_item['criticality'] != api_item['criticality']:
            comparison['differences'].append({
                'type': 'criticality_mismatch',
                'item_id': item_id,
                'direct': direct_item['criticality'],
                'api': api_item['criticality']
            })
    
    return comparison

def run_consistency_test():
    """Run the main consistency test"""
    print("🧪 Engine Consistency Test")
    print("=" * 60)
    
    # Test scenario - Tokyo business trip
    test_context = {
        "origin": "New York",
        "destination": "Tokyo",
        "travel_date": "2026-02-15",
        "duration_days": 5,
        "luggage": "Carry-On",
        "purpose": "Business Trip",
        "activities": ["Business Events", "Photography"],
        "gender": "Male",
        "age": 35,
        "accommodation": "Hotel or Resort"
    }
    
    # Convert to API format
    api_test_data = {
        "travel_type": "International",
        "destination": "Tokyo",
        "duration_days": 5,
        "purpose": "Business Trip",
        "luggage_types": ["Carry-On"],
        "activities": ["Business Events", "Photography"],
        "gender": "Male",
        "age": 35,
        "accommodation": "Hotel or Resort",
        "user_id": "consistency_test"
    }
    
    print(f"📋 Test Scenario: {test_context['origin']} → {test_context['destination']}")
    print(f"   Duration: {test_context['duration_days']} days")
    print(f"   Purpose: {test_context['purpose']}")
    print(f"   Activities: {test_context['activities']}")
    print()
    
    # Test direct engine
    direct_result = test_direct_engine(test_context)
    print(f"✅ Direct Engine: {direct_result['total_items']} items, {direct_result['total_tasks']} tasks")
    
    # Test API
    api_result = test_form_api(api_test_data)
    if api_result is None:
        print("❌ API test failed - cannot compare")
        return False
    
    print(f"✅ Form API: {api_result['total_items']} items, {api_result['total_tasks']} tasks")
    
    # Compare results
    comparison = compare_outputs(direct_result, api_result)
    
    print(f"\n📈 Comparison Results:")
    print(f"   Items Match: {'✅' if comparison['items_match'] else '❌'}")
    print(f"   Mandatory Items Match: {'✅' if comparison['mandatory_items_match'] else '❌'}")
    print(f"   Total Differences Found: {len(comparison['differences'])}")
    
    if comparison['differences']:
        print(f"\n🔍 Detailed Differences:")
        for diff in comparison['differences']:
            print(f"   - {diff['type']}: {diff}")
    
    # Show sample items for verification
    print(f"\n📦 Sample Mandatory Items (Direct Engine):")
    mandatory_sample = list(direct_result['mandatory_items'])[:5]
    for item_id in mandatory_sample:
        item = direct_result['items'][item_id]
        print(f"   - {item_id}: {item['name']} ({item['criticality']})")
    
    print(f"\n📦 Sample Mandatory Items (API):")
    api_mandatory_sample = list(api_result['mandatory_items'])[:5]
    for item_id in api_mandatory_sample:
        item = api_result['items'][item_id]
        print(f"   - {item_id}: {item['name']} ({item['criticality']})")
    
    # Return success status
    success = comparison['items_match'] and comparison['mandatory_items_match']
    print(f"\n{'🎉 CONSISTENCY TEST PASSED' if success else '❌ CONSISTENCY TEST FAILED'}")
    
    return success, comparison

if __name__ == "__main__":
    success, results = run_consistency_test()
    exit(0 if success else 1)
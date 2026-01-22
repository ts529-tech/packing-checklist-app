#!/usr/bin/env python3

import sys
from pathlib import Path

# Add updated-2 src to path
updated2_src = Path(__file__).parent / "PackingChecklistAI-main-updated-2" / "src"
sys.path.insert(0, str(updated2_src))

from core.catalog import load_catalog, load_task_catalog
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

def test_visa_in_updated2():
    """Test visa functionality directly in the updated-2 source"""
    
    print("=== Testing Visa in PackingChecklistAI-main-updated-2 ===")
    
    # Load from updated-2 paths
    updated2_root = Path(__file__).parent / "PackingChecklistAI-main-updated-2"
    
    # Load catalog
    catalog_path = updated2_root / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    print(f"✓ Loaded {len(catalog.items)} items from updated-2 catalog")
    
    # Check if DOC-VISA exists
    has_visa = "DOC-VISA" in catalog.items
    print(f"✓ DOC-VISA in catalog: {has_visa}")
    
    # Load task catalog
    task_catalog_path = updated2_root / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(task_catalog_path)
    print(f"✓ Loaded {len(task_catalog.tasks)} tasks from updated-2 task catalog")
    
    # Load rules
    rules_dir = updated2_root / "data" / "rules"
    compiler = RuleCompiler(task_catalog=task_catalog)
    rules = compiler.load_rules_from_directory(str(rules_dir))
    print(f"✓ Loaded {len(rules)} rules from updated-2")
    
    # Create engine
    engine = SymbolicEngine(catalog, rules)
    print(f"✓ Created inference engine")
    
    # Test key scenarios
    test_cases = [
        {
            "name": "Tokyo International Trip",
            "context": {
                "origin": "New York",
                "destination": "Tokyo",
                "travel_date": "2026-07-15",
                "duration_days": 7,
                "luggage": "Carry-On",
                "purpose": "Leisure Trip",
                "activities": [],
                "gender": "Male",
                "age": 35,
                "accommodation": "Hotel or Resort"
            }
        },
        {
            "name": "Miami Domestic Trip",
            "context": {
                "origin": "New York",
                "destination": "Miami",
                "travel_date": "2026-06-15",
                "duration_days": 3,
                "luggage": "Carry-On",
                "purpose": "Leisure Trip", 
                "activities": ["Water Sports"],
                "gender": "Male",
                "age": 28,
                "accommodation": "Hotel or Resort"
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n--- Testing: {test_case['name']} ---")
        
        try:
            output = engine.infer(test_case["context"])
            
            # Check for document items
            passport_found = "DOC-PASSPORT" in output.items
            visa_found = "DOC-VISA" in output.items
            
            print(f"  Total items: {len(output.items)}")
            print(f"  Passport found: {passport_found}")
            print(f"  Visa found: {visa_found}")
            
            if passport_found:
                passport_item = output.items["DOC-PASSPORT"]
                print(f"    ✓ Passport criticality: {passport_item.criticality}")
            
            if visa_found:
                visa_item = output.items["DOC-VISA"] 
                print(f"    ✓ Visa criticality: {visa_item.criticality}")
            
            # Check facts for visa requirements
            visa_facts = [fact for fact in output.facts if "visa" in str(fact).lower()]
            print(f"  Visa-related facts: {len(visa_facts)}")
            for fact in visa_facts:
                print(f"    - {fact}")
                
        except Exception as e:
            print(f"  Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_visa_in_updated2()
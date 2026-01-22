#!/usr/bin/env python3
"""
Debug the AI engine output structure
"""

import sys
from pathlib import Path

# Add the PackingChecklistAI engine to Python path
sys.path.insert(0, str(Path(__file__).parent / "PackingChecklistAI-mb-check-1" / "src"))

try:
    from core.catalog import load_catalog, load_task_catalog
    from rules.compiler import RuleCompiler
    from engine.inference import SymbolicEngine
except ImportError as e:
    print(f"❌ Could not import AI engine: {e}")
    sys.exit(1)

def debug_engine_structure():
    """Debug the engine output structure"""
    print("🔍 DEBUGGING AI ENGINE OUTPUT STRUCTURE")
    print("=" * 50)
    
    # Initialize engine components
    ai_engine_path = Path(__file__).parent / "PackingChecklistAI-mb-check-1"
    
    # Load catalog
    catalog_path = ai_engine_path / "data" / "items" / "item_catalog.json"
    item_catalog = load_catalog(str(catalog_path))
    print(f"✅ Loaded item catalog: {len(item_catalog.items)} items")
    
    # Load task catalog
    task_catalog_path = ai_engine_path / "data" / "tasks" / "task_catalog.json"
    task_catalog = load_task_catalog(task_catalog_path)
    print(f"✅ Loaded task catalog: {len(task_catalog.tasks)} tasks")
    
    # Load rules
    rules_dir = ai_engine_path / "data" / "rules"
    rule_compiler = RuleCompiler(task_catalog=task_catalog)
    compiled_rules = rule_compiler.load_rules_from_catalogs(str(rules_dir))
    print(f"✅ Loaded rules: {len(compiled_rules)} rules")
    
    # Create engine
    symbolic_engine = SymbolicEngine(item_catalog, compiled_rules)
    print(f"✅ Created symbolic engine")
    
    # Test with simple context
    test_context = {
        "origin": "New York",
        "destination": "Paris",
        "duration_days": 5,
        "luggage": "Carry-On",
        "purpose": "Leisure Trip",
        "activities": [],
        "gender": "Male",
        "age": 30,
        "accommodation": "Hotel or Resort"
    }
    
    print(f"\n🧪 Running inference with test context...")
    result = symbolic_engine.infer(test_context)
    
    print(f"\n📊 Result structure analysis:")
    print(f"   Type: {type(result)}")
    print(f"   Attributes: {dir(result)}")
    
    print(f"\n📋 Items analysis:")
    print(f"   Items type: {type(result.items)}")
    print(f"   Items length: {len(result.items)}")
    
    if len(result.items) > 0:
        # Items is a dictionary, get first key-value pair
        first_item_id = list(result.items.keys())[0]
        first_item_data = result.items[first_item_id]
        
        print(f"   First item ID: {first_item_id}")
        print(f"   First item data type: {type(first_item_data)}")
        print(f"   First item data: {first_item_data}")
        
        # Look up in catalog
        catalog_item = item_catalog.get(first_item_id)
        if catalog_item:
            print(f"   Catalog lookup successful:")
            print(f"      Name: {catalog_item.name}")
            print(f"      Category: {catalog_item.category}")
            print(f"      Type: {type(catalog_item)}")
        
        # Show first few items
        print(f"\n📝 First 5 items:")
        for i, (item_id, item_data) in enumerate(list(result.items.items())[:5]):
            catalog_item = item_catalog.get(item_id)
            item_name = catalog_item.name if catalog_item else item_id
            print(f"   {i+1}. {item_id} → {item_name}")
            print(f"      Data: {item_data}")
            if catalog_item:
                print(f"      Category: {catalog_item.category}")
    
    print(f"\n📋 Tasks analysis:")
    print(f"   Tasks type: {type(result.tasks)}")
    print(f"   Tasks length: {len(result.tasks)}")
    
    if len(result.tasks) > 0:
        # Show first few tasks
        print(f"   First 3 tasks:")
        for i, (task_id, task) in enumerate(list(result.tasks.items())[:3]):
            print(f"   {i+1}. {task_id}: {task}")
    
    print(f"\n📋 Rule activations analysis:")
    print(f"   Rule activations type: {type(result.rule_activations)}")
    print(f"   Rule activations length: {len(result.rule_activations)}")
    
    if len(result.rule_activations) > 0:
        print(f"   First 3 rule activations:")
        for i, (rule_id, activation) in enumerate(list(result.rule_activations.items())[:3]):
            print(f"   {i+1}. {rule_id}: {activation}")

if __name__ == "__main__":
    debug_engine_structure()
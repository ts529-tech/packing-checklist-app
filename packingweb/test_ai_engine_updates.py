#!/usr/bin/env python
"""
Test script for updated AI engine components.

Tests the new InputNormalizer, enhanced ContextEnricher, and updated inference flow.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings.local')
django.setup()

from core.catalog import load_catalog
from engine.inference import SymbolicEngine
from engine.input_normalizer import InputNormalizer
from engine.context_enricher import ContextEnricher
from rules.compiler import load_all_rules


def test_input_normalizer():
    """Test the new InputNormalizer component"""
    print("=== Testing InputNormalizer ===")
    
    normalizer = InputNormalizer()
    
    # Test 1: Basic input normalization
    raw_context = {
        "purpose": "Leisure Trip",
        "luggage": "Carry-On Bag", 
        "all_special_needs": ["Pregnancy Needs", "Medical Needs"],
        "activities": ["Water Sports", "City Tourism"],
        "gender": "Female",
        "age": 28,
        "accommodation": "Hotel"
    }
    
    normalized_context, facts = normalizer.normalize(raw_context)
    
    print(f"Original purpose: {raw_context['purpose']}")
    print(f"Normalized purpose: {normalized_context['purpose']}")
    
    print(f"Original luggage: {raw_context['luggage']}")
    print(f"Normalized luggage: {normalized_context['luggage']}")
    
    print(f"Multi-select special needs: {raw_context['all_special_needs']}")
    print(f"Primary special need: {normalized_context['specialNeeds']}")
    
    print(f"Original activities: {raw_context['activities']}")
    print(f"Expanded activities: {normalized_context['activities']}")
    
    print(f"Generated facts: {len(facts)}")
    for fact in sorted(facts, key=lambda x: x.pred):
        print(f"  {fact}")
    
    print()


def test_context_enricher_enhancements():
    """Test enhanced ContextEnricher with new methods"""
    print("=== Testing Enhanced ContextEnricher ===")
    
    enricher = ContextEnricher()
    
    # Test 1: Travel type derivation
    context_with_locations = {
        "origin": "New York",
        "destination": "London",
        "travel_date": "2026-07-15"
    }
    
    enriched = enricher.enrich(context_with_locations)
    
    print(f"Origin: {context_with_locations['origin']}")
    print(f"Destination: {context_with_locations['destination']}")
    print(f"Derived travel type: {enriched.get('travelType')}")
    print(f"Derived temperature: {enriched.get('temperature_f')}")
    print(f"Derived precip prob: {enriched.get('precip_prob')}")
    
    # Test 2: Domestic travel
    domestic_context = {
        "origin": "New York", 
        "destination": "Los Angeles"
    }
    
    domestic_enriched = enricher.enrich(domestic_context)
    print(f"\nDomestic: {domestic_context['origin']} → {domestic_context['destination']}")
    print(f"Derived travel type: {domestic_enriched.get('travelType', 'Not derived')}")
    
    print()


def test_full_inference_pipeline():
    """Test complete inference pipeline with new components"""
    print("=== Testing Full Inference Pipeline ===")
    
    # Load catalog and rules
    try:
        catalog = load_catalog('data/items/item_catalog.json')
        rules = load_all_rules('data/rules')
        engine = SymbolicEngine(catalog, rules)
        
        # Test input with new fields
        test_context = {
            "purpose": "Business Trip",
            "luggage": "Carry-On Bag",
            "all_special_needs": ["None"],
            "activities": ["Business Activities"],
            "duration_days": 3,
            "origin": "New York",
            "destination": "London", 
            "travel_date": "2026-08-15",
            "gender": "Male",
            "age": 35,
            "accommodation": "Hotel"
        }
        
        print(f"Test context: {test_context}")
        
        # Run inference
        result = engine.infer(test_context)
        
        print(f"\nInference Results:")
        print(f"Items recommended: {len(result.items)}")
        print(f"Tasks generated: {len(result.tasks)}")
        print(f"Facts derived: {len(result.facts)}")
        print(f"Rule activations: {len(result.rule_activations)}")
        
        # Show some example items
        print(f"\nSample recommended items:")
        for i, (item_id, candidate) in enumerate(list(result.items.items())[:5]):
            item = catalog.get(item_id)
            print(f"  {item_id}: {item.name if item else 'Unknown'} (criticality: {candidate.criticality})")
        
        # Show derived properties
        print(f"\nDerived properties:")
        for key, value in result.derived.items():
            print(f"  {key}: {value}")
        
        print(f"\nSuccess! ✓")
        
    except Exception as e:
        print(f"Error during inference: {e}")
        import traceback
        traceback.print_exc()
    
    print()


def test_backward_compatibility():
    """Test that existing functionality still works"""
    print("=== Testing Backward Compatibility ===")
    
    try:
        catalog = load_catalog('data/items/item_catalog.json')
        rules = load_all_rules('data/rules')
        engine = SymbolicEngine(catalog, rules)
        
        # Old-style context (should still work)
        old_context = {
            "travelType": "International",
            "purpose": "Leisure", 
            "luggage": "Carry-on",
            "specialNeeds": "None",
            "activities": ["sightseeing"],
            "duration_days": 5
        }
        
        result = engine.infer(old_context)
        
        print(f"Old-style context processed successfully")
        print(f"Items: {len(result.items)}, Tasks: {len(result.tasks)}, Facts: {len(result.facts)}")
        print(f"Backward compatibility: ✓")
        
    except Exception as e:
        print(f"Backward compatibility test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print()


def main():
    """Run all tests"""
    print("Testing Updated AI Engine Components\n")
    
    test_input_normalizer()
    test_context_enricher_enhancements()
    test_full_inference_pipeline()
    test_backward_compatibility()
    
    print("All tests completed!")


if __name__ == "__main__":
    main()
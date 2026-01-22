"""
Adapter layer for packing checklist generation.

This module bridges the gap between:
- Django-based web models  
- PackingChecklistAI core system models

It handles:
1. Data model conversions (Context, SeedOutput)
2. Algorithm invocation 
3. Result conversion back to Django serializable format
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from uuid import uuid4
import json

# PackingChecklistAI modules are now directly available in the project

# Add the updated engine to Python path
updated_engine_path = Path(__file__).parent.parent.parent / "PackingChecklistAI-mb-check-1" / "src"
if str(updated_engine_path) not in sys.path:
    sys.path.insert(0, str(updated_engine_path))

# Import from PackingChecklistAI system (updated engine)
from core.catalog import load_catalog, load_task_catalog
from core.data_model import Context as PC_Context, SeedOutput, Candidate, Task, Item
from rules.compiler import RuleCompiler
from engine.inference import SymbolicEngine

# Import from Django entities
from ..entities.input_entities import (
    TravelType, 
    Purpose, 
    LuggageType, 
    Activity,
    TravelRequest
)
from ..entities.output_entities import (
    PackingChecklist,
    ChecklistItem, 
    PreTripTask
)


class PackingChecklistGenerator:
    """Wrapper around existing PackingChecklistAI system following itinerary adapter pattern"""
    
    def __init__(self):
        """Initialize the existing PackingChecklistAI system"""
        # Load existing catalogs (now updated engine in project directory)
        project_root = Path(__file__).parent.parent.parent
        catalog_path = project_root / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
        self.catalog = load_catalog(str(catalog_path))
        
        task_catalog_path = project_root / "PackingChecklistAI-mb-check-1" / "data" / "tasks" / "task_catalog.json"  
        self.task_catalog = load_task_catalog(task_catalog_path)
        
        # Load existing rules (now updated engine in project directory)
        rules_dir = project_root / "PackingChecklistAI-mb-check-1" / "data" / "rules"
        compiler = RuleCompiler(task_catalog=self.task_catalog)
        rules = compiler.load_rules_from_catalogs(str(rules_dir))
        
        # Create existing inference engine (same as full_demo.py)
        self.engine = SymbolicEngine(self.catalog, rules)


def convert_request_to_packing_context(travel_request: TravelRequest) -> Dict[str, Any]:
    """
    Convert Django TravelRequest to PackingChecklistAI Context dict using NEW INPUT SCHEMA.
    
    The updated AI engine expects a simple dictionary format with the following fields:
    - origin: City name (auto-derives travel type)
    - destination: City name (auto-derives weather, voltage, etc.)
    - travel_date: ISO date string for weather calculation
    - duration_days: Number of days
    - luggage: User-friendly luggage type
    - purpose: User-friendly purpose
    - activities: List of activities (multi-select)
    - gender: Demographics
    - age: Demographics  
    - accommodation: Accommodation type
    
    Args:
        travel_request: Django TravelRequest object
        
    Returns:
        Dictionary compatible with the new AI engine input schema
    """
    # Convert enums to user-friendly strings that the new AI engine expects
    purpose = travel_request.purpose.value  # "Leisure Trip" | "Business Trip" | "Family Visit" | "Adventure Trip"
    luggage = travel_request.luggage_type.value  # "Personal Item" | "Carry-On" | "Checked Baggage"
    
    # Convert activity enums to list of strings
    activities = [activity.value for activity in travel_request.activities]
    
    # Get special needs (this was missing!)
    special_needs = getattr(travel_request, '_special_needs_data', None)
    special_needs_list = None
    if special_needs and special_needs != "None":
        # Map web interface special needs to AI engine expected values
        special_needs_mapping = {
            "Medical Needs": "Medical",
            "With Infant": "Infant",
            "With Child": "Child", 
            "With Pet": "Pet",
            "Pregnancy Needs": "Pregnancy",
            "Accessibility Needs": "Mobility",
            "Athlete Equipment": "Athlete",
            "Senior Traveler": "Senior",
            "Service Animal": "ServiceAnimal"
        }
        # Convert to AI engine format
        engine_special_need = special_needs_mapping.get(special_needs, special_needs)
        special_needs_list = [engine_special_need]
    
    # Get additional fields from travel_request
    accommodation = getattr(travel_request, '_accommodation_data', 'Hotel or Resort')
    gender = getattr(travel_request, '_gender_data', 'Unspecified')
    age = getattr(travel_request, '_age_data', 30)  # Default age
    source = getattr(travel_request, '_source_data', 'New York')  # Default origin
    
    # Create travel date from current date if not provided
    travel_date = getattr(travel_request, 'travel_date', datetime.now().strftime('%Y-%m-%d'))
    
    # Return simple dictionary format expected by new AI engine
    context = {
        "origin": source,
        "destination": travel_request.destination,
        "travel_date": travel_date,
        "duration_days": travel_request.duration_days,
        "luggage": luggage,
        "purpose": purpose,
        "activities": activities,
        "gender": gender,
        "age": age,
        "accommodation": accommodation
    }
    
    # Add special needs if present (provide both snake_case and camelCase for compatibility)
    if special_needs_list:
        context["special_needs"] = special_needs_list
        # Some rules expect camelCase format
        context["specialNeeds"] = engine_special_need
    
    return context


def convert_seed_output_to_checklist(output: SeedOutput, context: Dict[str, Any]) -> PackingChecklist:
    """
    Convert PackingChecklistAI SeedOutput to Django PackingChecklist.
    
    Args:
        output: PackingChecklistAI SeedOutput object
        context: Original context for reference
        
    Returns:
        Django PackingChecklist object
    """
    # Get catalog for item details
    project_root = Path(__file__).parent.parent.parent
    catalog_path = project_root / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    # Convert items using existing Candidate objects
    checklist_items = []
    missing_items = []
    for item_id, candidate in output.items.items():
        # Get item details from existing catalog
        catalog_item = catalog.get(item_id)
        if catalog_item:
            checklist_items.append(ChecklistItem(
                item_id=item_id,
                name=catalog_item.name,
                category=catalog_item.category_id,
                criticality=candidate.criticality,
                quantity=candidate.qty or 1,
                confidence=candidate.confidence,
                reasons=list(candidate.reasons),
                user_added=False,
                user_modified=False
            ))
        else:
            missing_items.append(item_id)
            print(f"WARNING: Item {item_id} not found in web adapter catalog but generated by engine")
    
    if missing_items:
        print(f"Missing items from web adapter catalog: {missing_items}")
        print(f"Catalog has {len(catalog.items)} items total")
    
    # Convert tasks using existing Task objects  
    pre_trip_tasks = []
    for task_id, task in output.tasks.items():
        pre_trip_tasks.append(PreTripTask(
            task_id=task_id,
            title=task.title,
            details=task.details,
            urgency=task.urgency,
            category=task.category,
            reasons=list(task.reasons)
        ))
    
    return PackingChecklist(
        checklist_id=str(uuid4()),
        algorithm="PackingChecklistAI",
        items=checklist_items,
        tasks=pre_trip_tasks,
        context_summary=output.derived,
        generation_time=datetime.utcnow(),
        rule_activations=dict(output.rule_activations),
        facts_derived=len(output.facts)
    )


# Cache the generator instance to avoid reloading catalogs and rules on every request
_cached_generator = None

def get_destination_mapping():
    """Load destination mapping for country-to-city fallbacks"""
    project_root = Path(__file__).parent.parent.parent
    destinations_path = project_root / "data" / "contexts" / "destinations.json"
    
    try:
        with open(destinations_path, 'r') as f:
            data = json.load(f)
            destinations = data.get('destinations', {})
            
        # Create country-to-primary-city mapping
        country_to_city = {}
        for city, info in destinations.items():
            country = info.get('country')
            if country and country not in country_to_city:
                # Use first city found as the primary city for that country
                country_to_city[country] = city
                
        return destinations, country_to_city
    except Exception:
        return {}, {}

def normalize_destination(destination: str) -> str:
    """
    Normalize destination input to match available cities in destinations.json.
    
    If user enters a country name, map it to a primary city.
    If user enters a city name that exists, use it directly.
    """
    if not destination:
        return destination
        
    destinations, country_to_city = get_destination_mapping()
    
    # Check if destination is already a valid city
    if destination in destinations:
        return destination
        
    # Check if destination is a country name - map to primary city
    if destination in country_to_city:
        primary_city = country_to_city[destination]
        print(f"Mapping destination '{destination}' to primary city '{primary_city}'")
        return primary_city
        
    # Return as-is if no mapping found
    return destination

def get_generator():
    """Get or create the cached PackingChecklistGenerator instance"""
    global _cached_generator
    if _cached_generator is None:
        _cached_generator = PackingChecklistGenerator()
    return _cached_generator

def generate_packing_checklist(travel_request: TravelRequest) -> PackingChecklist:
    """
    Main adapter function that generates packing checklist using existing PackingChecklistAI.
    
    This follows the same pattern as itinerary adapter:
    1. Converts Django models to PackingChecklistAI models
    2. Invokes the PackingChecklistAI inference engine
    3. Converts results back to Django PackingChecklist
    
    Args:
        travel_request: Django TravelRequest object
        
    Returns:
        PackingChecklist object containing all recommended items and tasks
    """
    try:
        # Convert to PackingChecklistAI context (now returns dict)
        context = convert_request_to_packing_context(travel_request)
        
        # Debug: Print context for comparison with direct engine
        print(f"DEBUG: Web adapter context: {context}")
        
        # Use cached PackingChecklistAI system for better performance
        generator = get_generator()
        output = generator.engine.infer(context)
        
        print(f"DEBUG: AI engine generated {len(output.items)} items before catalog lookup")
        
        # Convert result back to Django model
        checklist = convert_seed_output_to_checklist(output, context)
        
        return checklist
    except Exception as e:
        print(f"Error generating packing checklist: {e}")
        # Re-create generator if there was an error (in case of corruption)
        global _cached_generator
        _cached_generator = None
        raise


def get_catalog_info() -> Dict[str, Any]:
    """Get information about the existing item catalog for UI"""
    project_root = Path(__file__).parent.parent.parent
    catalog_path = project_root / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    return {
        'total_items': len(catalog.items),
        'categories': catalog.categories,
        'category_counts': {
            cat_id: len([item for item in catalog.items.values() if item.category_id == cat_id])
            for cat_id in catalog.categories.keys()
        }
    }


def search_catalog_items(query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Search existing catalog for items to add"""
    project_root = Path(__file__).parent.parent.parent
    catalog_path = project_root / "PackingChecklistAI-mb-check-1" / "data" / "items" / "item_catalog.json"
    catalog = load_catalog(str(catalog_path))
    
    results = []
    query_lower = query.lower()
    
    for item in catalog.items.values():
        # Filter by category if specified
        if category and item.category_id != category:
            continue
            
        # Search in name and description
        if (query_lower in item.name.lower() or 
            query_lower in item.description.lower()):
            results.append({
                'item_id': item.item_id,
                'name': item.name, 
                'description': item.description,
                'category': item.category_id,
                'symbol': item.item_symbol,
                'criticality': item.criticality
            })
    
    return results
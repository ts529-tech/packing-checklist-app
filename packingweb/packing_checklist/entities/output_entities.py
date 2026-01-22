from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4
import json


@dataclass
class ChecklistItem:
    """Individual item in packing checklist"""
    item_id: str
    name: str
    category: str
    criticality: str  # "mandatory" | "important" | "recommended" | "optional"
    quantity: int
    confidence: float
    reasons: List[str]
    user_added: bool = False
    user_modified: bool = False
    packed: bool = False
    notes: str = ""


@dataclass 
class PreTripTask:
    """Pre-trip task or reminder"""
    task_id: str
    title: str
    details: str
    urgency: str  # "urgent" | "soon" | "normal"
    category: str
    reasons: List[str]
    completed: bool = False


@dataclass
class PackingChecklist:
    """Complete packing checklist with items and tasks"""
    checklist_id: str
    algorithm: str
    items: List[ChecklistItem]
    tasks: List[PreTripTask]
    context_summary: Dict[str, Any]
    generation_time: datetime
    user_rating: Optional[int] = None
    user_comments: Optional[str] = None
    rule_activations: Dict[str, float] = field(default_factory=dict)
    facts_derived: int = 0
    
    def __dict__(self):
        return {
            'checklist_id': self.checklist_id,
            'algorithm': self.algorithm,
            'items': [
                {
                    'item_id': item.item_id,
                    'name': item.name,
                    'category': item.category,
                    'criticality': item.criticality,
                    'quantity': item.quantity,
                    'confidence': item.confidence,
                    'reasons': item.reasons,
                    'user_added': item.user_added,
                    'user_modified': item.user_modified,
                    'packed': item.packed,
                    'notes': item.notes
                } for item in self.items
            ],
            'tasks': [
                {
                    'task_id': task.task_id,
                    'title': task.title,
                    'details': task.details,
                    'urgency': task.urgency,
                    'category': task.category,
                    'reasons': task.reasons,
                    'completed': task.completed
                } for task in self.tasks
            ],
            'context_summary': self.context_summary,
            'generation_time': self.generation_time.isoformat(),
            'user_rating': self.user_rating,
            'user_comments': self.user_comments,
            'rule_activations': self.rule_activations,
            'facts_derived': self.facts_derived
        }
    
    def __str__(self):
        return json.dumps(self.__dict__(), indent=4)
    
    def get_items_by_criticality(self, criticality: str) -> List[ChecklistItem]:
        """Get items filtered by criticality level"""
        return [item for item in self.items if item.criticality == criticality]
    
    def get_tasks_by_urgency(self, urgency: str) -> List[PreTripTask]:
        """Get tasks filtered by urgency level"""
        return [task for task in self.tasks if task.urgency == urgency]
    
    def get_items_by_category(self, category: str) -> List[ChecklistItem]:
        """Get items filtered by category"""
        return [item for item in self.items if item.category == category]
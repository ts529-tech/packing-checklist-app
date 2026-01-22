from django.db import models
from django.utils import timezone
import json


class User(models.Model):
    """User model for tracking progress through checklist labeling task"""
    username = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    last_active = models.DateTimeField(default=timezone.now)
    
    # Progress tracking
    has_seen_instructions = models.BooleanField(default=False)
    has_completed_stage1 = models.BooleanField(default=False)
    current_scenario_count = models.IntegerField(default=0)
    
    # Stage 1 (P0) seed ordering - stored as JSON
    stage1_seed_data = models.TextField(blank=True, null=True)  # JSON of seed ordering
    
    def __str__(self):
        return f"{self.username} - Stage {'2' if self.has_completed_stage1 else '1'} - {self.current_scenario_count} scenarios"
    
    def get_stage1_data(self):
        """Return parsed stage 1 seed data"""
        if self.stage1_seed_data:
            return json.loads(self.stage1_seed_data)
        return None
    
    def set_stage1_data(self, data):
        """Save stage 1 seed data as JSON"""
        self.stage1_seed_data = json.dumps(data)
        self.has_completed_stage1 = True
        self.save()


class UserSession(models.Model):
    """Store current session state for resuming progress"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='current_session')
    
    # Current form state
    current_form_data = models.TextField(blank=True, null=True)  # JSON of current form inputs
    current_checklist_id = models.CharField(max_length=255, blank=True, null=True)
    current_selected_items = models.TextField(blank=True, null=True)  # JSON of drag-drop state
    
    # Scenario tracking
    is_stage1 = models.BooleanField(default=True)
    scenario_number = models.IntegerField(default=1)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    def get_form_data(self):
        """Return parsed form data"""
        if self.current_form_data:
            return json.loads(self.current_form_data)
        return {}
    
    def set_form_data(self, data):
        """Save form data as JSON"""
        self.current_form_data = json.dumps(data)
        self.save()
    
    def get_selected_items(self):
        """Return parsed selected items"""
        if self.current_selected_items:
            return json.loads(self.current_selected_items)
        return []
    
    def set_selected_items(self, items):
        """Save selected items as JSON"""
        self.current_selected_items = json.dumps(items)
        self.save()


class ScenarioCompletion(models.Model):
    """Track completed scenarios for analytics"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='completed_scenarios')
    scenario_number = models.IntegerField()
    is_stage1 = models.BooleanField(default=False)
    
    # Form inputs for this scenario
    form_inputs = models.TextField()  # JSON
    
    # Results
    checklist_id = models.CharField(max_length=255)
    selected_items = models.TextField()  # JSON of final selections
    
    completed_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['user', 'scenario_number']

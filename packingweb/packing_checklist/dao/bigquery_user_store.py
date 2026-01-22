"""
BigQuery-based user persistence to avoid App Engine in-memory database issues
"""

from google.cloud import bigquery
import json
import time
from datetime import datetime
import hashlib
import logging

logger = logging.getLogger(__name__)

class BigQueryUserStore:
    """Store user sessions in BigQuery for persistence across App Engine restarts"""
    
    def __init__(self):
        self.client = bigquery.Client()
        self.dataset_id = 'packing_checklist_dataset'
        self.table_id = 'user_sessions_2025'
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Create user sessions table if it doesn't exist"""
        table_ref = f"{self.client.project}.{self.dataset_id}.{self.table_id}"
        
        try:
            self.client.get_table(table_ref)
            logger.info(f"✅ BigQuery table {table_ref} exists")
        except Exception:
            logger.info(f"📝 Creating BigQuery table {table_ref}...")
            
            schema = [
                bigquery.SchemaField("username", "STRING", mode="REQUIRED"),
                bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
                bigquery.SchemaField("created_at", "TIMESTAMP", mode="REQUIRED"),
                bigquery.SchemaField("last_active", "TIMESTAMP", mode="REQUIRED"),
                bigquery.SchemaField("has_seen_instructions", "BOOLEAN", mode="REQUIRED"),
                bigquery.SchemaField("has_completed_stage1", "BOOLEAN", mode="REQUIRED"),
                bigquery.SchemaField("current_scenario_count", "INTEGER", mode="REQUIRED"),
                bigquery.SchemaField("stage1_seed_data", "STRING", mode="NULLABLE"),
                bigquery.SchemaField("current_form_data", "STRING", mode="NULLABLE"),
                bigquery.SchemaField("current_checklist_id", "STRING", mode="NULLABLE"),
                bigquery.SchemaField("current_selected_items", "STRING", mode="NULLABLE"),
                bigquery.SchemaField("is_stage1", "BOOLEAN", mode="REQUIRED"),
                bigquery.SchemaField("scenario_number", "INTEGER", mode="REQUIRED"),
                bigquery.SchemaField("session_data", "STRING", mode="NULLABLE"),  # JSON for additional data
            ]
            
            table = bigquery.Table(table_ref, schema=schema)
            table = self.client.create_table(table)
            logger.info(f"✅ Created BigQuery table {table.table_id}")
    
    def _generate_user_id(self, username: str) -> str:
        """Generate consistent user ID from username"""
        return hashlib.md5(username.encode()).hexdigest()[:16]
    
    def create_or_get_user(self, username: str) -> dict:
        """Create or retrieve user from BigQuery"""
        user_id = self._generate_user_id(username)
        
        # Try to get existing user
        query = f"""
        SELECT *
        FROM `{self.client.project}.{self.dataset_id}.{self.table_id}`
        WHERE username = @username
        ORDER BY last_active DESC
        LIMIT 1
        """
        
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("username", "STRING", username)
            ]
        )
        
        try:
            results = list(self.client.query(query, job_config=job_config))
            
            if results:
                # Update last_active for existing user
                row = results[0]
                user_data = {
                    'username': row.username,
                    'user_id': row.user_id,
                    'created_at': row.created_at,
                    'last_active': datetime.utcnow(),
                    'has_seen_instructions': row.has_seen_instructions,
                    'has_completed_stage1': row.has_completed_stage1,
                    'current_scenario_count': row.current_scenario_count,
                    'stage1_seed_data': row.stage1_seed_data,
                    'current_form_data': row.current_form_data,
                    'current_checklist_id': row.current_checklist_id,
                    'current_selected_items': row.current_selected_items,
                    'is_stage1': row.is_stage1,
                    'scenario_number': row.scenario_number,
                }
                
                # Update last_active in BigQuery
                self._update_user(user_data)
                logger.info(f"✅ Retrieved existing user: {username}")
                return user_data
            
            else:
                # Create new user
                user_data = {
                    'username': username,
                    'user_id': user_id,
                    'created_at': datetime.utcnow(),
                    'last_active': datetime.utcnow(),
                    'has_seen_instructions': False,
                    'has_completed_stage1': False,
                    'current_scenario_count': 0,
                    'stage1_seed_data': None,
                    'current_form_data': None,
                    'current_checklist_id': None,
                    'current_selected_items': None,
                    'is_stage1': True,
                    'scenario_number': 1,
                }
                
                self._insert_user(user_data)
                logger.info(f"✅ Created new user: {username}")
                return user_data
                
        except Exception as e:
            logger.error(f"❌ Error accessing BigQuery user store: {e}")
            # Return minimal user data for fallback
            return {
                'username': username,
                'user_id': user_id,
                'created_at': datetime.utcnow(),
                'last_active': datetime.utcnow(),
                'has_seen_instructions': False,
                'has_completed_stage1': False,
                'current_scenario_count': 0,
                'stage1_seed_data': None,
                'current_form_data': None,
                'current_checklist_id': None,
                'current_selected_items': None,
                'is_stage1': True,
                'scenario_number': 1,
            }
    
    def _insert_user(self, user_data: dict):
        """Insert new user into BigQuery"""
        table_ref = f"{self.client.project}.{self.dataset_id}.{self.table_id}"
        
        rows_to_insert = [{
            'username': user_data['username'],
            'user_id': user_data['user_id'],
            'created_at': user_data['created_at'],
            'last_active': user_data['last_active'],
            'has_seen_instructions': user_data['has_seen_instructions'],
            'has_completed_stage1': user_data['has_completed_stage1'],
            'current_scenario_count': user_data['current_scenario_count'],
            'stage1_seed_data': user_data.get('stage1_seed_data'),
            'current_form_data': user_data.get('current_form_data'),
            'current_checklist_id': user_data.get('current_checklist_id'),
            'current_selected_items': user_data.get('current_selected_items'),
            'is_stage1': user_data['is_stage1'],
            'scenario_number': user_data['scenario_number'],
            'session_data': None,
        }]
        
        errors = self.client.insert_rows_json(table_ref, rows_to_insert)
        if errors:
            logger.error(f"❌ Error inserting user: {errors}")
        else:
            logger.info(f"✅ Inserted user: {user_data['username']}")
    
    def _update_user(self, user_data: dict):
        """Update user in BigQuery (actually insert new row since BigQuery is append-only)"""
        self._insert_user(user_data)
    
    def update_user_progress(self, username: str, updates: dict):
        """Update user progress"""
        user_data = self.create_or_get_user(username)
        user_data.update(updates)
        user_data['last_active'] = datetime.utcnow()
        self._update_user(user_data)
    
    def set_stage1_data(self, username: str, stage1_data: list):
        """Save stage 1 seed data"""
        self.update_user_progress(username, {
            'stage1_seed_data': json.dumps(stage1_data),
            'has_completed_stage1': True
        })
    
    def get_stage1_data(self, username: str) -> list:
        """Get stage 1 seed data"""
        user_data = self.create_or_get_user(username)
        stage1_data = user_data.get('stage1_seed_data')
        if stage1_data:
            return json.loads(stage1_data)
        return []
    
    def save_form_data(self, username: str, form_data: dict):
        """Save current form data"""
        self.update_user_progress(username, {
            'current_form_data': json.dumps(form_data)
        })
    
    def get_form_data(self, username: str) -> dict:
        """Get current form data"""
        user_data = self.create_or_get_user(username)
        form_data = user_data.get('current_form_data')
        if form_data:
            return json.loads(form_data)
        return {}
    
    def save_selected_items(self, username: str, selected_items: list):
        """Save selected items"""
        self.update_user_progress(username, {
            'current_selected_items': json.dumps(selected_items)
        })
    
    def get_selected_items(self, username: str) -> list:
        """Get selected items"""
        user_data = self.create_or_get_user(username)
        selected_items = user_data.get('current_selected_items')
        if selected_items:
            return json.loads(selected_items)
        return []
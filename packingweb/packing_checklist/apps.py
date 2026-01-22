from django.apps import AppConfig
import os


class PackingChecklistConfig(AppConfig):
    name = 'packing_checklist'
    
    def ready(self):
        """Run migrations automatically in production mode"""
        # Only run migrations in production mode with in-memory database
        if os.environ.get('ENV') == 'production':
            from django.core.management import execute_from_command_line
            from django.db import connection
            from django.conf import settings
            
            # Check if we're using in-memory database
            if settings.DATABASES['default']['NAME'] == ':memory:':
                print("🔧 Production mode detected with in-memory database - running migrations...")
                try:
                    # Run migrations to create tables in in-memory database
                    execute_from_command_line(['manage.py', 'migrate', '--verbosity=0'])
                    print("✅ In-memory database migrations completed")
                except Exception as e:
                    print(f"⚠️ Migration error (may be normal if already run): {e}")

#!/usr/bin/env python3
"""
App Engine main entry point with automatic database initialization
"""

import os
import django
from django.core.wsgi import get_wsgi_application

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'packingweb.settings.production')

# Initialize Django
django.setup()

# Run migrations on startup to create in-memory database tables
print("🚀 App Engine startup: Initializing in-memory database...")
try:
    from django.core.management import call_command
    # Run migrations for all apps including packing_checklist
    call_command('migrate', verbosity=1)
    print("✅ Database initialization complete")
except Exception as e:
    print(f"⚠️ Database initialization warning: {e}")
    # Try running syncdb as fallback
    try:
        call_command('migrate', '--run-syncdb', verbosity=1)
        print("✅ Fallback syncdb complete")
    except Exception as e2:
        print(f"❌ Both migration attempts failed: {e2}")

# Get the WSGI application for App Engine  
app = get_wsgi_application()
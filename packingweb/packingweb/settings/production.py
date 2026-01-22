from .local import *

# Production-specific settings
DEBUG = False

# Production secret key from environment variable
import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'fallback-key-for-local-dev')

# Remove admin and messages from production to avoid App Engine crashes
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.staticfiles',
    'rest_framework',
    'packing_checklist',
]

# Minimal middleware for production (no sessions needed)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # Needed for CSRF protection
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '0.0.0.0',
    '.appspot.com',  # For App Engine
    '*',  # For development - remove in production for security
]

# Production database - Use in-memory SQLite for App Engine (no persistent data)
# In real production, use Cloud SQL PostgreSQL/MySQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Production cache - Use locmem cache for App Engine (simpler than db cache)
# Fallback mechanism in views handles cache misses gracefully
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'packing-checklist-cache-prod',
        'TIMEOUT': 7200,  # 2 hours for production
        'OPTIONS': {
            'MAX_ENTRIES': 5000,
        }
    }
}

# Static files for production
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_URL = '/static/'

# Security settings for production
SECURE_SSL_REDIRECT = False  # Set to True when using HTTPS
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
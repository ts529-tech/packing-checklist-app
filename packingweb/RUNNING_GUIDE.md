# Packing Checklist App - Running Guide

This guide explains how to set up and run the Packing Checklist AI web application using a virtual environment.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for version control)

## Setup Instructions

### 1. Navigate to the Project Directory

```bash
cd "/Users/tanmoysen/Downloads/Packing Checklist App"
```

### 2. Create Virtual Environment

If the virtual environment doesn't exist yet:

```bash
# Create virtual environment
python -m venv packingweb_env

# Or using python3 explicitly
python3 -m venv packingweb_env
```

### 3. Activate Virtual Environment

**On macOS/Linux:**
```bash
source packingweb_env/bin/activate
```

**On Windows:**
```bash
packingweb_env\Scripts\activate
```

You should see `(packingweb_env)` at the beginning of your terminal prompt when activated.

### 4. Install Dependencies

```bash
# Make sure you're in the virtual environment
pip install --upgrade pip

# Install required packages (you may need to install these manually based on your app)
pip install Django>=4.2.0
pip install djangorestframework>=3.14.0
pip install google-cloud-bigquery>=3.4.0
```

### 5. Navigate to Django Project

```bash
cd packingweb
```

## Running the Application

### Development Mode (Default)

```bash
# Activate virtual environment if not already active
source ../packingweb_env/bin/activate

# Run development server
python manage.py runserver 0.0.0.0:8081
```

### Production Mode (with BigQuery Integration)

```bash
# Activate virtual environment if not already active
source ../packingweb_env/bin/activate

# Set environment variable for production mode
ENV=production python manage.py runserver 0.0.0.0:8081
```

## Access the Application

Once the server is running, you can access the application at:

- **Local Access:** http://localhost:8081/packing_checklist/generate/
- **Network Access:** http://[your-ip]:8081/packing_checklist/generate/

## Application Features

### Main Endpoints:
- **Generate Checklist:** `/packing_checklist/generate/` (GET/POST)
- **Rate Checklist:** `/packing_checklist/rate/` (GET/POST)
- **Edit Checklist:** `/packing_checklist/edit/<checklist_id>/` (POST)
- **Search Items:** `/packing_checklist/search/` (GET)
- **Catalog Info:** `/packing_checklist/catalog/` (GET)

### Interactive Features:
- ✅ **Add Custom Items** - Click "Add Custom Item" to add personalized items
- ✅ **Remove Items** - Click the "✕" button to remove items (with confirmation)
- ✅ **Modify Quantities** - Use +/- buttons to adjust item quantities
- ✅ **Pack Items** - Check items as packed
- ✅ **Rate & Provide Feedback** - Submit ratings and comments

## Environment Modes

### Development Mode
- Uses SQLite database
- BigQuery operations are simulated (logged to console)
- Faster for testing and development

### Production Mode
- Connects to BigQuery for analytics
- Full data tracking and analytics
- Set with `ENV=production`

## Stopping the Application

To stop the server:
- Press `Ctrl+C` in the terminal where the server is running

To deactivate the virtual environment:
```bash
deactivate
```

## Troubleshooting

### Common Issues:

1. **Port Already in Use:**
   ```bash
   # Check what's using port 8081
   lsof -i :8081
   
   # Kill the process if needed
   kill -9 <PID>
   
   # Or use a different port
   python manage.py runserver 0.0.0.0:8082
   ```

2. **Virtual Environment Not Found:**
   ```bash
   # Recreate the virtual environment
   python -m venv packingweb_env
   source packingweb_env/bin/activate
   # Reinstall dependencies
   ```

3. **Missing Dependencies:**
   ```bash
   # Install missing packages
   pip install <package_name>
   ```

4. **Database Issues:**
   ```bash
   # Run migrations
   python manage.py migrate
   
   # Create superuser if needed
   python manage.py createsuperuser
   ```

## Project Structure

```
Packing Checklist App/
├── packingweb_env/          # Virtual environment
├── packingweb/              # Django project root
│   ├── manage.py            # Django management script
│   ├── db.sqlite3           # Development database
│   ├── packing_checklist/   # Main app
│   │   ├── views.py         # API endpoints
│   │   ├── urls.py          # URL routing
│   │   ├── models.py        # Data models
│   │   ├── templates/       # HTML templates
│   │   └── dao/             # BigQuery integration
│   └── packingweb/          # Project settings
│       └── settings/        # Environment-based settings
└── PackingChecklistAI-main/ # AI engine
```

## BigQuery Integration

When running in production mode (`ENV=production`), the app automatically:

- **Logs Generation Events:** Every checklist generation to `packing_generation_events_2025`
- **Tracks User Feedback:** Ratings and modifications to `packing_user_feedback_2025`
- **Analytics Data:** User behavior, satisfaction metrics, and improvement insights

## Development Workflow

1. **Start Development:**
   ```bash
   source packingweb_env/bin/activate
   cd packingweb
   python manage.py runserver 0.0.0.0:8081
   ```

2. **Test Production Mode:**
   ```bash
   ENV=production python manage.py runserver 0.0.0.0:8081
   ```

3. **Make Changes:**
   - Modify code
   - Test locally
   - Server auto-reloads in development mode

4. **Stop Development:**
   ```bash
   # Ctrl+C to stop server
   deactivate  # Exit virtual environment
   ```

## Support

For issues or questions:
- Check the console output for error messages
- Verify virtual environment is activated
- Ensure all dependencies are installed
- Check that the correct Python version is being used

---

**Note:** This application integrates with the PackingChecklistAI symbolic inference engine to generate intelligent packing suggestions based on travel context, activities, and user preferences.
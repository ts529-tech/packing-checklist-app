# Packing Checklist Travel Planning Application

A comprehensive travel planning and packing assistance application with three integrated components for intelligent trip itinerary generation and personalized packing recommendations.

## 🚀 Quick Overview

This repository contains a multi-service travel application consisting of:

1. **ItineraryEvaluationTool** - Django REST API for multi-day trip planning
2. **PackingChecklistAI** - Symbolic AI system for intelligent packing recommendations  
3. **PackingWeb** - Django web application with interactive drag-and-drop interface

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Travel Planning System                    │
│  ┌──────────────────┐  ┌────────────────┐  ┌─────────────┐ │
│  │ ItineraryTool    │  │ PackingAI      │  │ PackingWeb  │ │
│  │ (Trip Planning)  │  │ (AI Engine)    │  │ (Web UI)    │ │
│  │ Port 8080        │  │ Rules Engine   │  │ Port 8081   │ │
│  └──────────────────┘  └────────────────┘  └─────────────┘ │
│                              │                              │
│                              ▼                              │
│                    ┌─────────────────┐                     │
│                    │  BigQuery       │                     │
│                    │  Analytics      │                     │
│                    └─────────────────┘                     │
└─────────────────────────────────────────────────────────────┘
```

## 🎯 Key Features

### Trip Planning
- **Multi-day itinerary generation** (1-7 days) with advanced algorithms
- **Greedy heuristic** and **Dynamic Programming** optimization
- **POI scheduling** with time constraints and category diversity
- **Google Cloud integration** for scalable data storage

### Packing Intelligence  
- **227 declarative rules** encoding travel expertise
- **378-item catalog** with TSA compliance flags
- **285 global destinations** with climate and electrical data
- **Forward-chaining inference** with priority-based execution
- **Multi-select support** for activities and special needs

### Interactive Web Interface
- **Drag-and-drop** packing list management
- **Real-time editing** with quantity adjustments
- **Rating system** with 4-dimension feedback
- **BigQuery analytics** for user behavior tracking
- **Responsive Bootstrap UI** with search functionality

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Google Cloud SDK (for production deployment)
- Virtual environment (shared across projects)

### Development Setup

1. **Set up virtual environment:**
```bash
source packingweb_env/bin/activate  # From root directory
```

2. **Start Trip Planning API:**
```bash
cd ItineraryEvaluationTool-main
python manage.py runserver 0.0.0.0:8080
```

3. **Start Packing Web App:**
```bash
cd packingweb
python manage.py runserver 0.0.0.0:8081
```

4. **Test the AI Engine:**
```bash
cd PackingChecklistAI-mb-check-1
python3 examples/full_demo.py
```

### Testing

Run comprehensive integration tests:
```bash
# Ensure both services are running first
python test_deployed_app.py
python test_browser_comprehensive.py
python test_drag_drop_interface.py
```

## 🌐 Deployment

### App Engine Deployment

Deploy the packing checklist to Google App Engine:

```bash
# Make executable and run deployment script
chmod +x deploy_packing_to_appengine.sh
./deploy_packing_to_appengine.sh [PROJECT_ID]
```

The script will:
- ✅ Set up Google Cloud project and enable APIs
- ✅ Prepare static files and dependencies  
- ✅ Deploy with versioned releases
- ✅ Provide testing commands and management URLs

### Manual Deployment

For manual deployment:
```bash
cd packingweb
gcloud app deploy app.yaml --quiet
```

## 📊 System Metrics

- **227 AI Rules** across 7 categories (regulatory, wellbeing, essential, contextual, activities, traveler, dependencies)
- **378 Items** in catalog with full metadata and TSA compliance
- **134 Pre-trip Tasks** with urgency levels and rich metadata
- **285 Global Destinations** with climate and electrical standards
- **100+ Test Scripts** covering integration, performance, and browser testing

## 🧪 Testing Infrastructure

### Core Integration Tests
- `test_deployed_app.py` - Main integration testing
- `test_form_comprehensive.py` - Form validation testing  
- `test_specific_scenarios.py` - Scenario-based testing

### Drag-and-Drop Tests
- `test_drag_drop_interface.py` - Full workflow testing
- `test_drag_drop_order_preservation.py` - Priority order testing
- `test_production_drag_drop.py` - Production environment testing

### Browser Automation
- `test_browser_comprehensive.py` - Complete user workflow
- `test_browser_p0.py` - P0 logic validation
- ChromeDriver integration for cross-browser testing

### Performance Testing
- `test_performance_optimization_suite.py` - Comprehensive performance
- `test_large_list_drag_drop.py` - Large checklist performance
- `test_virtual_scrolling_optimization.py` - UI optimization

## 🔧 Development

### Code Formatting
```bash
# Format code before commits
cd ItineraryEvaluationTool-main && black .
cd packingweb && black .
```

### Adding New Features

**New Packing Rules:**
```bash
cd PackingChecklistAI-mb-check-1/data/rules/
# Add YAML file - auto-compiles on next run
```

**New Trip Algorithms:**
```bash
cd ItineraryEvaluationTool-main/djangobackend/trip_planning/algorithms/
# Add algorithm file, update adapter layer
```

### Environment Modes

- **Development**: Local JSON files and config
- **Production**: Google Cloud Storage and BigQuery integration

## 📈 Analytics & Learning

All user interactions are tracked via BigQuery for:
- ✅ Rule effectiveness analysis
- ✅ User preference learning  
- ✅ Context matching optimization
- ✅ Performance monitoring

## 🏆 Research Context

This is **Stage 1** of a three-stage personalized packing system:

- **Stage 1** ✅ **Complete**: High-recall seed generation with symbolic AI
- **Stage 2** 🔄 **Planned**: Preference learning from user feedback  
- **Stage 3** 🔄 **Planned**: Constraint optimization for luggage limits

## 📄 Documentation

- **[CLAUDE.md](CLAUDE.md)** - Comprehensive development guide
- **[BROWSER_TESTING_README.md](BROWSER_TESTING_README.md)** - Browser testing setup
- **Individual project READMEs** in each component directory

## 🤝 Contributing

1. Follow the existing adapter architecture patterns
2. Use `black .` for code formatting
3. Add comprehensive tests for new features
4. Update relevant documentation

## 📞 Support

For deployment issues or questions, refer to:
- Component-specific README files
- CLAUDE.md for development guidance
- Test scripts for usage examples

---

**Built with Django, Python, Google Cloud, and lots of travel expertise! ✈️🧳**
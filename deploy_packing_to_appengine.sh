#!/bin/bash

# Deploy Packing Checklist to App Engine Script
# This script deploys only the packing checklist web application to Google App Engine

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${1:-flyenjoy-1052d}"  # Default project ID, can be overridden
REGION="us-central1"

echo -e "${BLUE}🧳 Deploying Packing Checklist to Google App Engine${NC}"
echo -e "${BLUE}Project ID: ${PROJECT_ID}${NC}"
echo -e "${BLUE}Region: ${REGION}${NC}"
echo ""

# Function to print section headers
print_section() {
    echo -e "${YELLOW}===============================================${NC}"
    echo -e "${YELLOW}$1${NC}"
    echo -e "${YELLOW}===============================================${NC}"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
print_section "Checking Prerequisites"

if ! command_exists gcloud; then
    echo -e "${RED}❌ gcloud CLI not found. Please install Google Cloud SDK first.${NC}"
    exit 1
fi

if ! command_exists python3; then
    echo -e "${RED}❌ python3 not found. Please install Python 3.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Authenticate and set project
print_section "Setting up Google Cloud Project"

echo "Setting project to: $PROJECT_ID"
gcloud config set project $PROJECT_ID

echo "Setting default region to: $REGION"
gcloud config set compute/region $REGION

# Check if user is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | head -n 1 > /dev/null; then
    echo -e "${YELLOW}⚠️  Not authenticated. Please authenticate:${NC}"
    gcloud auth login
fi

echo -e "${GREEN}✅ Google Cloud setup complete${NC}"

# Enable required APIs
print_section "Enabling Required APIs"

apis=(
    "appengine.googleapis.com"
    "cloudbuild.googleapis.com"
    "bigquery.googleapis.com"
)

for api in "${apis[@]}"; do
    echo "Enabling $api..."
    gcloud services enable $api --quiet
done

echo -e "${GREEN}✅ APIs enabled${NC}"

# Prepare PackingWeb deployment
print_section "Preparing PackingWeb for Deployment"

cd packingweb

# Verify app.yaml exists
if [ ! -f "app.yaml" ]; then
    echo -e "${RED}❌ app.yaml not found in packingweb directory${NC}"
    exit 1
fi

# Verify requirements.txt exists
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}❌ requirements.txt not found in packingweb directory${NC}"
    exit 1
fi

echo "Installing dependencies..."
pip install -r requirements.txt --quiet

echo "Collecting static files..."
ENV=production python manage.py collectstatic --noinput --clear || echo "Static files collection completed with warnings"

echo -e "${GREEN}✅ PackingWeb prepared for deployment${NC}"

# Deploy to App Engine
print_section "Deploying to App Engine"

echo -e "${BLUE}Deploying PackingWeb service...${NC}"

# Deploy with timestamp version
VERSION="v$(date +%Y%m%d-%H%M%S)"
gcloud app deploy app.yaml --quiet --version=$VERSION

cd ..

echo -e "${GREEN}✅ PackingWeb deployed successfully${NC}"

# Get service URL and provide information
print_section "Deployment Complete"

echo -e "${GREEN}🎉 Packing Checklist deployed successfully!${NC}"
echo ""
echo -e "${BLUE}Service Information:${NC}"

# Get the service URL
SERVICE_URL="https://packing-checklist-dot-${PROJECT_ID}.uc.r.appspot.com"

echo -e "🧳 Packing Checklist Web App: ${SERVICE_URL}"
echo -e "📱 Version deployed: ${VERSION}"
echo ""

echo -e "${BLUE}Test your deployment:${NC}"
echo -e "curl ${SERVICE_URL}/packing_checklist/"
echo ""
echo -e "curl -X POST ${SERVICE_URL}/packing_checklist/generate/ \\"
echo -e "  -H 'Content-Type: application/json' \\"
echo -e "  -d '{\"travel_type\": \"International\", \"destination\": \"Japan\", \"duration_days\": 5, \"purpose\": \"Leisure\", \"activities\": [\"sightseeing\"]}'"
echo ""

echo -e "${BLUE}Useful commands:${NC}"
echo -e "View logs: gcloud app logs tail -s packing-checklist"
echo -e "Open in browser: gcloud app browse -s packing-checklist"
echo -e "View versions: gcloud app versions list -s packing-checklist"
echo -e "Set traffic to new version: gcloud app services set-traffic packing-checklist --splits $VERSION=1"
echo ""

echo -e "${GREEN}🚀 Packing Checklist deployment completed successfully!${NC}"
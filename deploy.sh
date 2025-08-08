#!/bin/bash

# KYC Master Agent - Google Cloud Deployment Script
set -e

# Configuration
PROJECT_ID="aiartisans-7-ebdb"
SERVICE_NAME="kyc-master-agent"
REGION="us-central1"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 KYC Master Agent - Google Cloud Deployment${NC}"
echo "=============================================="
echo "Project ID: ${PROJECT_ID}"
echo "Service Name: ${SERVICE_NAME}"
echo "Region: ${REGION}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud CLI not found. Please install Google Cloud SDK first.${NC}"
    exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found. Please install Docker first.${NC}"
    exit 1
fi

# Set the project
echo -e "${YELLOW}📋 Setting project...${NC}"
gcloud config set project ${PROJECT_ID}

# Enable required APIs
echo -e "${YELLOW}🔧 Enabling required APIs...${NC}"
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Configure Docker to use gcloud as credential helper
echo -e "${YELLOW}🔐 Configuring Docker authentication...${NC}"
gcloud auth configure-docker

# Build and push the image
echo -e "${YELLOW}🏗️  Building Docker image...${NC}"
docker build -t ${IMAGE_NAME}:latest .

echo -e "${YELLOW}📤 Pushing image to Google Container Registry...${NC}"
docker push ${IMAGE_NAME}:latest

# Deploy to Cloud Run
echo -e "${YELLOW}🚀 Deploying to Google Cloud Run...${NC}"
gcloud run deploy ${SERVICE_NAME} \
  --image ${IMAGE_NAME}:latest \
  --platform managed \
  --region ${REGION} \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 3600 \
  --concurrency 10 \
  --max-instances 10 \
  --set-env-vars "GCP_PROJECT_ID=${PROJECT_ID},VERTEX_AI_MODEL=gemini-2.0-flash-001,DOCUMENT_AI_PROCESSOR=projects/332155889024/locations/us/processors/b5c3c355d08f8f8c" \
  --service-account kyc-service-account@${PROJECT_ID}.iam.gserviceaccount.com

# Get the service URL
SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} --platform managed --region ${REGION} --format 'value(status.url)')

echo ""
echo -e "${GREEN}✅ Deployment completed successfully!${NC}"
echo "=============================================="
echo -e "🌐 Service URL: ${GREEN}${SERVICE_URL}${NC}"
echo -e "📚 API Documentation: ${GREEN}${SERVICE_URL}/docs${NC}"
echo -e "💚 Health Check: ${GREEN}${SERVICE_URL}/health${NC}"
echo ""
echo "Test your deployed service:"
echo "curl ${SERVICE_URL}/health"
echo ""
echo -e "${YELLOW}Note: Make sure your service account has the necessary permissions:${NC}"
echo "- Document AI User"
echo "- Vertex AI User"
echo "- Storage Admin"
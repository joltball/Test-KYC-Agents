@echo off
REM KYC Master Agent - Google Cloud Deployment Script for Windows

REM Configuration
set PROJECT_ID=aiartisans-7-ebdb
set SERVICE_NAME=kyc-master-agent
set REGION=us-central1
set IMAGE_NAME=gcr.io/%PROJECT_ID%/%SERVICE_NAME%

echo.
echo 🚀 KYC Master Agent - Google Cloud Deployment
echo ==============================================
echo Project ID: %PROJECT_ID%
echo Service Name: %SERVICE_NAME%
echo Region: %REGION%
echo.

REM Check if gcloud is installed
gcloud version >nul 2>&1
if errorlevel 1 (
    echo ❌ gcloud CLI not found. Please install Google Cloud SDK first.
    exit /b 1
)

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker not found. Please install Docker first.
    exit /b 1
)

REM Set the project
echo 📋 Setting project...
gcloud config set project %PROJECT_ID%

REM Enable required APIs
echo 🔧 Enabling required APIs...
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable containerregistry.googleapis.com

REM Configure Docker to use gcloud as credential helper
echo 🔐 Configuring Docker authentication...
gcloud auth configure-docker

REM Build and push the image
echo 🏗️ Building Docker image...
docker build -t %IMAGE_NAME%:latest .

echo 📤 Pushing image to Google Container Registry...
docker push %IMAGE_NAME%:latest

REM Deploy to Cloud Run
echo 🚀 Deploying to Google Cloud Run...
gcloud run deploy %SERVICE_NAME% ^
  --image %IMAGE_NAME%:latest ^
  --platform managed ^
  --region %REGION% ^
  --allow-unauthenticated ^
  --memory 2Gi ^
  --cpu 2 ^
  --timeout 3600 ^
  --concurrency 10 ^
  --max-instances 10 ^
  --set-env-vars "GCP_PROJECT_ID=%PROJECT_ID%,VERTEX_AI_MODEL=gemini-2.0-flash-001,DOCUMENT_AI_PROCESSOR=projects/332155889024/locations/us/processors/b5c3c355d08f8f8c" ^
  --service-account kyc-service-account@%PROJECT_ID%.iam.gserviceaccount.com

REM Get the service URL
for /f "delims=" %%i in ('gcloud run services describe %SERVICE_NAME% --platform managed --region %REGION% --format "value(status.url)"') do set SERVICE_URL=%%i

echo.
echo ✅ Deployment completed successfully!
echo ==============================================
echo 🌐 Service URL: %SERVICE_URL%
echo 📚 API Documentation: %SERVICE_URL%/docs
echo 💚 Health Check: %SERVICE_URL%/health
echo.
echo Test your deployed service:
echo curl %SERVICE_URL%/health
echo.
echo Note: Make sure your service account has the necessary permissions:
echo - Document AI User
echo - Vertex AI User
echo - Storage Admin
pause
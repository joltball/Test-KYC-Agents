@echo off
REM Google Cloud SDK Setup and Configuration Script

echo.
echo 🌩️  Google Cloud SDK Setup for KYC Master Agent
echo ================================================
echo.

REM Check if gcloud is installed
echo 📋 Checking Google Cloud SDK installation...
gcloud version >nul 2>&1
if errorlevel 1 (
    echo ❌ Google Cloud SDK not found in PATH
    echo.
    echo Please complete the installation:
    echo 1. Run GoogleCloudSDKInstaller.exe (should be running now)
    echo 2. Follow the installation wizard
    echo 3. Choose "Yes" to add gcloud to PATH
    echo 4. Run this script again after installation
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Google Cloud SDK found
    gcloud version
    echo.
)

REM Initialize gcloud
echo 🔧 Initializing Google Cloud SDK...
echo This will open a browser for authentication
pause
gcloud init

echo.
echo 📋 Setting up project configuration...
echo Current configuration:
gcloud config list
echo.

REM Set the project
echo 🎯 Setting project to aiartisans-7-ebdb...
gcloud config set project aiartisans-7-ebdb

REM Enable required APIs
echo 🔧 Enabling required Google Cloud APIs...
echo This may take a few minutes...

gcloud services enable run.googleapis.com
echo ✅ Cloud Run API enabled

gcloud services enable cloudbuild.googleapis.com  
echo ✅ Cloud Build API enabled

gcloud services enable containerregistry.googleapis.com
echo ✅ Container Registry API enabled

gcloud services enable documentai.googleapis.com
echo ✅ Document AI API enabled

gcloud services enable aiplatform.googleapis.com
echo ✅ AI Platform API enabled

gcloud services enable storage.googleapis.com
echo ✅ Cloud Storage API enabled

echo.
echo 🔐 Configuring Docker authentication...
gcloud auth configure-docker

echo.
echo ✅ Google Cloud SDK setup completed!
echo ==========================================
echo.
echo 📊 Current configuration:
gcloud config list
echo.
echo 🚀 You can now deploy your KYC service with:
echo    deploy.bat
echo.
echo 🧪 Or test locally first with:
echo    docker-compose up --build
echo.
pause
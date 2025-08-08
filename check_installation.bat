@echo off
REM Quick script to check if Google Cloud SDK is properly installed

echo.
echo 🔍 Checking Google Cloud SDK Installation
echo ========================================
echo.

REM Check if gcloud is in PATH
echo 1. Checking if gcloud command is available...
gcloud version >nul 2>&1
if errorlevel 1 (
    echo ❌ gcloud command not found in PATH
    echo.
    echo Solutions:
    echo - Make sure the installer completed successfully
    echo - Restart your command prompt/terminal
    echo - Add Google Cloud SDK to your PATH manually
    echo.
    echo Default installation path is usually:
    echo C:\Users\%USERNAME%\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin
    echo.
) else (
    echo ✅ gcloud command found
    echo.
    echo 📊 Version information:
    gcloud version
    echo.
    
    echo 2. Checking authentication status...
    gcloud auth list
    echo.
    
    echo 3. Checking current project...
    gcloud config get-value project
    echo.
    
    echo 4. Checking enabled APIs...
    gcloud services list --enabled --filter="name:run.googleapis.com OR name:cloudbuild.googleapis.com OR name:documentai.googleapis.com" --format="value(name)" 2>nul
    echo.
    
    echo ✅ Google Cloud SDK is properly installed and configured!
    echo.
    echo Ready to deploy your KYC service! Run:
    echo    deploy.bat
)

echo.
pause
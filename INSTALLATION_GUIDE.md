# Complete Installation Guide for KYC Master Agent Deployment

## ✅ **Current Status:**
- ✅ **Google Cloud SDK**: Installed and configured
- ✅ **Project**: Set to `aiartisans-7-ebdb`
- ✅ **APIs**: Cloud Run, Cloud Build, Container Registry enabled
- ✅ **Authentication**: Configured
- ❌ **Docker**: Not installed (required for deployment)

## 🐳 **Step 1: Install Docker**

### **Option A: Docker Desktop (Recommended)**
1. Download Docker Desktop for Windows:
   - Visit: https://www.docker.com/products/docker-desktop
   - Click "Download for Windows"
   - Run the installer: `Docker Desktop Installer.exe`
   - Follow installation wizard
   - **Important**: Enable WSL 2 integration when prompted

2. After installation:
   - Start Docker Desktop
   - Wait for Docker engine to start (system tray icon turns green)
   - Open new command prompt and test: `docker --version`

### **Option B: Alternative - Use Google Cloud Build**
If you prefer not to install Docker locally, you can deploy directly using Cloud Build:
```bash
gcloud builds submit --tag gcr.io/aiartisans-7-ebdb/kyc-master-agent
```

## 🚀 **Step 2: Deploy Your KYC Service**

### **After Docker is installed:**
```bash
# Quick deployment
deploy.bat

# Or manual steps:
docker build -t gcr.io/aiartisans-7-ebdb/kyc-master-agent .
docker push gcr.io/aiartisans-7-ebdb/kyc-master-agent
gcloud run deploy kyc-master-agent --image gcr.io/aiartisans-7-ebdb/kyc-master-agent
```

## 🔧 **Current Google Cloud Configuration:**

✅ **Account**: `argo-e5c5eb@gc-trial-0041.orgtrials.ongcp.co`  
✅ **Project**: `aiartisans-7-ebdb`  
✅ **Region**: `us-central1`  
✅ **APIs Enabled**:
- Cloud Run API
- Cloud Build API  
- Container Registry API
- Document AI API (already enabled)
- AI Platform API (already enabled)

## 🧪 **Testing Your Setup:**

### **Test Google Cloud SDK:**
```bash
# Run this to verify everything is working:
check_installation.bat
```

### **Test After Docker Installation:**
```bash
# Local testing:
docker-compose up --build

# Quick deployment test:
deploy.bat
```

## ⚡ **Quick Deploy Options:**

### **Option 1: With Docker (Full Control)**
1. Install Docker Desktop
2. Run: `deploy.bat`
3. Service will be deployed to Cloud Run

### **Option 2: Without Docker (Cloud Build)**
1. Run: `gcloud builds submit --config cloudbuild.yaml`
2. Service builds and deploys automatically

### **Option 3: Use Cloud Shell (Browser-based)**
1. Go to: https://console.cloud.google.com
2. Click Cloud Shell icon (top right)
3. Upload your project files
4. Run deployment commands in cloud shell

## 📊 **What Happens During Deployment:**

1. **Docker Build**: Creates container image with your KYC service
2. **Push to Registry**: Uploads image to Google Container Registry
3. **Deploy to Cloud Run**: Creates scalable HTTPS service
4. **Service URL**: You get a public HTTPS URL for your API

## 🌐 **After Deployment:**

Your KYC service will be available at:
```
https://kyc-master-agent-[random-hash]-uc.a.run.app
```

With endpoints:
- `GET /health` - Health check
- `POST /kyc/process` - Start KYC processing
- `GET /kyc/status/{job_id}` - Check processing status
- `GET /docs` - API documentation

## 🔄 **Next Steps:**

1. **Install Docker** (if not using Cloud Build option)
2. **Run deployment**: `deploy.bat`
3. **Test the deployed service**
4. **Integrate with your frontend application**

## 📞 **Need Help?**

Run these diagnostic scripts:
- `check_installation.bat` - Verify Google Cloud setup
- `quick_test.py` - Test local service
- `deploy.bat` - Deploy to Google Cloud

Your Google Cloud SDK is ready! Install Docker to proceed with deployment. 🎉
# KYC Master Agent - Docker & Google Cloud Deployment Guide

## 🚀 Overview

This guide will help you deploy your KYC Master Agent as a Docker container on Google Cloud Run.

## 📋 Prerequisites

1. **Google Cloud SDK** installed and configured
2. **Docker** installed and running
3. **Google Cloud Project** with billing enabled
4. **Service Account** with required permissions

## 🔧 Required Google Cloud Permissions

Your service account needs these IAM roles:
- `Document AI User`
- `Vertex AI User` 
- `Storage Admin`
- `Service Account User`

## 🏗️ Deployment Options

### Option 1: Quick Deployment (Windows)
```bash
deploy.bat
```

### Option 2: Quick Deployment (Linux/Mac)
```bash
chmod +x deploy.sh
./deploy.sh
```

### Option 3: Manual Deployment

#### Step 1: Build Docker Image
```bash
docker build -t gcr.io/aiartisans-7-ebdb/kyc-master-agent:latest .
```

#### Step 2: Push to Google Container Registry
```bash
gcloud auth configure-docker
docker push gcr.io/aiartisans-7-ebdb/kyc-master-agent:latest
```

#### Step 3: Deploy to Cloud Run
```bash
gcloud run deploy kyc-master-agent \
  --image gcr.io/aiartisans-7-ebdb/kyc-master-agent:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 3600 \
  --set-env-vars "GCP_PROJECT_ID=aiartisans-7-ebdb,VERTEX_AI_MODEL=gemini-2.0-flash-001"
```

### Option 4: Cloud Build (Automated CI/CD)
```bash
gcloud builds submit --config cloudbuild.yaml .
```

## 🧪 Local Docker Testing

### Test locally with Docker Compose:
```bash
# Copy your environment variables
cp .env.example .env
# Edit .env with your configuration

# Start the service
docker-compose up --build
```

### Test locally with Docker:
```bash
# Build the image
docker build -t kyc-service .

# Run the container
docker run -p 8080:8080 \
  -v $(pwd)/aiartisans-7-ebdb-decfc6a54617.json:/app/credentials/service-account.json:ro \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/credentials/service-account.json \
  -e GCP_PROJECT_ID=aiartisans-7-ebdb \
  kyc-service
```

## 📊 Container Configuration

### Resource Limits:
- **Memory**: 2GB
- **CPU**: 2 cores
- **Timeout**: 3600 seconds (1 hour)
- **Concurrency**: 10 requests
- **Max Instances**: 10

### Environment Variables:
- `GCP_PROJECT_ID`: Your Google Cloud Project ID
- `VERTEX_AI_MODEL`: AI model name (gemini-2.0-flash-001)
- `DOCUMENT_AI_PROCESSOR`: Document AI processor path
- `PORT`: Service port (8080 for Cloud Run)

## 🌐 Service Endpoints

After deployment, your service will be available at:
- **Service**: `https://kyc-master-agent-[hash]-uc.a.run.app`
- **Health**: `/health`
- **API Docs**: `/docs`
- **Process KYC**: `POST /kyc/process`
- **Check Status**: `GET /kyc/status/{job_id}`

## 🔒 Security Features

- Non-root user in container
- Read-only credential mounting
- Service account authentication
- HTTPS termination by Cloud Run
- Request timeout limits

## 📈 Monitoring & Logging

View logs and metrics:
```bash
# View logs
gcloud logs read --service kyc-master-agent

# Monitor performance
gcloud run services describe kyc-master-agent --region us-central1
```

## 🧩 Integration Example

```javascript
// Frontend integration with deployed service
const SERVICE_URL = 'https://your-service-url';

const processKYC = async (customerId, gcsPath) => {
  const response = await fetch(`${SERVICE_URL}/kyc/process`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      customer_id: customerId,
      gcs_folder_path: gcsPath
    })
  });
  
  const {job_id} = await response.json();
  return job_id;
};

const checkStatus = async (jobId) => {
  const response = await fetch(`${SERVICE_URL}/kyc/status/${jobId}`);
  return response.json();
};
```

## ⚠️ Troubleshooting

### Common Issues:

1. **Build Fails**: Check Dockerfile and requirements.txt
2. **Deploy Fails**: Verify IAM permissions and quotas
3. **Service Unhealthy**: Check container logs and health endpoint
4. **Authentication Errors**: Verify service account configuration

### Debug Commands:
```bash
# Check deployment status
gcloud run services describe kyc-master-agent --region us-central1

# View recent logs
gcloud logs read --service kyc-master-agent --limit 50

# Test local container
docker run -it kyc-service /bin/bash
```

## 🎯 Production Checklist

- [ ] Service account has minimal required permissions
- [ ] Environment variables are configured
- [ ] Health check endpoint responds
- [ ] API documentation is accessible
- [ ] Resource limits are appropriate
- [ ] Monitoring and alerting configured
- [ ] SSL/TLS certificates valid

## 💡 Performance Tips

1. **Cold Start**: First request may take 30-60 seconds
2. **Concurrent Requests**: Service handles up to 10 concurrent KYC jobs
3. **Scaling**: Auto-scales based on request volume
4. **Timeout**: Long-running KYC jobs (2-5 minutes per customer)

Your KYC Master Agent is now ready for production deployment! 🎉
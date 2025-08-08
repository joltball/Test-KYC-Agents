# Google Cloud Credentials Setup Guide

This guide shows you exactly where to configure your Google Cloud credentials for the KYC Agents system.

## Step 1: Create Service Account Key (JSON File)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project
3. Navigate to **IAM & Admin > Service Accounts**
4. Create a new service account or use existing one
5. Assign these roles:
   - **Storage Admin**
   - **Document AI User** 
   - **Vertex AI User**
6. Download the JSON key file
7. **Save it to this project directory** as `service-account-key.json`

## Step 2: Update Environment Configuration

### Option A: Using .env file (Recommended)

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` file with your credentials:

```bash
# Google Cloud Platform Configuration
GCP_PROJECT_ID=###configinfo###
GCP_REGION=us-central1
DOCUMENT_AI_PROCESSOR=###configinfo###
GCS_CREDENTIALS_PATH=./service-account-key.json

# Vertex AI Configuration  
VERTEX_AI_PROJECT_ID=###configinfo###
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_MODEL=gemini-1.5-pro
VERTEX_AI_MAX_TOKENS=1000
VERTEX_AI_TEMPERATURE=0.1

# Processing Configuration
MAX_CONCURRENT_DOCS=5
MAX_CONCURRENT_CUSTOMERS=10
BATCH_SIZE=5

# Feature Flags
CONFLICT_RESOLUTION_ENABLED=true
ENHANCE_WITH_VERTEX_AI=true
ENABLE_CACHING=true

# Thresholds
CONFIDENCE_THRESHOLD=0.7

# Timeouts (seconds)
DOCUMENT_PROCESSING_TIMEOUT=300
VERTEX_AI_REQUEST_TIMEOUT=60
GCS_OPERATION_TIMEOUT=120

# Logging
LOG_LEVEL=INFO
LOG_FILE_PATH=kyc_agents.log
```

### Option B: Using System Environment Variables

Set these environment variables in your system:

**Windows (Command Prompt):**
```cmd
set GCP_PROJECT_ID=###configinfo###
set VERTEX_AI_PROJECT_ID=###configinfo###
set DOCUMENT_AI_PROCESSOR=###configinfo###
set GCS_CREDENTIALS_PATH=./service-account-key.json
set GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json
```

**Windows (PowerShell):**
```powershell
$env:GCP_PROJECT_ID="###configinfo###"
$env:VERTEX_AI_PROJECT_ID="###configinfo###"
$env:DOCUMENT_AI_PROCESSOR="###configinfo###"
$env:GCS_CREDENTIALS_PATH="./service-account-key.json"
$env:GOOGLE_APPLICATION_CREDENTIALS="./service-account-key.json"
```

**Linux/Mac:**
```bash
export GCP_PROJECT_ID="###configinfo###"
export VERTEX_AI_PROJECT_ID="###configinfo###"  
export DOCUMENT_AI_PROCESSOR="###configinfo###"
export GCS_CREDENTIALS_PATH="./service-account-key.json"
export GOOGLE_APPLICATION_CREDENTIALS="./service-account-key.json"
```

## Step 3: Required Information to Collect

You need to gather these specific values from your Google Cloud Console:

### 1. Project ID
- Go to: [Google Cloud Console Dashboard](https://console.cloud.google.com/)
- Your project ID is shown at the top
- Format: `my-project-12345`
- **Replace `###configinfo###` with your actual project ID**

### 2. Document AI Processor ID
- Go to: [Document AI Console](https://console.cloud.google.com/ai/document-ai/processors)
- Create a new **Form Parser** processor if you don't have one
- Click on your processor name
- Copy the full processor resource name
- Format: `projects/YOUR_PROJECT_ID/locations/us/processors/PROCESSOR_ID`
- **Replace `###configinfo###` with your full processor resource name**

### 3. Service Account JSON File Path
- After downloading your service account key, place it in the project root
- **Replace `###configinfo###` with the actual path to your JSON file**
- Example: `./service-account-key.json` or `C:/path/to/your/key.json`

## Step 4: File Structure After Setup

Your project should look like this:

```
Test KYC Agents/
├── service-account-key.json     # ← Your downloaded key file
├── .env                         # ← Your configured environment file
├── master_agent.py
├── agents/
│   ├── document_scanner_agent.py
│   ├── data_consolidator_agent.py
│   ├── gap_analysis_agent.py
│   └── profile_generation_agent.py
├── config.py
├── requirements.txt
├── example_usage.py
└── README.md
```

## Step 5: Test Your Configuration

Run the configuration validation:

```bash
python example_usage.py
```

Select option 3 (Configuration validation only) to verify everything is set up correctly.

## Security Best Practices

### 1. Protect Your Credentials
- **Never commit** `service-account-key.json` to version control
- **Never commit** `.env` file to version control  
- Add both to your `.gitignore` file

### 2. Minimal Permissions
Ensure your service account has only the required permissions:
- **Storage Admin** (for GCS access)
- **Document AI User** (for document processing)
- **Vertex AI User** (for AI analysis)

### 3. Credential File Security
- Set appropriate file permissions on your credential files
- Store credentials in a secure location
- Rotate service account keys regularly

## Troubleshooting

### Common Issues:

1. **"Authentication failed"**
   - Verify `GOOGLE_APPLICATION_CREDENTIALS` points to valid JSON file
   - Check file permissions and path

2. **"Project not found"**
   - Verify `GCP_PROJECT_ID` is correct
   - Ensure you have access to the project

3. **"API not enabled"**
   - Enable required APIs in Google Cloud Console:
     - Cloud Storage API
     - Document AI API  
     - Vertex AI API

4. **"Access denied"**
   - Verify service account has required roles
   - Check IAM permissions in Google Cloud Console

## Example Configuration Values

Here's what your final configuration might look like:

```bash
# Example values (replace with your actual values)
GCP_PROJECT_ID=my-kyc-project-12345
VERTEX_AI_PROJECT_ID=my-kyc-project-12345
DOCUMENT_AI_PROCESSOR=projects/my-kyc-project-12345/locations/us/processors/abc123def456
GCS_CREDENTIALS_PATH=./my-service-account-key.json
GOOGLE_APPLICATION_CREDENTIALS=./my-service-account-key.json
```

## Next Steps

After configuration:
1. Test with `python example_usage.py`
2. Create a GCS bucket for your documents
3. Upload test KYC documents
4. Run the full processing example

For questions, refer to the main README.md or troubleshooting section.
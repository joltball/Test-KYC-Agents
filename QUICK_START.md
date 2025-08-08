# Quick Start Guide - KYC Agents

Follow these steps to get your KYC Agents system running with your Google Cloud account.

## Prerequisites ✅

- [ ] Google Cloud Platform account with billing enabled
- [ ] Python 3.8+ installed
- [ ] Git installed

## Step-by-Step Setup

### 1. Clone and Install 📥

```bash
git clone <your-repo-url>
cd "Test KYC Agents"
pip install -r requirements.txt
```

### 2. Google Cloud Setup 🔧

#### Enable APIs in Google Cloud Console:
- Go to [API Library](https://console.cloud.google.com/apis/library)
- Enable these 3 APIs:
  - **Cloud Storage API**
  - **Document AI API** 
  - **Vertex AI API**

#### Create Document AI Processor:
- Go to [Document AI Console](https://console.cloud.google.com/ai/document-ai/processors)
- Click **Create Processor**
- Choose **Form Parser**
- Select region (e.g., `us`)
- Note the full processor name (you'll need this)

#### Create Service Account:
- Go to [IAM & Admin > Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts)
- Click **Create Service Account**
- Add these roles:
  - **Storage Admin**
  - **Document AI User**
  - **Vertex AI User**
- Generate and download JSON key
- **Save the JSON file as `service-account-key.json` in your project root**

### 3. Configure Credentials 🔐

```bash
# Copy the template
cp .env.example .env
```

Edit the `.env` file and replace `###configinfo###` with your values:

```bash
# Your Google Cloud Project ID (find in GCP Console dashboard)
GCP_PROJECT_ID=###configinfo###

# Your Document AI processor (copy from Document AI console)
DOCUMENT_AI_PROCESSOR=###configinfo###

# Your Vertex AI project (usually same as GCP_PROJECT_ID)
VERTEX_AI_PROJECT_ID=###configinfo###

# Path to your service account JSON file
GCS_CREDENTIALS_PATH=./service-account-key.json
```

**Example of what it should look like:**
```bash
GCP_PROJECT_ID=my-kyc-project-123456
DOCUMENT_AI_PROCESSOR=projects/my-kyc-project-123456/locations/us/processors/abc123def456
VERTEX_AI_PROJECT_ID=my-kyc-project-123456
GCS_CREDENTIALS_PATH=./service-account-key.json
```

### 4. Create GCS Bucket 🪣

```bash
# Using gcloud CLI (if installed)
gsutil mb gs://your-kyc-bucket-name

# Or create through web console:
# https://console.cloud.google.com/storage/browser
```

### 5. Test Configuration ✅

```bash
python example_usage.py
# Select option 3 for "Configuration validation only"
```

You should see:
```
✅ Configuration validation passed
GCP Project ID: my-kyc-project-123456
Vertex AI Project ID: my-kyc-project-123456
...
```

### 6. Upload Test Documents 📄

Create this folder structure in your GCS bucket:
```
your-kyc-bucket/
└── customers/
    └── CUST_001/
        └── documents/
            ├── passport.pdf
            ├── bank_statement.pdf
            └── utility_bill.pdf
```

### 7. Run Your First KYC Processing 🚀

```bash
python example_usage.py
# Select option 1 for "Single customer processing"
```

## File Checklist 📋

Make sure you have these files configured:

- [ ] `service-account-key.json` - Your GCP service account key
- [ ] `.env` - Environment variables with your settings
- [ ] Documents in GCS bucket at `gs://your-bucket/customers/CUST_001/documents/`

## Common Values You Need 🎯

| Field | Where to Find | Example |
|-------|---------------|---------|
| **GCP_PROJECT_ID** | GCP Console Dashboard | `my-kyc-project-123456` |
| **DOCUMENT_AI_PROCESSOR** | Document AI Console | `projects/my-project/locations/us/processors/abc123` |
| **VERTEX_AI_PROJECT_ID** | Usually same as GCP_PROJECT_ID | `my-kyc-project-123456` |
| **GCS Bucket Path** | Your bucket name | `gs://my-kyc-bucket/customers/CUST_001/documents/` |

## Troubleshooting 🔧

### Issue: "Authentication failed"
**Solution:** Check that `service-account-key.json` exists and path is correct in `.env`

### Issue: "API not enabled"  
**Solution:** Enable the 3 required APIs in GCP Console

### Issue: "No documents found"
**Solution:** Verify GCS bucket path format: `gs://bucket-name/folder/`

### Issue: "Quota exceeded"
**Solution:** Check Vertex AI quotas in GCP Console, try different region

## Next Steps 🎉

Once everything is working:

1. **Process Real Documents:** Upload your KYC documents to GCS
2. **Batch Processing:** Try the batch processing example
3. **Customize Agents:** Modify agents for your specific requirements
4. **Production Setup:** Configure proper logging and monitoring

## Support 💬

- Check `CREDENTIAL_SETUP.md` for detailed credential configuration
- Review `README.md` for full system documentation
- See `example_usage.py` for more usage examples

---
**🔒 Security Note:** Never commit your `service-account-key.json` or `.env` files to version control!
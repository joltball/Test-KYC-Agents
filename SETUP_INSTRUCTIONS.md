# ⚡ IMMEDIATE SETUP REQUIRED

Your KYC Agents system is **almost ready**, but you need to complete these 2 steps:

## 🔧 Step 1: Update .env File

Open the `.env` file in your project and **replace these 3 lines**:

### CURRENT (in your .env file):
```bash
GCP_PROJECT_ID=###configinfo###
DOCUMENT_AI_PROCESSOR=###configinfo###
VERTEX_AI_PROJECT_ID=###configinfo###
```

### REPLACE WITH (your actual values):
```bash
GCP_PROJECT_ID=your-actual-project-id-here
DOCUMENT_AI_PROCESSOR=projects/your-actual-project-id/locations/us/processors/your-processor-id
VERTEX_AI_PROJECT_ID=your-actual-project-id-here
```

## 📋 How to Get Your Values:

### 1. **GCP_PROJECT_ID** 
- Go to: https://console.cloud.google.com/
- Your project ID is shown in the top navigation bar
- Example: `my-kyc-project-123456`

### 2. **VERTEX_AI_PROJECT_ID**
- Usually the **same** as your GCP_PROJECT_ID
- Example: `my-kyc-project-123456`

### 3. **DOCUMENT_AI_PROCESSOR**
- Go to: https://console.cloud.google.com/ai/document-ai/processors
- If you don't have a processor, create one:
  - Click "Create Processor"
  - Choose "Form Parser"
  - Select region (e.g., "us")
  - Click Create
- Click on your processor name
- Copy the full resource name from the processor details
- Example: `projects/my-kyc-project-123456/locations/us/processors/1a2b3c4d5e6f7890`

## 🔐 Step 2: Add Service Account Key

1. **Download Service Account Key:**
   - Go to: https://console.cloud.google.com/iam-admin/serviceaccounts
   - Create a service account (or use existing one) with these roles:
     - **Storage Admin**
     - **Document AI User**
     - **Vertex AI User**
   - Click on the service account → Keys → Add Key → Create New Key → JSON
   - Download the JSON file

2. **Save the JSON file:**
   - **Rename** the downloaded file to `service-account-key.json`
   - **Place it** in your project root directory (same folder as this file)

## ✅ Step 3: Test Your Setup

Run this command to verify everything is working:

```bash
python test_config.py
```

You should see:
```
[SUCCESS] Configuration validation PASSED
[SUCCESS] Service account key file found
[SUCCESS] SETUP COMPLETE! You can now run the KYC processing system.
```

## 🚀 Step 4: Run the System

Once setup is complete, you can run:

```bash
python example_usage.py
```

And select option 3 to validate your configuration, or option 1 to start processing documents.

## 📁 Final File Structure

Your project should look like this:
```
Test KYC Agents/
├── service-account-key.json    ← Your downloaded JSON key
├── .env                        ← Updated with your actual values
├── test_config.py             ← Run this to test
├── example_usage.py           ← Main application
└── ... (other files)
```

## 🆘 If You Need Help

1. **Can't find your project ID?** It's in the Google Cloud Console dashboard
2. **Can't create Document AI processor?** Make sure Document AI API is enabled
3. **Service account permissions?** You need: Storage Admin + Document AI User + Vertex AI User
4. **Still having issues?** Run `python test_config.py` to see detailed error messages

---

**⚠️ Security Note:** Never commit `service-account-key.json` to version control!
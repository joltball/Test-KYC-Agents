#!/usr/bin/env python3
"""
Simple test script to validate configuration without user interaction.
"""
import os
from dotenv import load_dotenv
from config import get_config, kyc_config

def test_configuration():
    """Test configuration loading."""
    print("Testing KYC Agents Configuration")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    print("1. Environment Variables:")
    print(f"   GCP_PROJECT_ID: {os.getenv('GCP_PROJECT_ID', 'NOT SET')}")
    print(f"   VERTEX_AI_PROJECT_ID: {os.getenv('VERTEX_AI_PROJECT_ID', 'NOT SET')}")
    print(f"   DOCUMENT_AI_PROCESSOR: {os.getenv('DOCUMENT_AI_PROCESSOR', 'NOT SET')[:50]}...")
    print(f"   GCS_CREDENTIALS_PATH: {os.getenv('GCS_CREDENTIALS_PATH', 'NOT SET')}")
    
    print("\n2. Loaded Configuration:")
    config = get_config()
    print(f"   GCP Project ID: {config.get('gcp_project_id', 'NOT SET')}")
    print(f"   Vertex AI Project: {config.get('vertex_ai_project_id', 'NOT SET')}")
    print(f"   Vertex AI Location: {config.get('vertex_ai_location', 'NOT SET')}")
    print(f"   Vertex AI Model: {config.get('vertex_ai_model', 'NOT SET')}")
    print(f"   Document AI Processor: {config.get('document_ai_processor', 'NOT SET')[:50]}...")
    print(f"   Credentials Path: {config.get('gcs_credentials_path', 'NOT SET')}")
    
    print("\n3. Configuration Validation:")
    is_valid = kyc_config.validate_config()
    if is_valid:
        print("   [SUCCESS] Configuration validation PASSED")
        print("   All required fields are configured!")
    else:
        print("   [ERROR] Configuration validation FAILED")
        print("   Please update your .env file with actual values!")
        print("\n   You need to replace these placeholders in .env:")
        print("   - GCP_PROJECT_ID=###configinfo###")
        print("   - DOCUMENT_AI_PROCESSOR=###configinfo###") 
        print("   - VERTEX_AI_PROJECT_ID=###configinfo###")
        print("\n   With your actual Google Cloud values:")
        print("   - GCP_PROJECT_ID=your-actual-project-id")
        print("   - DOCUMENT_AI_PROCESSOR=projects/your-project/locations/us/processors/your-processor-id")
        print("   - VERTEX_AI_PROJECT_ID=your-actual-project-id")
    
    print("\n4. Service Account Key Check:")
    credentials_path = config.get('gcs_credentials_path', './service-account-key.json')
    if os.path.exists(credentials_path):
        print(f"   [SUCCESS] Service account key file found: {credentials_path}")
    else:
        print(f"   [ERROR] Service account key file NOT found: {credentials_path}")
        print("   Please download your service account JSON key and save it as 'service-account-key.json'")
    
    print("\n5. Required Google Cloud APIs:")
    print("   Make sure these APIs are enabled in your GCP project:")
    print("   - Cloud Storage API")
    print("   - Document AI API") 
    print("   - Vertex AI API")
    
    print("\n" + "=" * 50)
    
    if is_valid and os.path.exists(credentials_path):
        print("[SUCCESS] SETUP COMPLETE! You can now run the KYC processing system.")
        return True
    else:
        print("[ERROR] SETUP INCOMPLETE. Please follow the steps above to complete configuration.")
        return False

if __name__ == "__main__":
    test_configuration()
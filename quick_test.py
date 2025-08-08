#!/usr/bin/env python3
"""
Quick test to verify KYC service is working
Run this AFTER starting the service with: python kyc_service.py
"""
import requests
import json
import time

def test_service_quick():
    """Quick test of the service."""
    print("QUICK KYC SERVICE TEST")
    print("=" * 30)
    
    base_url = "http://localhost:8001"
    
    try:
        # Test 1: Health check
        print("1. Testing health check...")
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"   [SUCCESS] Service is healthy")
            print(f"   Status: {health['status']}")
            print(f"   Project: {health['components']['gcp_project']}")
        else:
            print(f"   [ERROR] Health check failed: {response.status_code}")
            return False
        
        # Test 2: Start KYC processing
        print("\n2. Testing KYC processing request...")
        payload = {
            "customer_id": "QUICK_TEST_001",
            "gcs_folder_path": "gs://aiartisans-7-cloud-storage/kyc-documents/drive-download-20250808T133605Z-1-001/CUST001_CASE001/",
            "existing_customer_profile": None
        }
        
        response = requests.post(f"{base_url}/kyc/process", json=payload, timeout=10)
        if response.status_code == 200:
            result = response.json()
            job_id = result["job_id"]
            print(f"   [SUCCESS] KYC processing started")
            print(f"   Job ID: {job_id}")
            print(f"   Estimated time: {result.get('estimated_completion_time', 'Unknown')}")
        else:
            print(f"   [ERROR] KYC processing failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        # Test 3: Check job status
        print("\n3. Checking job status...")
        response = requests.get(f"{base_url}/kyc/status/{job_id}", timeout=5)
        if response.status_code == 200:
            status = response.json()
            print(f"   [SUCCESS] Job status retrieved")
            print(f"   Status: {status['status']}")
            print(f"   Progress: {status['progress'] * 100:.1f}%")
            print(f"   Message: {status['message']}")
        else:
            print(f"   [ERROR] Status check failed: {response.status_code}")
            return False
        
        # Test 4: List jobs
        print("\n4. Listing recent jobs...")
        response = requests.get(f"{base_url}/kyc/jobs?limit=5", timeout=5)
        if response.status_code == 200:
            jobs = response.json()
            print(f"   [SUCCESS] Found {jobs['total']} total jobs")
            print(f"   Recent jobs: {len(jobs['jobs'])}")
        else:
            print(f"   [ERROR] Jobs list failed: {response.status_code}")
            return False
        
        print("\n" + "=" * 30)
        print("[SUCCESS] All quick tests passed!")
        print("")
        print("Your KYC service is working correctly.")
        print("The processing job will continue in the background.")
        print(f"Check status at: {base_url}/kyc/status/{job_id}")
        print(f"API docs at: {base_url}/docs")
        print("Note: Service is running on port 8001 (not 8000 which has another app)")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to service at http://localhost:8001")
        print("")
        print("Please start the service first with:")
        print("   python kyc_service.py")
        print("")
        print("Then run this test again.")
        return False
        
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_service_quick()
    if not success:
        exit(1)
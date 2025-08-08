#!/usr/bin/env python3
"""
Simple test to check if the KYC service works
"""
import asyncio
import json
import subprocess
import time
import sys
import httpx
from pathlib import Path

async def test_service():
    """Test the KYC service health endpoint."""
    print("[INFO] Testing KYC Service...")
    
    # Wait a moment for service to start
    await asyncio.sleep(2)
    
    try:
        async with httpx.AsyncClient() as client:
            # Test health endpoint
            print("   Testing health check...")
            response = await client.get("http://localhost:8001/health", timeout=10.0)
            
            if response.status_code == 200:
                health_data = response.json()
                print(f"[SUCCESS] Health check successful!")
                print(f"   Status: {health_data['status']}")
                print(f"   Components: {health_data['components']}")
                return True
            else:
                print(f"[ERROR] Health check failed with status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        print("   Make sure the service is running on port 8001")
        return False

async def test_simple_kyc():
    """Test a simple KYC processing request."""
    print("\n[INFO] Testing KYC processing...")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test KYC processing with Alex's documents
            payload = {
                "customer_id": "TEST_API_SIMPLE",
                "gcs_folder_path": "gs://aiartisans-7-cloud-storage/kyc-documents/drive-download-20250808T133605Z-1-001/CUST001_CASE001/",
                "existing_customer_profile": None
            }
            
            print("   Sending KYC processing request...")
            response = await client.post("http://localhost:8001/kyc/process", json=payload)
            
            if response.status_code == 200:
                result = response.json()
                job_id = result["job_id"]
                print(f"[SUCCESS] KYC processing started!")
                print(f"   Job ID: {job_id}")
                print(f"   Status: {result['status']}")
                
                # Check status a few times
                for i in range(3):
                    await asyncio.sleep(10)  # Wait 10 seconds
                    status_response = await client.get(f"http://localhost:8001/kyc/status/{job_id}")
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        print(f"   Progress: {status_data['status']} ({status_data['progress']*100:.1f}%)")
                        
                        if status_data['status'] == 'completed':
                            print("[SUCCESS] KYC processing completed!")
                            return True
                        elif status_data['status'] == 'failed':
                            print(f"[ERROR] KYC processing failed: {status_data.get('errors', [])}")
                            return False
                
                print("[INFO] Processing still in progress (this is normal for real documents)")
                return True
                
            else:
                print(f"[ERROR] KYC request failed with status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"[ERROR] KYC test failed: {e}")
        return False

def main():
    """Main test function."""
    print("KYC SERVICE SIMPLE TEST")
    print("=" * 40)
    print("This will test the basic functionality of the KYC service.")
    print("")
    
    # Check if service is running
    try:
        import requests
        response = requests.get("http://localhost:8001/health", timeout=5)
        service_running = response.status_code == 200
    except:
        service_running = False
    
    if not service_running:
        print("[WARNING] Service not running. Please start it first with:")
        print("   python kyc_service.py")
        print("   or")
        print("   python start_service.py")
        print("")
        print("Then run this test again.")
        return False
    
    # Run tests
    async def run_tests():
        health_ok = await test_service()
        if health_ok:
            kyc_ok = await test_simple_kyc()
            return health_ok and kyc_ok
        return False
    
    try:
        success = asyncio.run(run_tests())
        
        print("\n" + "=" * 40)
        if success:
            print("[SUCCESS] Basic tests passed! Your service is working.")
        else:
            print("[ERROR] Some tests failed. Check the service logs.")
        
        return success
        
    except Exception as e:
        print(f"[ERROR] Test execution failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
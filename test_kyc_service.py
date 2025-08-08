#!/usr/bin/env python3
"""
Test script for KYC Service API
"""
import asyncio
import json
import time
from typing import Dict, Any

import httpx

# Service configuration
BASE_URL = "http://localhost:8000"
API_TIMEOUT = 300  # 5 minutes for KYC processing

class KYCServiceClient:
    """Client for testing KYC Service API."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=API_TIMEOUT)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check service health."""
        response = await self.client.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    async def process_kyc_async(self, customer_id: str, gcs_path: str, existing_profile: Dict = None) -> str:
        """Start async KYC processing and return job ID."""
        payload = {
            "customer_id": customer_id,
            "gcs_folder_path": gcs_path,
            "existing_customer_profile": existing_profile
        }
        
        response = await self.client.post(f"{self.base_url}/kyc/process", json=payload)
        response.raise_for_status()
        result = response.json()
        return result["job_id"]
    
    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get job status."""
        response = await self.client.get(f"{self.base_url}/kyc/status/{job_id}")
        response.raise_for_status()
        return response.json()
    
    async def get_job_result(self, job_id: str) -> Dict[str, Any]:
        """Get completed job result."""
        response = await self.client.get(f"{self.base_url}/kyc/result/{job_id}")
        response.raise_for_status()
        return response.json()
    
    async def wait_for_completion(self, job_id: str, max_wait_time: int = 300) -> Dict[str, Any]:
        """Wait for job completion and return result."""
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            status = await self.get_job_status(job_id)
            print(f"Job {job_id}: {status['status']} ({status['progress']*100:.1f}%) - {status['message']}")
            
            if status["status"] == "completed":
                return await self.get_job_result(job_id)
            elif status["status"] == "failed":
                raise Exception(f"Job failed: {status.get('errors', ['Unknown error'])}")
            
            await asyncio.sleep(5)  # Check every 5 seconds
        
        raise Exception(f"Job timed out after {max_wait_time} seconds")
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

async def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    client = KYCServiceClient()
    
    try:
        health = await client.health_check()
        print(f"✅ Service is healthy")
        print(f"   Status: {health['status']}")
        print(f"   Components: {health['components']}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
    finally:
        await client.close()

async def test_async_processing():
    """Test async KYC processing with real documents."""
    print("🚀 Testing async KYC processing...")
    client = KYCServiceClient()
    
    try:
        # Test with Alex's documents
        customer_id = "TEST_ALEX_API"
        gcs_path = "gs://aiartisans-7-cloud-storage/kyc-documents/drive-download-20250808T133605Z-1-001/CUST001_CASE001/"
        
        print(f"   Customer: {customer_id}")
        print(f"   GCS Path: {gcs_path}")
        
        # Start processing
        job_id = await client.process_kyc_async(customer_id, gcs_path)
        print(f"   Job ID: {job_id}")
        
        # Wait for completion
        print("   Waiting for processing to complete...")
        result = await client.wait_for_completion(job_id)
        
        print(f"✅ Processing completed successfully!")
        print(f"   Status: {result['status']}")
        print(f"   Customer: {result['customer_id']}")
        print(f"   Documents processed: {len(result['unified_brief'].get('source_documents', []))}")
        print(f"   Gap analysis: {result['gap_analysis'].get('summary', {}).get('total_gaps', 0)} gaps found")
        print(f"   Report segments: {len(result['final_report'].get('segments', {}))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Async processing test failed: {e}")
        return False
    finally:
        await client.close()

async def test_maria_processing():
    """Test processing Maria's documents (different customer)."""
    print("👤 Testing Maria's document processing...")
    client = KYCServiceClient()
    
    try:
        # Test with Maria's documents
        customer_id = "TEST_MARIA_API"
        gcs_path = "gs://aiartisans-7-cloud-storage/kyc-documents/drive-download-20250808T133605Z-1-001/CUST003_CASE034/"
        
        print(f"   Customer: {customer_id}")
        print(f"   GCS Path: {gcs_path}")
        
        # Start processing
        job_id = await client.process_kyc_async(customer_id, gcs_path)
        print(f"   Job ID: {job_id}")
        
        # Wait for completion
        print("   Waiting for processing to complete...")
        result = await client.wait_for_completion(job_id)
        
        print(f"✅ Maria processing completed!")
        print(f"   Status: {result['status']}")
        print(f"   Documents: {len(result['unified_brief'].get('source_documents', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Maria processing test failed: {e}")
        return False
    finally:
        await client.close()

async def main():
    """Main test function."""
    print("KYC SERVICE API TESTING")
    print("=" * 50)
    print("Make sure the service is running with: python kyc_service.py")
    print("")
    
    tests = [
        ("Health Check", test_health_check),
        ("Async Processing (Alex)", test_async_processing),
        ("Different Customer (Maria)", test_maria_processing),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Running: {test_name}")
        print("-" * 30)
        success = await test_func()
        results.append((test_name, success))
        print("")
    
    print("TEST RESULTS SUMMARY")
    print("=" * 50)
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    total_passed = sum(1 for _, success in results if success)
    print(f"\nPassed: {total_passed}/{len(results)} tests")
    
    if total_passed == len(results):
        print("🎉 All tests passed! Your KYC service is ready for production.")
    else:
        print("⚠️ Some tests failed. Check the service configuration and try again.")

if __name__ == "__main__":
    asyncio.run(main())
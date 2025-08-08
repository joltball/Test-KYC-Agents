#!/usr/bin/env python3
"""
Test Google Cloud Platform connection and services.
"""
import os
from dotenv import load_dotenv
from google.cloud import storage
from google.cloud import documentai
import vertexai
from vertexai.generative_models import GenerativeModel

def test_gcp_services():
    """Test connection to GCP services."""
    print("Testing Google Cloud Platform Services")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    project_id = os.getenv('GCP_PROJECT_ID')
    vertex_ai_location = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    credentials_path = os.getenv('GCS_CREDENTIALS_PATH')
    
    print(f"Project ID: {project_id}")
    print(f"Credentials: {credentials_path}")
    print(f"Vertex AI Location: {vertex_ai_location}")
    
    # Set credentials environment variable
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
    
    success_count = 0
    total_tests = 4
    
    # Test 1: Google Cloud Storage
    print(f"\n1. Testing Google Cloud Storage...")
    try:
        client = storage.Client(project=project_id)
        # Just list buckets (doesn't require buckets to exist)
        buckets = list(client.list_buckets())
        print(f"   [SUCCESS] Connected to GCS. Found {len(buckets)} bucket(s)")
        success_count += 1
    except Exception as e:
        print(f"   [ERROR] GCS connection failed: {str(e)}")
    
    # Test 2: Document AI
    print(f"\n2. Testing Document AI...")
    try:
        client = documentai.DocumentProcessorServiceClient()
        # List processors to test connection
        parent = f"projects/{project_id}/locations/us"
        processors = client.list_processors(parent=parent)
        processor_list = list(processors)
        print(f"   [SUCCESS] Connected to Document AI. Found {len(processor_list)} processor(s)")
        
        if processor_list:
            print("   Available processors:")
            for processor in processor_list:
                print(f"     - {processor.display_name} ({processor.type_})")
                print(f"       Resource name: {processor.name}")
        else:
            print("   [INFO] No processors found. You may need to create a Form Parser processor.")
        success_count += 1
    except Exception as e:
        print(f"   [ERROR] Document AI connection failed: {str(e)}")
    
    # Test 3: Vertex AI initialization
    print(f"\n3. Testing Vertex AI initialization...")
    try:
        vertexai.init(project=project_id, location=vertex_ai_location)
        print(f"   [SUCCESS] Vertex AI initialized for project {project_id} in {vertex_ai_location}")
        success_count += 1
    except Exception as e:
        print(f"   [ERROR] Vertex AI initialization failed: {str(e)}")
    
    # Test 4: Vertex AI Gemini model
    print(f"\n4. Testing Vertex AI Gemini model...")
    model_name = os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-flash')
    try:
        model = GenerativeModel(model_name)
        # Test with a simple prompt
        response = model.generate_content("Hello, respond with just 'Connection successful'")
        print(f"   [SUCCESS] Gemini model ({model_name}) responded: {response.text.strip()}")
        success_count += 1
    except Exception as e:
        print(f"   [ERROR] Gemini model ({model_name}) test failed: {str(e)}")
        # Try alternative model
        try:
            print(f"   [INFO] Trying alternative model: gemini-pro")
            alt_model = GenerativeModel('gemini-pro')
            response = alt_model.generate_content("Hello, respond with just 'Connection successful'")
            print(f"   [SUCCESS] Alternative Gemini model responded: {response.text.strip()}")
            success_count += 1
        except Exception as alt_e:
            print(f"   [ERROR] Alternative model also failed: {str(alt_e)}")
    
    print(f"\n" + "=" * 50)
    print(f"Test Results: {success_count}/{total_tests} services working")
    
    if success_count == total_tests:
        print("[SUCCESS] All Google Cloud services are working! 🎉")
        return True
    elif success_count >= 2:
        print(f"[PARTIAL] {success_count} out of {total_tests} services working. System can run with limited functionality.")
        return True
    else:
        print("[ERROR] Too many service failures. Please check your configuration and API enablement.")
        return False

if __name__ == "__main__":
    test_gcp_services()
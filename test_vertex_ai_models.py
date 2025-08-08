#!/usr/bin/env python3
"""
Test different Vertex AI models to find what's available.
"""
import os
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel
from google.cloud import aiplatform

def test_vertex_ai_models():
    """Test various Vertex AI models to find available ones."""
    print("Testing Vertex AI Model Availability")
    print("=" * 50)
    
    load_dotenv()
    
    project_id = os.getenv('GCP_PROJECT_ID')
    location = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    
    print(f"Project: {project_id}")
    print(f"Location: {location}")
    
    # Initialize Vertex AI
    try:
        vertexai.init(project=project_id, location=location)
        print(f"✅ Vertex AI initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize Vertex AI: {e}")
        return
    
    # List of models to try
    models_to_test = [
        "gemini-1.5-pro",
        "gemini-1.5-flash", 
        "gemini-1.0-pro",
        "gemini-pro",
        "gemini-pro-vision",
        "text-bison@001",
        "text-bison@002", 
        "text-bison",
        "chat-bison@001",
        "chat-bison@002",
        "chat-bison"
    ]
    
    print(f"\nTesting {len(models_to_test)} different models...")
    print("-" * 50)
    
    working_models = []
    
    for model_name in models_to_test:
        print(f"\n🧪 Testing: {model_name}")
        try:
            model = GenerativeModel(model_name)
            response = model.generate_content(
                "Reply with exactly: 'Model working'",
                generation_config={"max_output_tokens": 10, "temperature": 0}
            )
            
            response_text = response.text.strip()
            print(f"   ✅ SUCCESS: {response_text}")
            working_models.append(model_name)
            
            # If we find a working model, we can stop testing
            break
            
        except Exception as e:
            error_msg = str(e)
            if "404" in error_msg:
                print(f"   ❌ Not found/no access")
            elif "quota" in error_msg.lower():
                print(f"   ⚠️  Quota exceeded")
            elif "permission" in error_msg.lower():
                print(f"   ⚠️  Permission denied")
            else:
                print(f"   ❌ Error: {error_msg[:60]}...")
    
    print(f"\n" + "=" * 50)
    print(f"Results Summary:")
    print(f"Working models: {len(working_models)}")
    
    if working_models:
        print(f"✅ FOUND WORKING MODEL: {working_models[0]}")
        print(f"\nUpdate your .env file:")
        print(f"VERTEX_AI_MODEL={working_models[0]}")
        return working_models[0]
    else:
        print("❌ No working models found")
        print("\nPossible solutions:")
        print("1. Check if Vertex AI API is enabled")
        print("2. Try a different region (e.g., us-east1, us-west1)")
        print("3. Check your project's model access permissions")
        return None

def test_vertex_ai_legacy():
    """Test legacy Vertex AI approach."""
    print(f"\n" + "=" * 50)
    print("Testing Legacy Vertex AI Models")
    print("=" * 50)
    
    load_dotenv()
    project_id = os.getenv('GCP_PROJECT_ID')
    location = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    
    try:
        # Initialize AI Platform
        aiplatform.init(project=project_id, location=location)
        
        # Try text generation with legacy approach
        from vertexai.language_models import TextGenerationModel
        
        legacy_models = ["text-bison", "text-bison@001", "text-bison@002"]
        
        for model_name in legacy_models:
            try:
                print(f"🧪 Testing legacy model: {model_name}")
                model = TextGenerationModel.from_pretrained(model_name)
                response = model.predict("Say 'Legacy model working'", max_output_tokens=10)
                print(f"   ✅ SUCCESS: {response.text}")
                return model_name
            except Exception as e:
                print(f"   ❌ Failed: {str(e)[:60]}...")
        
    except Exception as e:
        print(f"❌ Legacy approach failed: {e}")
        
    return None

if __name__ == "__main__":
    working_model = test_vertex_ai_models()
    
    if not working_model:
        print(f"\nTrying legacy approach...")
        legacy_model = test_vertex_ai_legacy()
        
        if legacy_model:
            print(f"\n✅ Found working legacy model: {legacy_model}")
        else:
            print(f"\n❌ No models available in current configuration")
            print(f"\nRecommendations:")
            print(f"1. Verify Vertex AI API is enabled")
            print(f"2. Check billing is enabled")
            print(f"3. Try different regions")
            print(f"4. Contact Google Cloud support for model access")
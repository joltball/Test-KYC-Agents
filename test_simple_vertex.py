#!/usr/bin/env python3
"""
Simple test for Vertex AI models without unicode characters.
"""
import os
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel

def test_models():
    load_dotenv()
    
    project_id = os.getenv('GCP_PROJECT_ID')
    location = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    
    print(f"Project: {project_id}")
    print(f"Location: {location}")
    
    vertexai.init(project=project_id, location=location)
    print("Vertex AI initialized")
    
    models = [
        "gemini-2.0-flash-001",
        "gemini-1.5-pro",
        "gemini-1.0-pro", 
        "gemini-pro",
        "text-bison"
    ]
    
    for model_name in models:
        print(f"\nTesting: {model_name}")
        try:
            model = GenerativeModel(model_name)
            response = model.generate_content("Say hello", generation_config={"max_output_tokens": 5})
            print(f"SUCCESS: {response.text.strip()}")
            print(f"WORKING MODEL FOUND: {model_name}")
            return model_name
        except Exception as e:
            print(f"Failed: {str(e)[:100]}...")
    
    print("\nNo models found. Trying legacy approach...")
    
    try:
        from vertexai.language_models import TextGenerationModel
        model = TextGenerationModel.from_pretrained("text-bison")
        response = model.predict("Hello", max_output_tokens=5)
        print(f"Legacy SUCCESS: {response.text}")
        return "text-bison"
    except Exception as e:
        print(f"Legacy failed: {e}")
    
    return None

if __name__ == "__main__":
    working_model = test_models()
    if working_model:
        print(f"\nUpdate .env with: VERTEX_AI_MODEL={working_model}")
    else:
        print("\nNo working models found")
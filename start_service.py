#!/usr/bin/env python3
"""
Service startup script for KYC Master Agent
"""
import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import fastapi
        import uvicorn
        print("✅ FastAPI dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("Install with: pip install fastapi uvicorn")
        return False

def start_service():
    """Start the KYC service."""
    if not check_dependencies():
        return False
    
    print("🚀 Starting KYC Master Agent Service...")
    print("   Service will be available at: http://localhost:8000")
    print("   API Documentation: http://localhost:8000/docs")
    print("   Alternative docs: http://localhost:8000/redoc")
    print("")
    print("Press Ctrl+C to stop the service")
    print("-" * 50)
    
    try:
        # Start the service using uvicorn
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "kyc_service:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
            "--log-level", "info"
        ], check=True)
        
    except KeyboardInterrupt:
        print("\n👋 Service stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start service: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    # Change to the project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    print("KYC MASTER AGENT SERVICE STARTUP")
    print("=" * 40)
    print(f"Project directory: {project_dir}")
    print("")
    
    success = start_service()
    sys.exit(0 if success else 1)
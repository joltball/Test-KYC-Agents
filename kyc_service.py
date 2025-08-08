#!/usr/bin/env python3
"""
KYC Master Agent Web Service
FastAPI service that provides REST endpoints for KYC document processing.
"""
import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import asdict

from fastapi import FastAPI, HTTPException, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from master_agent import MasterAgent, KYCProcessingResult
from config import get_config

# Initialize FastAPI app
app = FastAPI(
    title="KYC Master Agent Service",
    description="Google Cloud Platform-based KYC document processing service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storage for processing jobs
processing_jobs: Dict[str, Dict[str, Any]] = {}

# Pydantic models for API
class KYCProcessingRequest(BaseModel):
    """Request model for KYC processing."""
    customer_id: str = Field(..., description="Unique customer identifier")
    gcs_folder_path: str = Field(..., description="GCS path to documents (gs://bucket/folder/)")
    existing_customer_profile: Optional[Dict[str, Any]] = Field(
        default=None, 
        description="Optional existing customer profile for gap analysis"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": "CUST001",
                "gcs_folder_path": "gs://your-bucket/kyc-documents/customer1/",
                "existing_customer_profile": {
                    "customer_id": "CUST001",
                    "personal_information": {
                        "data": {"full_name": "John Doe"},
                        "sources": ["manual_entry"]
                    }
                }
            }
        }

class KYCProcessingResponse(BaseModel):
    """Response model for KYC processing."""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Processing status")
    message: str = Field(..., description="Status message")
    estimated_completion_time: Optional[str] = Field(None, description="Estimated completion time")

class KYCJobStatus(BaseModel):
    """Job status response model."""
    job_id: str
    status: str
    progress: float = Field(..., ge=0.0, le=1.0)
    message: str
    created_at: str
    updated_at: str
    result: Optional[Dict[str, Any]] = None
    errors: Optional[List[str]] = None

class KYCResult(BaseModel):
    """KYC processing result model."""
    customer_id: str
    status: str
    processing_timestamp: str
    unified_brief: Dict[str, Any]
    gap_analysis: Dict[str, Any]
    final_report: Dict[str, Any]
    errors: Optional[List[str]] = None

# Initialize Master Agent
master_agent = None

@app.on_event("startup")
async def startup_event():
    """Initialize the master agent on startup."""
    global master_agent
    try:
        config = get_config()
        master_agent = MasterAgent(config)
        print(f"[SUCCESS] KYC Master Agent Service started successfully")
        print(f"   Project: {config.get('gcp_project_id')}")
        print(f"   Model: {config.get('vertex_ai_model')}")
        print(f"   Document AI: {config.get('document_ai_processor')[:50]}...")
    except Exception as e:
        print(f"[ERROR] Failed to initialize Master Agent: {e}")
        raise

async def process_kyc_job(job_id: str, request: KYCProcessingRequest):
    """Background task to process KYC documents."""
    try:
        # Update job status to processing
        processing_jobs[job_id].update({
            "status": "processing",
            "progress": 0.1,
            "message": "Starting KYC document processing...",
            "updated_at": datetime.now().isoformat()
        })
        
        # Create default profile if not provided
        existing_profile = request.existing_customer_profile or {
            "customer_id": request.customer_id,
            "personal_information": {
                "data": {"full_name": "Unknown Customer"},
                "sources": ["api_request"]
            },
            "address_information": {"addresses": [], "sources": []},
            "financial_information": {"data": {"bank_accounts": []}, "sources": []},
            "identity_documents": {"documents": [], "document_count": 0}
        }
        
        # Update progress
        processing_jobs[job_id].update({
            "progress": 0.2,
            "message": "Scanning documents from GCS...",
            "updated_at": datetime.now().isoformat()
        })
        
        # Process documents
        result = await master_agent.process_kyc_documents(
            customer_id=request.customer_id,
            gcs_folder_path=request.gcs_folder_path,
            existing_customer_profile=existing_profile
        )
        
        # Convert result to dict for JSON serialization
        result_dict = {
            "customer_id": result.customer_id,
            "status": result.status,
            "processing_timestamp": result.processing_timestamp.isoformat() if result.processing_timestamp else None,
            "unified_brief": result.unified_brief,
            "gap_analysis": result.gap_analysis if hasattr(result.gap_analysis, '__dict__') else result.gap_analysis,
            "final_report": result.final_report,
            "errors": result.errors
        }
        
        # Update job as completed
        processing_jobs[job_id].update({
            "status": "completed" if result.status == "SUCCESS" else "failed",
            "progress": 1.0,
            "message": "KYC processing completed successfully" if result.status == "SUCCESS" else "KYC processing failed",
            "updated_at": datetime.now().isoformat(),
            "result": result_dict
        })
        
    except Exception as e:
        # Update job as failed
        processing_jobs[job_id].update({
            "status": "failed",
            "progress": 1.0,
            "message": f"Processing failed: {str(e)}",
            "updated_at": datetime.now().isoformat(),
            "errors": [str(e)]
        })

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "service": "KYC Master Agent Service",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    try:
        config = get_config()
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "components": {
                "master_agent": "initialized" if master_agent else "not_initialized",
                "gcp_project": config.get('gcp_project_id'),
                "vertex_ai_model": config.get('vertex_ai_model'),
                "document_ai": "configured" if config.get('document_ai_processor') else "not_configured"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/kyc/process", response_model=KYCProcessingResponse, tags=["KYC Processing"])
async def process_kyc_documents(
    request: KYCProcessingRequest,
    background_tasks: BackgroundTasks
):
    """
    Start KYC document processing for a customer.
    
    This endpoint initiates asynchronous processing of KYC documents from GCS.
    Use the returned job_id to check processing status.
    """
    if not master_agent:
        raise HTTPException(
            status_code=500, 
            detail="Master Agent not initialized"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Create job entry
    processing_jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 0.0,
        "message": "Job queued for processing",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "customer_id": request.customer_id,
        "gcs_path": request.gcs_folder_path
    }
    
    # Start background processing
    background_tasks.add_task(process_kyc_job, job_id, request)
    
    return KYCProcessingResponse(
        job_id=job_id,
        status="queued",
        message="KYC processing job queued successfully",
        estimated_completion_time="2-5 minutes"
    )

@app.get("/kyc/status/{job_id}", response_model=KYCJobStatus, tags=["KYC Processing"])
async def get_job_status(job_id: str):
    """
    Get the status of a KYC processing job.
    
    Returns current status, progress, and results if completed.
    """
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = processing_jobs[job_id]
    
    return KYCJobStatus(
        job_id=job["job_id"],
        status=job["status"],
        progress=job["progress"],
        message=job["message"],
        created_at=job["created_at"],
        updated_at=job["updated_at"],
        result=job.get("result"),
        errors=job.get("errors")
    )

@app.get("/kyc/result/{job_id}", tags=["KYC Processing"])
async def get_job_result(job_id: str):
    """
    Get the complete result of a KYC processing job.
    
    Returns the full KYC analysis result including unified brief, gap analysis, and final report.
    """
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = processing_jobs[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400, 
            detail=f"Job not completed yet. Current status: {job['status']}"
        )
    
    if "result" not in job:
        raise HTTPException(status_code=500, detail="Result not available")
    
    return job["result"]

@app.get("/kyc/jobs", tags=["KYC Processing"])
async def list_jobs(limit: int = 50):
    """List recent KYC processing jobs."""
    jobs = list(processing_jobs.values())
    jobs.sort(key=lambda x: x["created_at"], reverse=True)
    
    return {
        "total": len(jobs),
        "jobs": jobs[:limit]
    }

@app.delete("/kyc/jobs/{job_id}", tags=["KYC Processing"])
async def delete_job(job_id: str):
    """Delete a KYC processing job and its results."""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del processing_jobs[job_id]
    
    return {"message": f"Job {job_id} deleted successfully"}

@app.post("/kyc/process-sync", response_model=KYCResult, tags=["KYC Processing"])
async def process_kyc_documents_sync(request: KYCProcessingRequest):
    """
    Process KYC documents synchronously (blocking).
    
    WARNING: This endpoint will block until processing is complete (2-5 minutes).
    Use the async endpoint (/kyc/process) for better performance.
    """
    if not master_agent:
        raise HTTPException(
            status_code=500, 
            detail="Master Agent not initialized"
        )
    
    try:
        # Create default profile if not provided
        existing_profile = request.existing_customer_profile or {
            "customer_id": request.customer_id,
            "personal_information": {
                "data": {"full_name": "Unknown Customer"},
                "sources": ["api_request"]
            },
            "address_information": {"addresses": [], "sources": []},
            "financial_information": {"data": {"bank_accounts": []}, "sources": []},
            "identity_documents": {"documents": [], "document_count": 0}
        }
        
        # Process documents
        result = await master_agent.process_kyc_documents(
            customer_id=request.customer_id,
            gcs_folder_path=request.gcs_folder_path,
            existing_customer_profile=existing_profile
        )
        
        # Return result
        return KYCResult(
            customer_id=result.customer_id,
            status=result.status,
            processing_timestamp=result.processing_timestamp.isoformat() if result.processing_timestamp else datetime.now().isoformat(),
            unified_brief=result.unified_brief,
            gap_analysis=result.gap_analysis if hasattr(result.gap_analysis, '__dict__') else result.gap_analysis,
            final_report=result.final_report,
            errors=result.errors
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8001))
    
    uvicorn.run(
        "kyc_service:app",
        host="0.0.0.0",
        port=port,
        reload=False,  # Disable reload in production
        log_level="info"
    )
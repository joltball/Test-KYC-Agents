import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from agents.document_scanner_agent import DocumentScannerAgent
from agents.data_consolidator_agent import DataConsolidatorAgent
from agents.gap_analysis_agent import GapAnalysisAgent
from agents.profile_generation_agent import ProfileGenerationAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class KYCProcessingResult:
    customer_id: str
    unified_brief: Dict[str, Any]
    gap_analysis: Dict[str, Any]
    final_report: Dict[str, Any]
    processing_timestamp: str
    status: str
    errors: List[str] = None


class MasterAgent:
    """
    Master Agent orchestrates the entire KYC document processing workflow.
    
    Workflow:
    1. Document Scanner Agent - scans GCS folder and parses documents
    2. Data Consolidator Agent - consolidates parsed JSONs into unified brief
    3. Gap Analysis Agent - compares brief with existing customer profile
    4. Profile Generation Agent - creates final segmented summary report
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.document_scanner = DocumentScannerAgent(config.get('document_scanner', {}))
        self.data_consolidator = DataConsolidatorAgent(config.get('data_consolidator', {}))
        self.gap_analyzer = GapAnalysisAgent(config.get('gap_analysis', {}))
        self.profile_generator = ProfileGenerationAgent(config.get('profile_generation', {}))
        
    async def process_kyc_documents(
        self, 
        customer_id: str, 
        gcs_folder_path: str, 
        existing_customer_profile: Dict[str, Any]
    ) -> KYCProcessingResult:
        """
        Main orchestration method that processes KYC documents through all agents.
        
        Args:
            customer_id: Unique identifier for the customer
            gcs_folder_path: GCS folder path containing customer documents
            existing_customer_profile: Existing customer profile JSON
            
        Returns:
            KYCProcessingResult with all processing outputs
        """
        errors = []
        processing_start = datetime.now().isoformat()
        
        try:
            logger.info(f"Starting KYC processing for customer {customer_id}")
            
            # Step 1: Document scanning and parsing
            logger.info("Step 1: Scanning and parsing documents from GCS")
            parsed_documents = await self.document_scanner.scan_and_parse_documents(
                gcs_folder_path, customer_id
            )
            
            if not parsed_documents:
                raise ValueError("No documents found or parsed successfully")
                
            logger.info(f"Successfully parsed {len(parsed_documents)} documents")
            
            # Step 2: Data consolidation
            logger.info("Step 2: Consolidating parsed documents into unified brief")
            unified_brief = await self.data_consolidator.consolidate_documents(
                parsed_documents, customer_id
            )
            
            logger.info("Unified brief created successfully")
            
            # Step 3: Gap analysis
            logger.info("Step 3: Performing gap analysis against existing profile")
            gap_analysis = await self.gap_analyzer.analyze_gaps(
                unified_brief, existing_customer_profile, customer_id
            )
            
            logger.info("Gap analysis completed")
            
            # Step 4: Profile generation and reporting
            logger.info("Step 4: Generating final segmented report")
            final_report = await self.profile_generator.generate_profile_report(
                unified_brief, gap_analysis, customer_id
            )
            
            logger.info("Final report generated successfully")
            
            result = KYCProcessingResult(
                customer_id=customer_id,
                unified_brief=unified_brief,
                gap_analysis=gap_analysis,
                final_report=final_report,
                processing_timestamp=processing_start,
                status="SUCCESS",
                errors=errors if errors else None
            )
            
            logger.info(f"KYC processing completed successfully for customer {customer_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error processing KYC for customer {customer_id}: {str(e)}")
            errors.append(str(e))
            
            return KYCProcessingResult(
                customer_id=customer_id,
                unified_brief={},
                gap_analysis={},
                final_report={},
                processing_timestamp=processing_start,
                status="FAILED",
                errors=errors
            )
    
    async def process_batch_kyc(
        self, 
        batch_requests: List[Dict[str, Any]]
    ) -> List[KYCProcessingResult]:
        """
        Process multiple KYC requests in batch.
        
        Args:
            batch_requests: List of dicts with keys: customer_id, gcs_folder_path, existing_profile
            
        Returns:
            List of KYCProcessingResult objects
        """
        tasks = []
        
        for request in batch_requests:
            task = self.process_kyc_documents(
                customer_id=request['customer_id'],
                gcs_folder_path=request['gcs_folder_path'],
                existing_customer_profile=request['existing_profile']
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Batch processing failed for request {i}: {str(result)}")
                processed_results.append(KYCProcessingResult(
                    customer_id=batch_requests[i]['customer_id'],
                    unified_brief={},
                    gap_analysis={},
                    final_report={},
                    processing_timestamp=datetime.now().isoformat(),
                    status="FAILED",
                    errors=[str(result)]
                ))
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_processing_status(self, customer_id: str) -> Dict[str, Any]:
        """Get current processing status for a customer (placeholder for future enhancement)."""
        return {
            "customer_id": customer_id,
            "status": "NOT_IMPLEMENTED",
            "message": "Status tracking not yet implemented"
        }
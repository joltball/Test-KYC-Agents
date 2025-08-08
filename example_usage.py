"""
Example usage of the KYC Agents system.
"""
import asyncio
import json
import logging
from datetime import datetime

from master_agent import MasterAgent
from config import get_config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def example_single_customer_processing():
    """Example of processing a single customer's KYC documents."""
    
    logger.info("Starting single customer KYC processing example")
    
    # Initialize configuration
    config = get_config()
    
    # Create Master Agent
    master_agent = MasterAgent(config)
    
    # Example customer data
    customer_id = "CUST_001"
    gcs_folder_path = "gs://your-kyc-bucket/customers/CUST_001/documents/"
    
    # Example existing customer profile (what's already in the system)
    existing_customer_profile = {
        "customer_id": customer_id,
        "personal_information": {
            "data": {
                "full_name": "John Smith",
                "date_of_birth": "1985-06-15"
            },
            "sources": ["manual_entry"],
            "last_updated": "2024-01-01T00:00:00"
        },
        "address_information": {
            "addresses": [],
            "sources": []
        },
        "financial_information": {
            "data": {
                "bank_accounts": [],
                "income_sources": []
            },
            "sources": []
        },
        "identity_documents": {
            "documents": [],
            "document_count": 0
        }
    }
    
    try:
        # Process KYC documents
        result = await master_agent.process_kyc_documents(
            customer_id=customer_id,
            gcs_folder_path=gcs_folder_path,
            existing_customer_profile=existing_customer_profile
        )
        
        # Print results
        logger.info("KYC Processing completed successfully!")
        logger.info(f"Status: {result.status}")
        logger.info(f"Processing time: {result.processing_timestamp}")
        
        if result.status == "SUCCESS":
            # Print summary information
            print("\n" + "="*50)
            print("KYC PROCESSING RESULTS")
            print("="*50)
            
            # Unified Brief Summary
            print(f"\nCustomer: {result.customer_id}")
            personal_info = result.unified_brief.get('personal_information', {}).get('data', {})
            print(f"Name: {personal_info.get('full_name', 'Not provided')}")
            print(f"DOB: {personal_info.get('date_of_birth', 'Not provided')}")
            print(f"Documents processed: {len(result.unified_brief.get('source_documents', []))}")
            
            # Gap Analysis Summary
            gap_summary = result.gap_analysis.get('summary', {})
            print(f"\nGap Analysis:")
            print(f"- Total gaps: {gap_summary.get('total_gaps', 0)}")
            print(f"- Critical gaps: {gap_summary.get('critical_gaps', 0)}")
            print(f"- High priority gaps: {gap_summary.get('high_priority_gaps', 0)}")
            print(f"- Compliance status: {result.gap_analysis.get('compliance_status', 'Unknown')}")
            print(f"- Data quality score: {result.gap_analysis.get('data_quality_score', 0.0):.2f}")
            
            # Final Report Summary
            final_segments = result.final_report.get('segments', {})
            print(f"\nReport Segments Generated: {len(final_segments)}")
            print(f"Overall Score: {result.final_report.get('metadata', {}).get('overall_score', 0.0):.2f}")
            
            # Save detailed results to files
            await save_results_to_files(result, customer_id)
            
        else:
            print(f"\nProcessing failed with errors: {result.errors}")
            
    except Exception as e:
        logger.error(f"Error processing customer {customer_id}: {str(e)}")


async def example_batch_processing():
    """Example of processing multiple customers in batch."""
    
    logger.info("Starting batch KYC processing example")
    
    config = get_config()
    master_agent = MasterAgent(config)
    
    # Example batch requests
    batch_requests = [
        {
            'customer_id': 'CUST_001',
            'gcs_folder_path': 'gs://your-kyc-bucket/customers/CUST_001/documents/',
            'existing_profile': create_sample_profile('CUST_001', 'John Smith')
        },
        {
            'customer_id': 'CUST_002',
            'gcs_folder_path': 'gs://your-kyc-bucket/customers/CUST_002/documents/',
            'existing_profile': create_sample_profile('CUST_002', 'Jane Doe')
        },
        {
            'customer_id': 'CUST_003',
            'gcs_folder_path': 'gs://your-kyc-bucket/customers/CUST_003/documents/',
            'existing_profile': create_sample_profile('CUST_003', 'Bob Johnson')
        }
    ]
    
    try:
        # Process batch
        results = await master_agent.process_batch_kyc(batch_requests)
        
        # Print batch results summary
        print("\n" + "="*60)
        print("BATCH KYC PROCESSING RESULTS")
        print("="*60)
        
        successful = [r for r in results if r.status == "SUCCESS"]
        failed = [r for r in results if r.status == "FAILED"]
        
        print(f"Total processed: {len(results)}")
        print(f"Successful: {len(successful)}")
        print(f"Failed: {len(failed)}")
        
        # Detailed results for each customer
        for result in results:
            print(f"\nCustomer {result.customer_id}: {result.status}")
            if result.status == "SUCCESS":
                gap_summary = result.gap_analysis.get('summary', {})
                print(f"  - Data quality: {result.gap_analysis.get('data_quality_score', 0.0):.2f}")
                print(f"  - Critical gaps: {gap_summary.get('critical_gaps', 0)}")
                print(f"  - Compliance: {result.gap_analysis.get('compliance_status', 'Unknown')}")
            else:
                print(f"  - Errors: {result.errors}")
        
        # Save batch results
        await save_batch_results(results)
        
    except Exception as e:
        logger.error(f"Error in batch processing: {str(e)}")


def create_sample_profile(customer_id: str, name: str) -> dict:
    """Create a sample customer profile for testing."""
    return {
        "customer_id": customer_id,
        "personal_information": {
            "data": {
                "full_name": name,
                "date_of_birth": "1985-01-01"
            },
            "sources": ["manual_entry"],
            "last_updated": "2024-01-01T00:00:00"
        },
        "address_information": {
            "addresses": [],
            "sources": []
        },
        "financial_information": {
            "data": {
                "bank_accounts": [],
                "income_sources": []
            },
            "sources": []
        },
        "identity_documents": {
            "documents": [],
            "document_count": 0
        }
    }


async def save_results_to_files(result, customer_id: str):
    """Save processing results to JSON files."""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save unified brief
    with open(f"output_unified_brief_{customer_id}_{timestamp}.json", 'w') as f:
        json.dump(result.unified_brief, f, indent=2, default=str)
    
    # Save gap analysis
    with open(f"output_gap_analysis_{customer_id}_{timestamp}.json", 'w') as f:
        json.dump(result.gap_analysis, f, indent=2, default=str)
    
    # Save final report
    with open(f"output_final_report_{customer_id}_{timestamp}.json", 'w') as f:
        json.dump(result.final_report, f, indent=2, default=str)
    
    logger.info(f"Results saved to files with timestamp {timestamp}")


async def save_batch_results(results):
    """Save batch processing results to file."""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    batch_summary = {
        "processing_timestamp": timestamp,
        "total_customers": len(results),
        "successful": len([r for r in results if r.status == "SUCCESS"]),
        "failed": len([r for r in results if r.status == "FAILED"]),
        "results": [
            {
                "customer_id": r.customer_id,
                "status": r.status,
                "data_quality_score": r.gap_analysis.get('data_quality_score', 0.0) if r.status == "SUCCESS" else 0.0,
                "compliance_status": r.gap_analysis.get('compliance_status', 'failed') if r.status == "SUCCESS" else 'failed',
                "errors": r.errors
            }
            for r in results
        ]
    }
    
    with open(f"batch_results_{timestamp}.json", 'w') as f:
        json.dump(batch_summary, f, indent=2, default=str)
    
    logger.info(f"Batch results saved to batch_results_{timestamp}.json")


async def example_configuration_validation():
    """Example of validating system configuration."""
    
    logger.info("Validating system configuration")
    
    from config import kyc_config
    
    # Validate configuration
    is_valid = kyc_config.validate_config()
    
    if is_valid:
        logger.info("✅ Configuration validation passed")
    else:
        logger.warning("⚠️  Configuration validation failed - check your environment variables")
    
    # Print current configuration (masked)
    config = kyc_config.get_config()
    
    print("\n" + "="*50)
    print("CURRENT CONFIGURATION")
    print("="*50)
    
    print(f"GCP Project ID: {config.get('gcp_project_id', 'Not set')}")
    print(f"Vertex AI Project ID: {config.get('vertex_ai_project_id', 'Not set')}")
    print(f"Vertex AI Location: {config.get('vertex_ai_location', 'Not set')}")
    print(f"Vertex AI Model: {config.get('vertex_ai_model', 'Not set')}")
    print(f"Document AI Processor: {config.get('document_ai_processor', 'Not set')[:50]}...")
    print(f"Max Concurrent Docs: {config.get('document_scanner', {}).get('max_concurrent_docs', 'Not set')}")
    print(f"Conflict Resolution: {config.get('data_consolidator', {}).get('conflict_resolution_enabled', 'Not set')}")
    print(f"Vertex AI Enhancement: {config.get('profile_generation', {}).get('enhance_with_llm', 'Not set')}")


async def main():
    """Main function demonstrating different usage scenarios."""
    
    print("KYC Agents System - Example Usage")
    print("="*50)
    
    # Validate configuration first
    await example_configuration_validation()
    
    # Ask user which example to run
    print("\nSelect an example to run:")
    print("1. Single customer processing")
    print("2. Batch processing")
    print("3. Configuration validation only")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        await example_single_customer_processing()
    elif choice == "2":
        await example_batch_processing()
    elif choice == "3":
        print("Configuration validation completed above.")
    else:
        print("Invalid choice. Running configuration validation only.")
    
    print("\nExample completed!")


if __name__ == "__main__":
    asyncio.run(main())
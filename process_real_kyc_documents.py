#!/usr/bin/env python3
"""
Process real KYC documents from GCS bucket and generate complete AI report.
"""
import asyncio
import json
from datetime import datetime
from master_agent import MasterAgent, KYCProcessingResult
from config import get_config

def create_sample_existing_profile():
    """Create a sample existing customer profile for comparison."""
    return {
        "customer_id": "ALEX_CUST001",
        "personal_information": {
            "data": {
                "full_name": "Unknown Customer",  # Will be filled from documents
                "date_of_birth": None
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

async def process_real_kyc_documents():
    """Process real KYC documents from the specified GCS bucket."""
    
    print("PROCESSING REAL KYC DOCUMENTS FROM GCS")
    print("=" * 60)
    
    # GCS bucket path - corrected based on bucket exploration
    gcs_folder_path = "gs://aiartisans-7-cloud-storage/kyc-documents/drive-download-20250808T133605Z-1-001/CUST001_CASE001/"
    customer_id = "ALEX_CUST001"
    
    print(f"GCS Path: {gcs_folder_path}")
    print(f"Customer ID: {customer_id}")
    print(f"Processing started: {datetime.now().isoformat()}")
    
    try:
        # Load configuration
        config = get_config()
        print(f"Configuration loaded successfully")
        print(f"Project: {config.get('gcp_project_id')}")
        print(f"Document AI Processor: {config.get('document_ai_processor')[:50]}...")
        print(f"Vertex AI Model: {config.get('vertex_ai_model')}")
        
        # Initialize Master Agent
        master_agent = MasterAgent(config)
        print(f"Master Agent initialized")
        
        # Create existing customer profile (empty for new customer)
        existing_customer_profile = create_sample_existing_profile()
        
        print(f"\nStarting KYC document processing...")
        print("-" * 40)
        
        # Process KYC documents
        result = await master_agent.process_kyc_documents(
            customer_id=customer_id,
            gcs_folder_path=gcs_folder_path,
            existing_customer_profile=existing_customer_profile
        )
        
        print(f"\n" + "=" * 60)
        print(f"KYC PROCESSING RESULTS")
        print(f"=" * 60)
        
        if result.status == "SUCCESS":
            print(f"[SUCCESS] STATUS: SUCCESSFUL")
            print(f"Processed: {result.processing_timestamp}")
            
            # Extract key information
            personal_info = result.unified_brief.get('personal_information', {}).get('data', {})
            gap_summary = result.gap_analysis.get('summary', {})
            
            print(f"\nCUSTOMER INFORMATION:")
            print(f"   Customer ID: {result.customer_id}")
            print(f"   Name: {personal_info.get('full_name', 'Not extracted')}")
            print(f"   DOB: {personal_info.get('date_of_birth', 'Not extracted')}")
            print(f"   Nationality: {personal_info.get('nationality', 'Not extracted')}")
            
            print(f"\nDOCUMENTS PROCESSED:")
            source_docs = result.unified_brief.get('source_documents', [])
            print(f"   Total documents: {len(source_docs)}")
            for i, doc in enumerate(source_docs, 1):
                print(f"   {i}. {doc}")
            
            print(f"\nGAP ANALYSIS:")
            print(f"   Total gaps: {gap_summary.get('total_gaps', 0)}")
            print(f"   Critical gaps: {gap_summary.get('critical_gaps', 0)}")
            print(f"   High priority: {gap_summary.get('high_priority_gaps', 0)}")
            print(f"   Compliance status: {result.gap_analysis.get('compliance_status', 'Unknown')}")
            print(f"   Data quality score: {result.gap_analysis.get('data_quality_score', 0.0):.2f}")
            
            print(f"\nFINAL REPORT:")
            final_segments = result.final_report.get('segments', {})
            metadata = result.final_report.get('metadata', {})
            print(f"   Report segments: {len(final_segments)}")
            print(f"   Overall score: {metadata.get('overall_score', 0.0):.2f}")
            print(f"   Generation method: {metadata.get('generation_method', 'Unknown')}")
            
            # Save results to files
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            print(f"\nSAVING REPORTS:")
            
            # Save unified brief
            brief_file = f"real_kyc_unified_brief_{customer_id}_{timestamp}.json"
            with open(brief_file, 'w', encoding='utf-8') as f:
                json.dump(result.unified_brief, f, indent=2, default=str)
            print(f"   [SAVED] Unified Brief: {brief_file}")
            
            # Save gap analysis
            gaps_file = f"real_kyc_gap_analysis_{customer_id}_{timestamp}.json"
            with open(gaps_file, 'w', encoding='utf-8') as f:
                json.dump(result.gap_analysis, f, indent=2, default=str)
            print(f"   [SAVED] Gap Analysis: {gaps_file}")
            
            # Save final report
            report_file = f"real_kyc_final_report_{customer_id}_{timestamp}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(result.final_report, f, indent=2, default=str)
            print(f"   [SAVED] Final Report: {report_file}")
            
            # Create executive summary
            summary_file = f"real_kyc_executive_summary_{customer_id}_{timestamp}.txt"
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write("REAL KYC DOCUMENT ANALYSIS - EXECUTIVE SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Customer ID: {customer_id}\n")
                f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Processing Status: {result.status}\n")
                f.write(f"GCS Source: {gcs_folder_path}\n\n")
                
                f.write("CUSTOMER PROFILE:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Full Name: {personal_info.get('full_name', 'Not extracted')}\n")
                f.write(f"Date of Birth: {personal_info.get('date_of_birth', 'Not extracted')}\n")
                f.write(f"Nationality: {personal_info.get('nationality', 'Not extracted')}\n")
                f.write(f"Place of Birth: {personal_info.get('place_of_birth', 'Not extracted')}\n\n")
                
                f.write("DOCUMENT ANALYSIS:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Documents Processed: {len(source_docs)}\n")
                for doc in source_docs:
                    f.write(f"  • {doc}\n")
                f.write(f"Processing Confidence: {result.unified_brief.get('consolidation_metadata', {}).get('confidence_score', 0.0):.2f}\n\n")
                
                f.write("COMPLIANCE ANALYSIS:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Overall Status: {result.gap_analysis.get('compliance_status', 'Unknown').upper()}\n")
                f.write(f"Data Quality Score: {result.gap_analysis.get('data_quality_score', 0.0):.2f}/1.00\n")
                f.write(f"Total Issues Found: {gap_summary.get('total_gaps', 0)}\n")
                f.write(f"Critical Issues: {gap_summary.get('critical_gaps', 0)}\n")
                f.write(f"High Priority Issues: {gap_summary.get('high_priority_gaps', 0)}\n")
                f.write(f"Medium Priority Issues: {gap_summary.get('medium_priority_gaps', 0)}\n\n")
                
                # Add recommendations
                recommendations = result.gap_analysis.get('recommendations', [])
                if recommendations:
                    f.write("RECOMMENDATIONS:\n")
                    f.write("-" * 30 + "\n")
                    for i, rec in enumerate(recommendations[:5], 1):
                        f.write(f"{i}. {rec.get('title', 'No title')}\n")
                        f.write(f"   Priority: {rec.get('priority', 'Unknown')}\n")
                        f.write(f"   Impact: {rec.get('impact', 'Not specified')}\n\n")
                
                f.write("REPORT SEGMENTS GENERATED:\n")
                f.write("-" * 30 + "\n")
                for segment_name in final_segments.keys():
                    status = "✅" if final_segments[segment_name].get('completeness_score', 0) > 0 else "⚠️"
                    f.write(f"{status} {segment_name.replace('_', ' ').title()}\n")
                
                f.write(f"\nDetailed reports saved as JSON files with timestamp: {timestamp}\n")
            
            print(f"   [SAVED] Executive Summary: {summary_file}")
            
            print(f"\n[SUCCESS] Real KYC documents processed successfully!")
            print(f"   All reports have been saved to your project folder.")
            print(f"   You can now review the extracted information and compliance analysis.")
            
            return result
            
        else:
            print(f"[ERROR] STATUS: FAILED")
            print(f"Errors encountered:")
            for error in result.errors or []:
                print(f"   - {error}")
            
            return None
            
    except Exception as e:
        print(f"\n[CRITICAL ERROR]:")
        print(f"   {str(e)}")
        print(f"\nTroubleshooting tips:")
        print(f"1. Verify GCS bucket path is correct")
        print(f"2. Check that documents exist in the specified folder")
        print(f"3. Ensure service account has Storage Admin permissions")
        print(f"4. Verify Document AI processor is working")
        
        return None

async def main():
    """Main execution function."""
    print("REAL KYC DOCUMENT PROCESSING")
    print("Processing documents from your Google Cloud Storage bucket...")
    print("")
    
    result = await process_real_kyc_documents()
    
    if result:
        print(f"\n[SUCCESS] Processing completed successfully!")
        print(f"Check the generated files for detailed analysis results.")
    else:
        print(f"\n[ERROR] Processing failed. Please check the errors above.")

if __name__ == "__main__":
    asyncio.run(main())
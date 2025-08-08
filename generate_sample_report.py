#!/usr/bin/env python3
"""
Generate a sample KYC report and save it to files for viewing.
"""
import asyncio
import json
from datetime import datetime
from master_agent import MasterAgent
from config import get_config

def create_sample_customer_profile():
    """Create a sample existing customer profile."""
    return {
        "customer_id": "SAMPLE_001",
        "personal_information": {
            "data": {
                "full_name": "Alice Johnson",
                "date_of_birth": "1990-03-22"
            },
            "sources": ["manual_entry"],
            "last_updated": "2024-01-01T00:00:00"
        },
        "address_information": {
            "addresses": [{
                "type": "registered_address", 
                "address": {"city": "New York", "state": "NY"}
            }],
            "sources": ["old_documents"]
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

def create_mock_parsed_documents():
    """Create realistic mock parsed documents."""
    return [
        {
            'document_name': 'passport_alice_johnson.pdf',
            'document_type': 'passport',
            'customer_id': 'SAMPLE_001',
            'parsed_content': {
                'text': 'UNITED STATES OF AMERICA PASSPORT\nAlice Marie Johnson\nDate of Birth: 22 MAR 1990\nPlace of Birth: CALIFORNIA, USA\nNationality: UNITED STATES OF AMERICA\nPassport No: 123456789\nIssue Date: 15 JUN 2020\nExpiry Date: 14 JUN 2030',
                'entities': [
                    {'type': 'PERSON', 'mention_text': 'Alice Marie Johnson'},
                    {'type': 'DATE', 'mention_text': '22 MAR 1990'},
                    {'type': 'LOCATION', 'mention_text': 'CALIFORNIA, USA'}
                ],
                'form_fields': []
            },
            'structured_data': {
                'personal_info': {
                    'full_name': 'Alice Marie Johnson',
                    'date_of_birth': '1990-03-22',
                    'place_of_birth': 'California, USA',
                    'nationality': 'United States',
                    'document_number': '123456789',
                    'issue_date': '2020-06-15',
                    'expiry_date': '2030-06-14',
                    'issuing_authority': 'U.S. Department of State'
                }
            },
            'processing_metadata': {
                'file_size': 2048576,
                'content_type': 'application/pdf',
                'processed_at': datetime.now().timestamp()
            }
        },
        {
            'document_name': 'bank_statement_alice.pdf',
            'document_type': 'bank_statement',
            'customer_id': 'SAMPLE_001',
            'parsed_content': {
                'text': 'CHASE BANK STATEMENT\nAccount Holder: Alice M Johnson\nAccount Number: ****5678\nStatement Period: Jan 1 - Jan 31, 2024\nCurrent Balance: $12,450.00\nAddress: 123 Main Street, Brooklyn, NY 11201',
                'entities': [
                    {'type': 'PERSON', 'mention_text': 'Alice M Johnson'},
                    {'type': 'MONEY', 'mention_text': '$12,450.00'}
                ],
                'form_fields': []
            },
            'structured_data': {
                'financial_info': {
                    'account_holder_name': 'Alice M Johnson',
                    'account_number': '****5678',
                    'bank_name': 'Chase Bank',
                    'balance': '$12,450.00',
                    'statement_period': '2024-01-01 to 2024-01-31',
                    'currency': 'USD'
                }
            }
        },
        {
            'document_name': 'utility_bill_alice.pdf',
            'document_type': 'utility_bill',
            'customer_id': 'SAMPLE_001',
            'parsed_content': {
                'text': 'Con Edison Electric Bill\nService Address: 123 Main Street, Apt 4B, Brooklyn, NY 11201\nAccount Holder: Alice Johnson\nBilling Period: Dec 2024\nAmount Due: $89.50',
                'entities': [],
                'form_fields': []
            },
            'structured_data': {
                'address_proof': {
                    'full_name': 'Alice Johnson',
                    'service_address': '123 Main Street, Apt 4B, Brooklyn, NY 11201',
                    'billing_period': 'December 2024',
                    'utility_provider': 'Con Edison',
                    'account_number': 'CE789012'
                }
            }
        }
    ]

async def generate_complete_report():
    """Generate a complete KYC report and save it to files."""
    print("Generating Sample KYC Report...")
    print("=" * 50)
    
    try:
        config = get_config()
        
        # Use individual agents for detailed control
        from agents.data_consolidator_agent import DataConsolidatorAgent
        from agents.gap_analysis_agent import GapAnalysisAgent
        from agents.profile_generation_agent import ProfileGenerationAgent
        
        consolidator = DataConsolidatorAgent(config.get('data_consolidator', {}))
        analyzer = GapAnalysisAgent(config.get('gap_analysis', {}))
        generator = ProfileGenerationAgent(config.get('profile_generation', {}))
        
        customer_id = "SAMPLE_001"
        
        # Step 1: Create mock data
        print("1. Creating sample customer data...")
        parsed_documents = create_mock_parsed_documents()
        existing_profile = create_sample_customer_profile()
        
        print(f"   - Created {len(parsed_documents)} mock documents")
        print(f"   - Customer: {customer_id}")
        
        # Step 2: Data Consolidation
        print("\n2. Consolidating document data...")
        unified_brief = await consolidator.consolidate_documents(parsed_documents, customer_id)
        print(f"   - Processed {len(unified_brief.get('source_documents', []))} documents")
        print(f"   - Confidence score: {unified_brief.get('consolidation_metadata', {}).get('confidence_score', 0.0):.2f}")
        
        # Step 3: Gap Analysis
        print("\n3. Performing gap analysis...")
        gap_analysis = await analyzer.analyze_gaps(unified_brief, existing_profile, customer_id)
        print(f"   - Total gaps found: {gap_analysis.get('summary', {}).get('total_gaps', 0)}")
        print(f"   - Critical gaps: {gap_analysis.get('summary', {}).get('critical_gaps', 0)}")
        print(f"   - Compliance status: {gap_analysis.get('compliance_status', 'Unknown')}")
        print(f"   - Data quality score: {gap_analysis.get('data_quality_score', 0.0):.2f}")
        
        # Step 4: Profile Generation
        print("\n4. Generating comprehensive report...")
        final_report = await generator.generate_profile_report(unified_brief, gap_analysis, customer_id)
        print(f"   - Report segments: {len(final_report.get('segments', {}))}")
        print(f"   - Overall score: {final_report.get('metadata', {}).get('overall_score', 0.0):.2f}")
        
        # Step 5: Save reports to files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        print(f"\n5. Saving reports to files...")
        
        # Save unified brief
        brief_file = f"report_unified_brief_{customer_id}_{timestamp}.json"
        with open(brief_file, 'w', encoding='utf-8') as f:
            json.dump(unified_brief, f, indent=2, default=str)
        print(f"   - Unified Brief: {brief_file}")
        
        # Save gap analysis
        gaps_file = f"report_gap_analysis_{customer_id}_{timestamp}.json"
        with open(gaps_file, 'w', encoding='utf-8') as f:
            json.dump(gap_analysis, f, indent=2, default=str)
        print(f"   - Gap Analysis: {gaps_file}")
        
        # Save final report
        report_file = f"report_final_{customer_id}_{timestamp}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(final_report, f, indent=2, default=str)
        print(f"   - Final Report: {report_file}")
        
        # Create a summary text file
        summary_file = f"report_summary_{customer_id}_{timestamp}.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"KYC REPORT SUMMARY\n")
            f.write(f"=" * 50 + "\n")
            f.write(f"Customer ID: {customer_id}\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n")
            f.write(f"Report Type: AI-Enhanced KYC Analysis\n\n")
            
            f.write(f"EXECUTIVE SUMMARY:\n")
            f.write(f"-" * 30 + "\n")
            exec_summary = final_report.get('segments', {}).get('executive_summary', {}).get('content', {})
            customer_overview = exec_summary.get('customer_overview', {})
            kyc_status = exec_summary.get('kyc_status', {})
            
            f.write(f"Customer Name: {customer_overview.get('full_name', 'Not provided')}\n")
            f.write(f"Date of Birth: {customer_overview.get('date_of_birth', 'Not provided')}\n")
            f.write(f"Nationality: {customer_overview.get('nationality', 'Not provided')}\n")
            f.write(f"KYC Status: {kyc_status.get('overall_status', 'Unknown')}\n")
            f.write(f"Data Quality Score: {kyc_status.get('data_quality_score', 0.0):.2f}\n")
            f.write(f"Documents Processed: {kyc_status.get('total_documents', 0)}\n\n")
            
            f.write(f"GAP ANALYSIS:\n")
            f.write(f"-" * 30 + "\n")
            f.write(f"Total Gaps: {gap_analysis.get('summary', {}).get('total_gaps', 0)}\n")
            f.write(f"Critical Issues: {gap_analysis.get('summary', {}).get('critical_gaps', 0)}\n")
            f.write(f"High Priority: {gap_analysis.get('summary', {}).get('high_priority_gaps', 0)}\n")
            f.write(f"Compliance Status: {gap_analysis.get('compliance_status', 'Unknown')}\n\n")
            
            f.write(f"AVAILABLE REPORT SEGMENTS:\n")
            f.write(f"-" * 30 + "\n")
            for segment_name in final_report.get('segments', {}).keys():
                f.write(f"- {segment_name.replace('_', ' ').title()}\n")
        
        print(f"   - Summary: {summary_file}")
        
        print(f"\n" + "=" * 50)
        print(f"REPORT GENERATION COMPLETE!")
        print(f"=" * 50)
        print(f"Files created:")
        print(f"- {brief_file}")
        print(f"- {gaps_file}")
        print(f"- {report_file}")
        print(f"- {summary_file}")
        print(f"\nYou can now:")
        print(f"1. Open these JSON files in any text editor")
        print(f"2. View the summary.txt file for a quick overview")
        print(f"3. Use these as templates for your own reports")
        
        return {
            'brief_file': brief_file,
            'gaps_file': gaps_file, 
            'report_file': report_file,
            'summary_file': summary_file
        }
        
    except Exception as e:
        print(f"Error generating report: {e}")
        return None

if __name__ == "__main__":
    asyncio.run(generate_complete_report())
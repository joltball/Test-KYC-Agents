#!/usr/bin/env python3
"""
Test the complete KYC system with mock data to verify functionality.
"""
import asyncio
import json
from datetime import datetime
from master_agent import MasterAgent, KYCProcessingResult
from config import get_config

def create_mock_documents():
    """Create mock parsed documents for testing."""
    return [
        {
            'document_name': 'passport.pdf',
            'document_type': 'passport',
            'customer_id': 'TEST_001',
            'parsed_content': {
                'text': 'PASSPORT\nJohn Smith\nDate of Birth: 1985-06-15\nNationality: US',
                'entities': [
                    {'type': 'PERSON', 'mention_text': 'John Smith'},
                    {'type': 'DATE', 'mention_text': '1985-06-15'}
                ],
                'form_fields': []
            },
            'structured_data': {
                'personal_info': {
                    'full_name': 'John Smith',
                    'date_of_birth': '1985-06-15',
                    'nationality': 'US',
                    'document_number': 'P123456789'
                }
            }
        },
        {
            'document_name': 'bank_statement.pdf', 
            'document_type': 'bank_statement',
            'customer_id': 'TEST_001',
            'parsed_content': {
                'text': 'BANK STATEMENT\nAccount Holder: John Smith\nAccount: ****1234\nBalance: $5000',
                'entities': [],
                'form_fields': []
            },
            'structured_data': {
                'financial_info': {
                    'account_holder_name': 'John Smith',
                    'account_number': '****1234',
                    'bank_name': 'Test Bank',
                    'balance': '$5000'
                }
            }
        }
    ]

def create_mock_existing_profile():
    """Create mock existing customer profile."""
    return {
        "customer_id": "TEST_001",
        "personal_information": {
            "data": {
                "full_name": "John Smith",
                "date_of_birth": "1985-06-15"
            },
            "sources": ["manual_entry"]
        },
        "address_information": {
            "addresses": [],
            "sources": []
        },
        "financial_information": {
            "data": {
                "bank_accounts": [],
                "income_sources": []
            }
        },
        "identity_documents": {
            "documents": []
        }
    }

async def test_data_consolidator():
    """Test the Data Consolidator Agent."""
    print("\n" + "="*50)
    print("TESTING DATA CONSOLIDATOR AGENT")
    print("="*50)
    
    try:
        config = get_config()
        
        # Import and test the consolidator directly
        from agents.data_consolidator_agent import DataConsolidatorAgent
        
        consolidator = DataConsolidatorAgent(config.get('data_consolidator', {}))
        mock_documents = create_mock_documents()
        
        print(f"Input: {len(mock_documents)} mock documents")
        
        result = await consolidator.consolidate_documents(mock_documents, "TEST_001")
        
        print(f"SUCCESS: Consolidated data created")
        print(f"- Customer ID: {result.get('customer_id')}")
        print(f"- Source documents: {len(result.get('source_documents', []))}")
        print(f"- Personal info: {bool(result.get('personal_information', {}).get('data'))}")
        print(f"- Financial info: {bool(result.get('financial_information', {}).get('data'))}")
        
        return result
        
    except Exception as e:
        print(f"ERROR in Data Consolidator: {e}")
        return None

async def test_gap_analysis():
    """Test the Gap Analysis Agent."""
    print("\n" + "="*50) 
    print("TESTING GAP ANALYSIS AGENT")
    print("="*50)
    
    try:
        config = get_config()
        
        from agents.gap_analysis_agent import GapAnalysisAgent
        
        analyzer = GapAnalysisAgent(config.get('gap_analysis', {}))
        
        # Create mock unified brief
        unified_brief = {
            'customer_id': 'TEST_001',
            'personal_information': {
                'data': {
                    'full_name': 'John Smith',
                    'date_of_birth': '1985-06-15',
                    'nationality': 'US'
                }
            },
            'financial_information': {
                'data': {
                    'bank_accounts': [{'bank_name': 'Test Bank'}]
                }
            },
            'identity_documents': {
                'documents': [{'document_type': 'passport'}]
            }
        }
        
        existing_profile = create_mock_existing_profile()
        
        print(f"Comparing unified brief vs existing profile...")
        
        result = await analyzer.analyze_gaps(unified_brief, existing_profile, "TEST_001")
        
        print(f"SUCCESS: Gap analysis completed")
        print(f"- Total gaps: {result.get('summary', {}).get('total_gaps', 0)}")
        print(f"- Critical gaps: {result.get('summary', {}).get('critical_gaps', 0)}")
        print(f"- Compliance status: {result.get('compliance_status', 'Unknown')}")
        print(f"- Data quality score: {result.get('data_quality_score', 0.0):.2f}")
        
        return result
        
    except Exception as e:
        print(f"ERROR in Gap Analysis: {e}")
        return None

async def test_profile_generation():
    """Test the Profile Generation Agent."""
    print("\n" + "="*50)
    print("TESTING PROFILE GENERATION AGENT") 
    print("="*50)
    
    try:
        config = get_config()
        
        from agents.profile_generation_agent import ProfileGenerationAgent
        
        generator = ProfileGenerationAgent(config.get('profile_generation', {}))
        
        # Mock data
        unified_brief = {
            'customer_id': 'TEST_001',
            'personal_information': {'data': {'full_name': 'John Smith'}},
            'source_documents': ['passport.pdf', 'bank_statement.pdf']
        }
        
        gap_analysis = {
            'summary': {'total_gaps': 2, 'critical_gaps': 0},
            'compliance_status': 'compliant',
            'data_quality_score': 0.85
        }
        
        print(f"Generating profile report...")
        
        result = await generator.generate_profile_report(unified_brief, gap_analysis, "TEST_001")
        
        print(f"SUCCESS: Profile report generated")
        print(f"- Report segments: {len(result.get('segments', {}))}")
        print(f"- Overall score: {result.get('metadata', {}).get('overall_score', 0.0):.2f}")
        print(f"- Generation method: {result.get('metadata', {}).get('generation_method', 'Unknown')}")
        
        segments = result.get('segments', {})
        print(f"- Available segments: {list(segments.keys())}")
        
        return result
        
    except Exception as e:
        print(f"ERROR in Profile Generation: {e}")
        return None

async def main():
    """Run comprehensive KYC system test."""
    print("KYC AGENTS SYSTEM - COMPREHENSIVE TEST")
    print("="*60)
    print(f"Test started at: {datetime.now().isoformat()}")
    
    test_results = {
        'data_consolidator': False,
        'gap_analysis': False, 
        'profile_generation': False
    }
    
    # Test Data Consolidator
    consolidator_result = await test_data_consolidator()
    test_results['data_consolidator'] = consolidator_result is not None
    
    # Test Gap Analysis
    gap_result = await test_gap_analysis()
    test_results['gap_analysis'] = gap_result is not None
    
    # Test Profile Generation
    profile_result = await test_profile_generation()
    test_results['profile_generation'] = profile_result is not None
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(test_results.values())
    total = len(test_results)
    
    for component, passed in test_results.items():
        status = "PASS" if passed else "FAIL"
        print(f"- {component.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall Result: {passed}/{total} components working")
    
    if passed == total:
        print("\n🎉 SUCCESS: All KYC system components are working!")
        print("Your system is ready for document processing!")
    elif passed >= 2:
        print(f"\n✅ PARTIAL SUCCESS: {passed} out of {total} components working")
        print("Core functionality is available!")
    else:
        print(f"\n❌ SYSTEM ISSUES: Only {passed} components working")
        print("Please check the error messages above")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())
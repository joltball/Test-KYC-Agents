import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import vertexai
from vertexai.generative_models import GenerativeModel
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ProfileSegment:
    """Data class for profile segments."""
    segment_name: str
    content: Dict[str, Any]
    completeness_score: float
    priority: str
    last_updated: str


class ProfileGenerationAgent:
    """
    Profile Generation and Reporting Agent responsible for:
    1. Creating comprehensive customer summary from unified brief and gap analysis
    2. Generating segmented information reports
    3. Providing executive summaries and detailed breakdowns
    4. Formatting reports for different audiences (compliance, business, technical)
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
        # Initialize Vertex AI
        self.vertex_ai_project_id = config.get('vertex_ai_project_id')
        self.vertex_ai_location = config.get('vertex_ai_location', 'us-central1')
        self.vertex_ai_model = config.get('vertex_ai_model', 'gemini-1.5-pro')
        
        if self.vertex_ai_project_id:
            vertexai.init(project=self.vertex_ai_project_id, location=self.vertex_ai_location)
            self.generative_model = GenerativeModel(self.vertex_ai_model)
        
        # Define profile segments
        self.profile_segments = {
            'executive_summary': {'priority': 'high', 'audience': 'management'},
            'identity_verification': {'priority': 'critical', 'audience': 'compliance'},
            'personal_details': {'priority': 'high', 'audience': 'operations'},
            'address_information': {'priority': 'high', 'audience': 'operations'},
            'financial_profile': {'priority': 'medium', 'audience': 'business'},
            'document_summary': {'priority': 'medium', 'audience': 'compliance'},
            'risk_assessment': {'priority': 'high', 'audience': 'risk_management'},
            'compliance_status': {'priority': 'critical', 'audience': 'compliance'},
            'data_quality_report': {'priority': 'medium', 'audience': 'technical'},
            'recommendations': {'priority': 'high', 'audience': 'operations'}
        }
    
    async def generate_profile_report(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """
        Generate comprehensive profile report with segmented information.
        
        Args:
            unified_brief: Consolidated customer data
            gap_analysis: Gap analysis results
            customer_id: Customer identifier
            
        Returns:
            Complete profile report with all segments
        """
        try:
            logger.info(f"Generating profile report for customer {customer_id}")
            
            # Initialize report structure
            profile_report = {
                'customer_id': customer_id,
                'report_timestamp': datetime.now().isoformat(),
                'report_version': '1.0',
                'segments': {},
                'metadata': {
                    'total_segments': len(self.profile_segments),
                    'generation_method': 'ai_enhanced' if self.vertex_ai_project_id else 'template_based',
                    'data_sources': unified_brief.get('source_documents', []),
                    'overall_score': 0.0
                }
            }
            
            # Generate each segment
            for segment_name, segment_config in self.profile_segments.items():
                try:
                    segment = await self._generate_segment(
                        segment_name, unified_brief, gap_analysis, customer_id
                    )
                    profile_report['segments'][segment_name] = segment
                    logger.debug(f"Generated segment: {segment_name}")
                except Exception as e:
                    logger.error(f"Failed to generate segment {segment_name}: {str(e)}")
                    profile_report['segments'][segment_name] = self._create_error_segment(segment_name, str(e))
            
            # Calculate overall scores and metrics
            profile_report['metadata']['overall_score'] = self._calculate_overall_score(
                profile_report['segments'], gap_analysis
            )
            
            # Generate executive summary if Vertex AI is available
            if self.vertex_ai_project_id:
                enhanced_summary = await self._enhance_executive_summary(
                    profile_report['segments']['executive_summary'], 
                    unified_brief, 
                    gap_analysis
                )
                profile_report['segments']['executive_summary']['content'].update(enhanced_summary)
            
            logger.info(f"Profile report generation completed for customer {customer_id}")
            return profile_report
            
        except Exception as e:
            logger.error(f"Error generating profile report for customer {customer_id}: {str(e)}")
            raise
    
    async def _generate_segment(
        self, 
        segment_name: str, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> ProfileSegment:
        """Generate individual profile segment."""
        
        segment_generators = {
            'executive_summary': self._generate_executive_summary,
            'identity_verification': self._generate_identity_verification,
            'personal_details': self._generate_personal_details,
            'address_information': self._generate_address_information,
            'financial_profile': self._generate_financial_profile,
            'document_summary': self._generate_document_summary,
            'risk_assessment': self._generate_risk_assessment,
            'compliance_status': self._generate_compliance_status,
            'data_quality_report': self._generate_data_quality_report,
            'recommendations': self._generate_recommendations
        }
        
        generator_func = segment_generators.get(segment_name)
        if not generator_func:
            raise ValueError(f"No generator found for segment: {segment_name}")
        
        content = await generator_func(unified_brief, gap_analysis, customer_id)
        completeness_score = self._calculate_segment_completeness(content, segment_name)
        
        return ProfileSegment(
            segment_name=segment_name,
            content=content,
            completeness_score=completeness_score,
            priority=self.profile_segments[segment_name]['priority'],
            last_updated=datetime.now().isoformat()
        ).__dict__
    
    async def _generate_executive_summary(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate executive summary segment."""
        personal_info = unified_brief.get('personal_information', {}).get('data', {})
        identity_docs = unified_brief.get('identity_documents', {}).get('documents', [])
        gap_summary = gap_analysis.get('summary', {})
        
        return {
            'customer_overview': {
                'customer_id': customer_id,
                'full_name': personal_info.get('full_name', 'Not provided'),
                'date_of_birth': personal_info.get('date_of_birth', 'Not provided'),
                'nationality': personal_info.get('nationality', 'Not provided'),
                'primary_document_type': identity_docs[0].get('document_type', 'None') if identity_docs else 'None'
            },
            'kyc_status': {
                'overall_status': gap_analysis.get('compliance_status', 'pending'),
                'data_quality_score': gap_analysis.get('data_quality_score', 0.0),
                'total_documents': unified_brief.get('consolidation_metadata', {}).get('total_documents', 0),
                'critical_issues': gap_summary.get('critical_gaps', 0),
                'requires_attention': gap_summary.get('high_priority_gaps', 0)
            },
            'key_findings': self._extract_key_findings(unified_brief, gap_analysis),
            'next_steps': self._generate_next_steps(gap_analysis)
        }
    
    async def _generate_identity_verification(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate identity verification segment."""
        identity_info = unified_brief.get('identity_documents', {})
        personal_info = unified_brief.get('personal_information', {}).get('data', {})
        identity_gaps = gap_analysis.get('detailed_gaps', {}).get('identity_documents', [])
        
        verification_status = 'verified'
        if any(gap.get('severity') == 'critical' for gap in identity_gaps):
            verification_status = 'failed'
        elif identity_gaps:
            verification_status = 'partial'
        
        return {
            'verification_status': verification_status,
            'verified_identity': {
                'full_name': personal_info.get('full_name', 'Not verified'),
                'date_of_birth': personal_info.get('date_of_birth', 'Not verified'),
                'place_of_birth': personal_info.get('place_of_birth', 'Not provided'),
                'nationality': personal_info.get('nationality', 'Not verified'),
                'gender': personal_info.get('gender', 'Not provided')
            },
            'supporting_documents': [
                {
                    'type': doc.get('document_type', 'Unknown'),
                    'number': doc.get('document_number', 'Not provided'),
                    'issue_date': doc.get('issue_date', 'Not provided'),
                    'expiry_date': doc.get('expiry_date', 'Not provided'),
                    'issuing_authority': doc.get('issuing_authority', 'Not provided'),
                    'verification_status': doc.get('verification_status', 'pending')
                }
                for doc in identity_info.get('documents', [])
            ],
            'verification_issues': [
                {
                    'issue': gap.get('field_name', ''),
                    'severity': gap.get('severity', ''),
                    'description': gap.get('recommendation', '')
                }
                for gap in identity_gaps
            ]
        }
    
    async def _generate_personal_details(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate personal details segment."""
        personal_info = unified_brief.get('personal_information', {}).get('data', {})
        personal_gaps = gap_analysis.get('detailed_gaps', {}).get('personal_information', [])
        
        return {
            'basic_information': {
                'full_name': personal_info.get('full_name', 'Not provided'),
                'date_of_birth': personal_info.get('date_of_birth', 'Not provided'),
                'place_of_birth': personal_info.get('place_of_birth', 'Not provided'),
                'nationality': personal_info.get('nationality', 'Not provided'),
                'gender': personal_info.get('gender', 'Not provided')
            },
            'data_completeness': {
                'completion_percentage': self._calculate_personal_completeness(personal_info),
                'missing_fields': [gap.get('field_name', '') for gap in personal_gaps if gap.get('gap_type') == 'missing'],
                'conflicting_fields': [gap.get('field_name', '') for gap in personal_gaps if gap.get('gap_type') == 'conflicting']
            },
            'data_sources': unified_brief.get('personal_information', {}).get('sources', []),
            'last_updated': unified_brief.get('personal_information', {}).get('last_updated', 'Unknown')
        }
    
    async def _generate_address_information(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate address information segment."""
        address_info = unified_brief.get('address_information', {})
        addresses = address_info.get('addresses', [])
        address_gaps = gap_analysis.get('detailed_gaps', {}).get('address_information', [])
        
        return {
            'current_addresses': [
                {
                    'type': addr.get('type', 'Unknown'),
                    'address_details': addr.get('address', {}),
                    'source': addr.get('source', 'Unknown'),
                    'verification_status': 'pending'
                }
                for addr in addresses
            ],
            'address_verification': {
                'total_addresses': len(addresses),
                'verified_addresses': 0,  # Placeholder for verification logic
                'conflicting_addresses': len([gap for gap in address_gaps if gap.get('gap_type') == 'conflicting']),
                'missing_address_proof': len([gap for gap in address_gaps if gap.get('gap_type') == 'missing'])
            },
            'data_sources': address_info.get('sources', []),
            'issues': [
                {
                    'type': gap.get('gap_type', ''),
                    'description': gap.get('recommendation', ''),
                    'severity': gap.get('severity', '')
                }
                for gap in address_gaps
            ]
        }
    
    async def _generate_financial_profile(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate financial profile segment."""
        financial_info = unified_brief.get('financial_information', {}).get('data', {})
        financial_gaps = gap_analysis.get('detailed_gaps', {}).get('financial_information', [])
        
        return {
            'banking_information': {
                'total_accounts': len(financial_info.get('bank_accounts', [])),
                'accounts': [
                    {
                        'bank_name': acc.get('bank_name', 'Not provided'),
                        'account_type': 'Unknown',  # Could be enhanced
                        'account_number_masked': self._mask_account_number(acc.get('account_number', '')),
                        'currency': acc.get('currency', 'Not provided'),
                        'balance': acc.get('balance', 'Not provided'),
                        'statement_period': acc.get('statement_period', 'Not provided')
                    }
                    for acc in financial_info.get('bank_accounts', [])
                ]
            },
            'income_information': {
                'income_sources': len(financial_info.get('income_sources', [])),
                'employment_status': 'Employed' if financial_info.get('employment_info', {}).get('employer') else 'Unknown',
                'employer': financial_info.get('employment_info', {}).get('employer', 'Not provided'),
                'income_details': [
                    {
                        'amount': inc.get('income_amount', 'Not provided'),
                        'currency': inc.get('currency', 'Not provided'),
                        'source': inc.get('employer', 'Not provided')
                    }
                    for inc in financial_info.get('income_sources', [])
                ]
            },
            'financial_risk_indicators': {
                'multiple_accounts': len(financial_info.get('bank_accounts', [])) > 1,
                'incomplete_financial_data': len(financial_gaps) > 0,
                'risk_level': 'Low'  # Placeholder for risk assessment
            }
        }
    
    async def _generate_document_summary(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate document summary segment."""
        source_docs = unified_brief.get('source_documents', [])
        identity_docs = unified_brief.get('identity_documents', {}).get('documents', [])
        consolidation_metadata = unified_brief.get('consolidation_metadata', {})
        
        return {
            'document_inventory': {
                'total_documents': len(source_docs),
                'document_types': consolidation_metadata.get('document_types', []),
                'identity_documents': len(identity_docs),
                'financial_documents': len([doc for doc in source_docs if 'bank' in doc.lower() or 'statement' in doc.lower()]),
                'address_proof_documents': len([doc for doc in source_docs if 'utility' in doc.lower() or 'bill' in doc.lower()])
            },
            'document_details': [
                {
                    'filename': doc_name,
                    'category': self._categorize_document(doc_name),
                    'processing_status': 'processed',
                    'extraction_quality': 'good'  # Placeholder
                }
                for doc_name in source_docs
            ],
            'processing_metadata': {
                'processing_timestamp': unified_brief.get('consolidation_timestamp', 'Unknown'),
                'conflicts_detected': len(consolidation_metadata.get('conflicts_detected', [])),
                'confidence_score': consolidation_metadata.get('confidence_score', 0.0)
            }
        }
    
    async def _generate_risk_assessment(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate risk assessment segment."""
        gap_summary = gap_analysis.get('summary', {})
        compliance_status = gap_analysis.get('compliance_status', 'pending')
        
        # Calculate risk score based on gaps and data quality
        risk_score = self._calculate_risk_score(gap_analysis, unified_brief)
        risk_level = self._determine_risk_level(risk_score)
        
        return {
            'overall_risk': {
                'risk_level': risk_level,
                'risk_score': risk_score,
                'compliance_status': compliance_status
            },
            'risk_factors': {
                'identity_verification_risk': 'High' if gap_summary.get('critical_gaps', 0) > 0 else 'Low',
                'data_completeness_risk': 'High' if gap_analysis.get('data_quality_score', 1.0) < 0.7 else 'Low',
                'document_authenticity_risk': 'Medium',  # Placeholder
                'address_verification_risk': 'Medium' if not unified_brief.get('address_information', {}).get('addresses') else 'Low'
            },
            'mitigation_recommendations': [
                'Complete identity document verification',
                'Obtain additional address proof',
                'Verify financial information',
                'Conduct enhanced due diligence if high risk'
            ],
            'regulatory_considerations': {
                'aml_status': 'pending_review',
                'sanctions_screening': 'required',
                'pep_screening': 'required'
            }
        }
    
    async def _generate_compliance_status(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate compliance status segment."""
        gap_summary = gap_analysis.get('summary', {})
        compliance_status = gap_analysis.get('compliance_status', 'pending')
        
        return {
            'kyc_compliance': {
                'overall_status': compliance_status,
                'completion_percentage': self._calculate_compliance_percentage(gap_analysis),
                'critical_requirements_met': gap_summary.get('critical_gaps', 0) == 0,
                'last_review_date': datetime.now().isoformat()
            },
            'regulatory_requirements': {
                'identity_verification': 'Complete' if gap_summary.get('critical_gaps', 0) == 0 else 'Incomplete',
                'address_verification': 'Complete' if unified_brief.get('address_information', {}).get('addresses') else 'Incomplete',
                'financial_information': 'Complete' if unified_brief.get('financial_information', {}).get('data', {}).get('bank_accounts') else 'Incomplete',
                'document_authenticity': 'Pending',
                'sanctions_screening': 'Required',
                'ongoing_monitoring': 'Required'
            },
            'compliance_gaps': [
                {
                    'requirement': gap.get('field_name', ''),
                    'status': 'Non-compliant' if gap.get('severity') in ['critical', 'high'] else 'Attention needed',
                    'action_required': gap.get('recommendation', ''),
                    'deadline': 'Immediate' if gap.get('severity') == 'critical' else '30 days'
                }
                for gap in gap_analysis.get('detailed_gaps', {}).get('personal_information', [])[:5]  # Top 5
            ]
        }
    
    async def _generate_data_quality_report(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate data quality report segment."""
        return {
            'quality_metrics': {
                'overall_score': gap_analysis.get('data_quality_score', 0.0),
                'completeness_score': self._calculate_overall_completeness(unified_brief),
                'accuracy_score': 1.0 - (gap_analysis.get('summary', {}).get('total_gaps', 0) * 0.1),  # Simple calculation
                'consistency_score': unified_brief.get('data_validation', {}).get('consistency_score', 1.0)
            },
            'data_issues': {
                'missing_fields': len([gap for section in gap_analysis.get('detailed_gaps', {}).values() for gap in section if gap.get('gap_type') == 'missing']),
                'conflicting_data': len([gap for section in gap_analysis.get('detailed_gaps', {}).values() for gap in section if gap.get('gap_type') == 'conflicting']),
                'outdated_information': len([gap for section in gap_analysis.get('detailed_gaps', {}).values() for gap in section if gap.get('gap_type') == 'outdated'])
            },
            'source_reliability': {
                'primary_documents': len(unified_brief.get('identity_documents', {}).get('documents', [])),
                'supporting_documents': len(unified_brief.get('source_documents', [])) - len(unified_brief.get('identity_documents', {}).get('documents', [])),
                'document_confidence': unified_brief.get('consolidation_metadata', {}).get('confidence_score', 0.0)
            }
        }
    
    async def _generate_recommendations(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Generate recommendations segment."""
        recommendations = gap_analysis.get('recommendations', [])
        
        return {
            'immediate_actions': [
                rec for rec in recommendations if rec.get('priority') == 'URGENT'
            ],
            'short_term_actions': [
                rec for rec in recommendations if rec.get('priority') == 'HIGH'
            ],
            'long_term_improvements': [
                rec for rec in recommendations if rec.get('priority') == 'MEDIUM'
            ],
            'process_improvements': [
                {
                    'area': 'Document Collection',
                    'recommendation': 'Implement automated document classification',
                    'benefit': 'Improved processing efficiency'
                },
                {
                    'area': 'Data Validation',
                    'recommendation': 'Setup real-time conflict detection',
                    'benefit': 'Faster issue resolution'
                }
            ]
        }
    
    def _extract_key_findings(
        self, 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any]
    ) -> List[str]:
        """Extract key findings from the analysis."""
        findings = []
        
        # Check for critical issues
        critical_gaps = gap_analysis.get('summary', {}).get('critical_gaps', 0)
        if critical_gaps > 0:
            findings.append(f"Critical compliance issues identified: {critical_gaps} gaps require immediate attention")
        
        # Check data quality
        data_quality = gap_analysis.get('data_quality_score', 1.0)
        if data_quality < 0.7:
            findings.append(f"Data quality concerns: {data_quality:.2f} score indicates significant gaps")
        
        # Check document availability
        doc_count = len(unified_brief.get('source_documents', []))
        if doc_count >= 3:
            findings.append(f"Comprehensive document set: {doc_count} documents processed successfully")
        else:
            findings.append(f"Limited documentation: Only {doc_count} documents available")
        
        return findings[:5]  # Top 5 findings
    
    def _generate_next_steps(self, gap_analysis: Dict[str, Any]) -> List[str]:
        """Generate next steps based on gap analysis."""
        next_steps = []
        
        critical_gaps = gap_analysis.get('summary', {}).get('critical_gaps', 0)
        high_gaps = gap_analysis.get('summary', {}).get('high_priority_gaps', 0)
        
        if critical_gaps > 0:
            next_steps.append("Resolve critical compliance gaps immediately")
        
        if high_gaps > 0:
            next_steps.append("Address high-priority data gaps within 48 hours")
        
        next_steps.extend([
            "Complete document verification process",
            "Update customer profile with new information",
            "Schedule compliance review"
        ])
        
        return next_steps[:5]
    
    def _calculate_segment_completeness(self, content: Dict[str, Any], segment_name: str) -> float:
        """Calculate completeness score for a segment."""
        # Simple calculation based on non-empty values
        total_fields = self._count_total_fields(content)
        filled_fields = self._count_filled_fields(content)
        
        return filled_fields / total_fields if total_fields > 0 else 0.0
    
    def _count_total_fields(self, obj: Any) -> int:
        """Recursively count total fields in nested dict/list structure."""
        if isinstance(obj, dict):
            return sum(self._count_total_fields(v) for v in obj.values())
        elif isinstance(obj, list):
            return sum(self._count_total_fields(item) for item in obj)
        else:
            return 1
    
    def _count_filled_fields(self, obj: Any) -> int:
        """Recursively count non-empty fields in nested dict/list structure."""
        if isinstance(obj, dict):
            return sum(self._count_filled_fields(v) for v in obj.values())
        elif isinstance(obj, list):
            return sum(self._count_filled_fields(item) for item in obj) if obj else 0
        else:
            return 1 if obj and str(obj).strip() and str(obj) != 'Not provided' else 0
    
    def _calculate_overall_score(
        self, 
        segments: Dict[str, Any], 
        gap_analysis: Dict[str, Any]
    ) -> float:
        """Calculate overall profile score."""
        segment_scores = [
            seg.get('completeness_score', 0.0) 
            for seg in segments.values() 
            if isinstance(seg, dict)
        ]
        
        avg_completeness = sum(segment_scores) / len(segment_scores) if segment_scores else 0.0
        data_quality = gap_analysis.get('data_quality_score', 0.0)
        
        return (avg_completeness + data_quality) / 2.0
    
    async def _enhance_executive_summary(
        self, 
        base_summary: Dict[str, Any], 
        unified_brief: Dict[str, Any], 
        gap_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enhance executive summary using Vertex AI."""
        try:
            if not self.vertex_ai_project_id:
                return {}
            
            system_instruction = "You are a KYC compliance expert providing executive insights."
            
            prompt = f"""
Enhance this KYC executive summary with professional insights:

Current Summary:
{json.dumps(base_summary, indent=2)}

Gap Analysis Data:
{json.dumps(gap_analysis.get('summary', {}), indent=2)}

Provide enhanced insights including:
1. Risk assessment summary
2. Business impact analysis
3. Strategic recommendations
4. Compliance outlook

Return JSON with enhanced fields only.
"""
            
            full_prompt = f"{system_instruction}\n\n{prompt}"
            
            response = await asyncio.to_thread(
                self.generative_model.generate_content,
                full_prompt,
                generation_config={
                    "temperature": 0.3,
                    "max_output_tokens": 800,
                    "top_p": 0.8,
                    "top_k": 40
                }
            )
            
            return json.loads(response.text.strip())
            
        except Exception as e:
            logger.error(f"Failed to enhance executive summary: {str(e)}")
            return {}
    
    def _create_error_segment(self, segment_name: str, error_message: str) -> Dict[str, Any]:
        """Create error segment when generation fails."""
        return {
            'segment_name': segment_name,
            'content': {
                'error': f"Failed to generate {segment_name}",
                'details': error_message,
                'status': 'generation_failed'
            },
            'completeness_score': 0.0,
            'priority': self.profile_segments.get(segment_name, {}).get('priority', 'medium'),
            'last_updated': datetime.now().isoformat()
        }
    
    # Utility methods
    def _calculate_personal_completeness(self, personal_info: Dict[str, Any]) -> float:
        """Calculate completeness of personal information."""
        required_fields = ['full_name', 'date_of_birth', 'nationality']
        filled_fields = sum(1 for field in required_fields if personal_info.get(field))
        return (filled_fields / len(required_fields)) * 100
    
    def _mask_account_number(self, account_number: str) -> str:
        """Mask account number for security."""
        if not account_number or len(account_number) < 4:
            return account_number
        return '*' * (len(account_number) - 4) + account_number[-4:]
    
    def _categorize_document(self, doc_name: str) -> str:
        """Categorize document based on filename."""
        doc_name_lower = doc_name.lower()
        
        if any(term in doc_name_lower for term in ['passport', 'license', 'id']):
            return 'Identity Document'
        elif any(term in doc_name_lower for term in ['bank', 'statement']):
            return 'Financial Document'
        elif any(term in doc_name_lower for term in ['utility', 'bill']):
            return 'Address Proof'
        else:
            return 'Other'
    
    def _calculate_risk_score(
        self, 
        gap_analysis: Dict[str, Any], 
        unified_brief: Dict[str, Any]
    ) -> float:
        """Calculate risk score based on gaps and data quality."""
        gap_summary = gap_analysis.get('summary', {})
        
        # Risk factors
        critical_penalty = gap_summary.get('critical_gaps', 0) * 0.3
        high_penalty = gap_summary.get('high_priority_gaps', 0) * 0.2
        data_quality_penalty = (1.0 - gap_analysis.get('data_quality_score', 1.0)) * 0.3
        
        total_penalty = critical_penalty + high_penalty + data_quality_penalty
        risk_score = min(1.0, total_penalty)
        
        return round(risk_score, 2)
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """Determine risk level based on score."""
        if risk_score >= 0.7:
            return 'High'
        elif risk_score >= 0.4:
            return 'Medium'
        else:
            return 'Low'
    
    def _calculate_compliance_percentage(self, gap_analysis: Dict[str, Any]) -> float:
        """Calculate compliance completion percentage."""
        gap_summary = gap_analysis.get('summary', {})
        total_gaps = gap_summary.get('total_gaps', 0)
        critical_gaps = gap_summary.get('critical_gaps', 0)
        
        if critical_gaps > 0:
            return 0.0  # Non-compliant if critical gaps exist
        
        # Base compliance on data quality score
        return gap_analysis.get('data_quality_score', 0.0) * 100
    
    def _calculate_overall_completeness(self, unified_brief: Dict[str, Any]) -> float:
        """Calculate overall data completeness."""
        sections = ['personal_information', 'address_information', 'financial_information', 'identity_documents']
        completeness_scores = []
        
        for section in sections:
            section_data = unified_brief.get(section, {})
            if section_data:
                completeness_scores.append(1.0)
            else:
                completeness_scores.append(0.0)
        
        return sum(completeness_scores) / len(completeness_scores) if completeness_scores else 0.0
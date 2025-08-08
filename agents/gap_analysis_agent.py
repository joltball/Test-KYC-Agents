import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import vertexai
from vertexai.generative_models import GenerativeModel
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class GapAnalysisResult:
    """Data class for gap analysis results."""
    field_name: str
    gap_type: str  # 'missing', 'different', 'outdated', 'conflicting'
    brief_value: Any
    profile_value: Any
    severity: str  # 'critical', 'high', 'medium', 'low'
    recommendation: str


class GapAnalysisAgent:
    """
    Gap Analysis Agent responsible for:
    1. Comparing unified brief with existing customer profile
    2. Identifying missing, outdated, or conflicting information
    3. Categorizing gaps by severity and type
    4. Generating actionable recommendations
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
        
        # Define critical fields for KYC compliance
        self.critical_fields = {
            'personal_information': ['full_name', 'date_of_birth', 'nationality'],
            'identity_documents': ['documents'],
            'address_information': ['addresses'],
            'financial_information': ['bank_accounts']
        }
        
        # Define field comparison rules
        self.comparison_rules = {
            'exact_match': ['document_number', 'account_number'],
            'date_comparison': ['date_of_birth', 'issue_date', 'expiry_date'],
            'name_similarity': ['full_name', 'account_holder_name'],
            'address_similarity': ['street', 'city', 'full_address']
        }
    
    async def analyze_gaps(
        self, 
        unified_brief: Dict[str, Any], 
        existing_customer_profile: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """
        Main gap analysis method comparing unified brief with existing customer profile.
        
        Args:
            unified_brief: Consolidated customer data from DataConsolidatorAgent
            existing_customer_profile: Current customer profile from database
            customer_id: Customer identifier
            
        Returns:
            Comprehensive gap analysis report
        """
        try:
            logger.info(f"Starting gap analysis for customer {customer_id}")
            
            if not unified_brief or not existing_customer_profile:
                raise ValueError("Both unified_brief and existing_customer_profile are required")
            
            # Initialize gap analysis results
            gap_results = {
                'customer_id': customer_id,
                'analysis_timestamp': datetime.now().isoformat(),
                'summary': {
                    'total_gaps': 0,
                    'critical_gaps': 0,
                    'high_priority_gaps': 0,
                    'medium_priority_gaps': 0,
                    'low_priority_gaps': 0
                },
                'detailed_gaps': {
                    'personal_information': [],
                    'identity_documents': [],
                    'address_information': [],
                    'financial_information': []
                },
                'recommendations': [],
                'compliance_status': 'pending',
                'data_quality_score': 0.0
            }
            
            # Analyze each major section
            personal_gaps = await self._analyze_personal_information_gaps(
                unified_brief.get('personal_information', {}),
                existing_customer_profile.get('personal_information', {}),
                customer_id
            )
            
            identity_gaps = await self._analyze_identity_documents_gaps(
                unified_brief.get('identity_documents', {}),
                existing_customer_profile.get('identity_documents', {}),
                customer_id
            )
            
            address_gaps = await self._analyze_address_information_gaps(
                unified_brief.get('address_information', {}),
                existing_customer_profile.get('address_information', {}),
                customer_id
            )
            
            financial_gaps = await self._analyze_financial_information_gaps(
                unified_brief.get('financial_information', {}),
                existing_customer_profile.get('financial_information', {}),
                customer_id
            )
            
            # Consolidate all gaps
            all_gaps = personal_gaps + identity_gaps + address_gaps + financial_gaps
            
            # Categorize gaps by section
            gap_results['detailed_gaps']['personal_information'] = personal_gaps
            gap_results['detailed_gaps']['identity_documents'] = identity_gaps
            gap_results['detailed_gaps']['address_information'] = address_gaps
            gap_results['detailed_gaps']['financial_information'] = financial_gaps
            
            # Calculate summary statistics
            gap_results['summary'] = self._calculate_gap_summary(all_gaps)
            
            # Generate recommendations
            gap_results['recommendations'] = await self._generate_recommendations(all_gaps, customer_id)
            
            # Determine compliance status
            gap_results['compliance_status'] = self._determine_compliance_status(all_gaps)
            
            # Calculate data quality score
            gap_results['data_quality_score'] = self._calculate_data_quality_score(all_gaps, unified_brief, existing_customer_profile)
            
            logger.info(f"Gap analysis completed for customer {customer_id}. Found {gap_results['summary']['total_gaps']} gaps")
            
            return gap_results
            
        except Exception as e:
            logger.error(f"Error analyzing gaps for customer {customer_id}: {str(e)}")
            raise
    
    async def _analyze_personal_information_gaps(
        self, 
        brief_personal: Dict[str, Any], 
        profile_personal: Dict[str, Any], 
        customer_id: str
    ) -> List[GapAnalysisResult]:
        """Analyze gaps in personal information."""
        gaps = []
        
        brief_data = brief_personal.get('data', {})
        profile_data = profile_personal.get('data', {})
        
        # Check for missing critical fields
        for field in self.critical_fields['personal_information']:
            brief_value = brief_data.get(field)
            profile_value = profile_data.get(field)
            
            if not profile_value and brief_value:
                # New data available
                gaps.append(GapAnalysisResult(
                    field_name=f"personal_information.{field}",
                    gap_type="missing",
                    brief_value=brief_value,
                    profile_value=profile_value,
                    severity="critical" if field in ['full_name', 'date_of_birth'] else "high",
                    recommendation=f"Add {field} to customer profile from document data"
                ))
            elif profile_value and brief_value and profile_value != brief_value:
                # Conflicting data
                severity = await self._assess_conflict_severity(field, brief_value, profile_value)
                gaps.append(GapAnalysisResult(
                    field_name=f"personal_information.{field}",
                    gap_type="conflicting",
                    brief_value=brief_value,
                    profile_value=profile_value,
                    severity=severity,
                    recommendation=f"Verify and resolve conflict in {field} between profile and documents"
                ))
            elif profile_value and not brief_value:
                # Missing from documents but exists in profile
                gaps.append(GapAnalysisResult(
                    field_name=f"personal_information.{field}",
                    gap_type="missing_from_documents",
                    brief_value=brief_value,
                    profile_value=profile_value,
                    severity="medium",
                    recommendation=f"Verify {field} in profile against source documents"
                ))
        
        # Check additional fields that might be new
        all_fields = set(list(brief_data.keys()) + list(profile_data.keys()))
        for field in all_fields:
            if field not in self.critical_fields['personal_information']:
                brief_value = brief_data.get(field)
                profile_value = profile_data.get(field)
                
                if brief_value and not profile_value:
                    gaps.append(GapAnalysisResult(
                        field_name=f"personal_information.{field}",
                        gap_type="missing",
                        brief_value=brief_value,
                        profile_value=profile_value,
                        severity="low",
                        recommendation=f"Consider adding {field} to customer profile"
                    ))
        
        return gaps
    
    async def _analyze_identity_documents_gaps(
        self, 
        brief_identity: Dict[str, Any], 
        profile_identity: Dict[str, Any], 
        customer_id: str
    ) -> List[GapAnalysisResult]:
        """Analyze gaps in identity documents."""
        gaps = []
        
        brief_docs = brief_identity.get('documents', [])
        profile_docs = profile_identity.get('documents', [])
        
        # Create mappings by document type
        brief_doc_map = {doc['document_type']: doc for doc in brief_docs}
        profile_doc_map = {doc['document_type']: doc for doc in profile_docs}
        
        # Check for new documents
        for doc_type, doc_info in brief_doc_map.items():
            if doc_type not in profile_doc_map:
                gaps.append(GapAnalysisResult(
                    field_name=f"identity_documents.{doc_type}",
                    gap_type="missing",
                    brief_value=doc_info,
                    profile_value=None,
                    severity="high",
                    recommendation=f"Add {doc_type} to customer profile"
                ))
            else:
                # Compare document details
                profile_doc = profile_doc_map[doc_type]
                doc_gaps = self._compare_documents(doc_info, profile_doc, doc_type)
                gaps.extend(doc_gaps)
        
        # Check for documents in profile but not in brief
        for doc_type, doc_info in profile_doc_map.items():
            if doc_type not in brief_doc_map:
                gaps.append(GapAnalysisResult(
                    field_name=f"identity_documents.{doc_type}",
                    gap_type="missing_from_documents",
                    brief_value=None,
                    profile_value=doc_info,
                    severity="medium",
                    recommendation=f"Verify {doc_type} in profile - not found in current documents"
                ))
        
        return gaps
    
    async def _analyze_address_information_gaps(
        self, 
        brief_address: Dict[str, Any], 
        profile_address: Dict[str, Any], 
        customer_id: str
    ) -> List[GapAnalysisResult]:
        """Analyze gaps in address information."""
        gaps = []
        
        brief_addresses = brief_address.get('addresses', [])
        profile_addresses = profile_address.get('addresses', [])
        
        # Check if we have any addresses at all
        if not profile_addresses and brief_addresses:
            gaps.append(GapAnalysisResult(
                field_name="address_information.addresses",
                gap_type="missing",
                brief_value=brief_addresses,
                profile_value=profile_addresses,
                severity="critical",
                recommendation="Add address information to customer profile from documents"
            ))
        elif profile_addresses and not brief_addresses:
            gaps.append(GapAnalysisResult(
                field_name="address_information.addresses",
                gap_type="missing_from_documents",
                brief_value=brief_addresses,
                profile_value=profile_addresses,
                severity="high",
                recommendation="Verify existing address information against current documents"
            ))
        elif brief_addresses and profile_addresses:
            # Compare addresses for updates
            address_matches = self._find_address_matches(brief_addresses, profile_addresses)
            
            if not address_matches:
                gaps.append(GapAnalysisResult(
                    field_name="address_information.addresses",
                    gap_type="different",
                    brief_value=brief_addresses,
                    profile_value=profile_addresses,
                    severity="high",
                    recommendation="Update address information - new addresses found in documents"
                ))
        
        return gaps
    
    async def _analyze_financial_information_gaps(
        self, 
        brief_financial: Dict[str, Any], 
        profile_financial: Dict[str, Any], 
        customer_id: str
    ) -> List[GapAnalysisResult]:
        """Analyze gaps in financial information."""
        gaps = []
        
        brief_data = brief_financial.get('data', {})
        profile_data = profile_financial.get('data', {})
        
        # Check bank accounts
        brief_accounts = brief_data.get('bank_accounts', [])
        profile_accounts = profile_data.get('bank_accounts', [])
        
        if brief_accounts and not profile_accounts:
            gaps.append(GapAnalysisResult(
                field_name="financial_information.bank_accounts",
                gap_type="missing",
                brief_value=brief_accounts,
                profile_value=profile_accounts,
                severity="high",
                recommendation="Add bank account information to customer profile"
            ))
        elif brief_accounts and profile_accounts:
            # Compare accounts
            new_accounts = self._find_new_accounts(brief_accounts, profile_accounts)
            if new_accounts:
                gaps.append(GapAnalysisResult(
                    field_name="financial_information.bank_accounts",
                    gap_type="missing",
                    brief_value=new_accounts,
                    profile_value=profile_accounts,
                    severity="medium",
                    recommendation=f"Add {len(new_accounts)} new bank account(s) to profile"
                ))
        
        # Check income information
        brief_income = brief_data.get('income_sources', [])
        profile_income = profile_data.get('income_sources', [])
        
        if brief_income and not profile_income:
            gaps.append(GapAnalysisResult(
                field_name="financial_information.income_sources",
                gap_type="missing",
                brief_value=brief_income,
                profile_value=profile_income,
                severity="medium",
                recommendation="Add income information to customer profile"
            ))
        
        # Check employment information
        brief_employment = brief_data.get('employment_info', {})
        profile_employment = profile_data.get('employment_info', {})
        
        if brief_employment.get('employer') and not profile_employment.get('employer'):
            gaps.append(GapAnalysisResult(
                field_name="financial_information.employment_info",
                gap_type="missing",
                brief_value=brief_employment,
                profile_value=profile_employment,
                severity="medium",
                recommendation="Add employment information to customer profile"
            ))
        
        return gaps
    
    def _compare_documents(
        self, 
        brief_doc: Dict[str, Any], 
        profile_doc: Dict[str, Any], 
        doc_type: str
    ) -> List[GapAnalysisResult]:
        """Compare two documents for differences."""
        gaps = []
        
        # Compare document numbers
        brief_num = brief_doc.get('document_number')
        profile_num = profile_doc.get('document_number')
        
        if brief_num and profile_num and brief_num != profile_num:
            gaps.append(GapAnalysisResult(
                field_name=f"identity_documents.{doc_type}.document_number",
                gap_type="conflicting",
                brief_value=brief_num,
                profile_value=profile_num,
                severity="critical",
                recommendation=f"Resolve document number conflict for {doc_type}"
            ))
        elif brief_num and not profile_num:
            gaps.append(GapAnalysisResult(
                field_name=f"identity_documents.{doc_type}.document_number",
                gap_type="missing",
                brief_value=brief_num,
                profile_value=profile_num,
                severity="high",
                recommendation=f"Add document number for {doc_type}"
            ))
        
        # Compare expiry dates
        brief_expiry = brief_doc.get('expiry_date')
        profile_expiry = profile_doc.get('expiry_date')
        
        if brief_expiry and profile_expiry and brief_expiry != profile_expiry:
            gaps.append(GapAnalysisResult(
                field_name=f"identity_documents.{doc_type}.expiry_date",
                gap_type="different",
                brief_value=brief_expiry,
                profile_value=profile_expiry,
                severity="high",
                recommendation=f"Update expiry date for {doc_type}"
            ))
        
        return gaps
    
    def _find_address_matches(
        self, 
        brief_addresses: List[Dict[str, Any]], 
        profile_addresses: List[Dict[str, Any]]
    ) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
        """Find matching addresses between brief and profile."""
        matches = []
        # Simple matching logic - can be enhanced with fuzzy matching
        for brief_addr in brief_addresses:
            for profile_addr in profile_addresses:
                if self._addresses_similar(brief_addr, profile_addr):
                    matches.append((brief_addr, profile_addr))
                    break
        return matches
    
    def _addresses_similar(self, addr1: Dict[str, Any], addr2: Dict[str, Any]) -> bool:
        """Simple address similarity check."""
        addr1_str = str(addr1.get('address', {})).lower()
        addr2_str = str(addr2.get('address', {})).lower()
        
        # Basic similarity check - can be enhanced
        return addr1_str == addr2_str
    
    def _find_new_accounts(
        self, 
        brief_accounts: List[Dict[str, Any]], 
        profile_accounts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Find accounts in brief that are not in profile."""
        profile_account_numbers = {acc.get('account_number') for acc in profile_accounts if acc.get('account_number')}
        
        new_accounts = []
        for account in brief_accounts:
            if account.get('account_number') not in profile_account_numbers:
                new_accounts.append(account)
        
        return new_accounts
    
    async def _assess_conflict_severity(
        self, 
        field_name: str, 
        brief_value: Any, 
        profile_value: Any
    ) -> str:
        """Assess the severity of a data conflict."""
        if field_name in ['full_name', 'date_of_birth', 'document_number']:
            return "critical"
        elif field_name in ['nationality', 'place_of_birth']:
            return "high"
        else:
            return "medium"
    
    def _calculate_gap_summary(self, gaps: List[GapAnalysisResult]) -> Dict[str, int]:
        """Calculate summary statistics for gaps."""
        summary = {
            'total_gaps': len(gaps),
            'critical_gaps': 0,
            'high_priority_gaps': 0,
            'medium_priority_gaps': 0,
            'low_priority_gaps': 0
        }
        
        for gap in gaps:
            if gap.severity == 'critical':
                summary['critical_gaps'] += 1
            elif gap.severity == 'high':
                summary['high_priority_gaps'] += 1
            elif gap.severity == 'medium':
                summary['medium_priority_gaps'] += 1
            elif gap.severity == 'low':
                summary['low_priority_gaps'] += 1
        
        return summary
    
    async def _generate_recommendations(
        self, 
        gaps: List[GapAnalysisResult], 
        customer_id: str
    ) -> List[Dict[str, Any]]:
        """Generate actionable recommendations based on gaps."""
        recommendations = []
        
        # Group gaps by type and priority
        critical_gaps = [g for g in gaps if g.severity == 'critical']
        high_gaps = [g for g in gaps if g.severity == 'high']
        
        if critical_gaps:
            recommendations.append({
                'priority': 'URGENT',
                'category': 'critical_data_issues',
                'title': 'Critical Data Issues Require Immediate Attention',
                'description': f'Found {len(critical_gaps)} critical data gaps that must be resolved for compliance',
                'actions': [gap.recommendation for gap in critical_gaps[:5]],  # Top 5
                'impact': 'KYC compliance at risk'
            })
        
        if high_gaps:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'data_updates',
                'title': 'Update Customer Profile',
                'description': f'Found {len(high_gaps)} high-priority data updates needed',
                'actions': [gap.recommendation for gap in high_gaps[:5]],  # Top 5
                'impact': 'Improved data accuracy and completeness'
            })
        
        # Add general recommendations
        if len(gaps) > 0:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'data_quality',
                'title': 'Enhance Data Quality',
                'description': 'Consider implementing regular data validation checks',
                'actions': [
                    'Schedule periodic document updates',
                    'Implement automated conflict detection',
                    'Establish data verification workflows'
                ],
                'impact': 'Better overall data quality and compliance'
            })
        
        return recommendations
    
    def _determine_compliance_status(self, gaps: List[GapAnalysisResult]) -> str:
        """Determine overall compliance status based on gaps."""
        critical_count = len([g for g in gaps if g.severity == 'critical'])
        high_count = len([g for g in gaps if g.severity == 'high'])
        
        if critical_count > 0:
            return 'non_compliant'
        elif high_count > 3:
            return 'at_risk'
        elif len(gaps) > 10:
            return 'needs_improvement'
        elif len(gaps) > 0:
            return 'minor_issues'
        else:
            return 'compliant'
    
    def _calculate_data_quality_score(
        self, 
        gaps: List[GapAnalysisResult], 
        unified_brief: Dict[str, Any], 
        existing_profile: Dict[str, Any]
    ) -> float:
        """Calculate overall data quality score (0.0 to 1.0)."""
        if not gaps:
            return 1.0
        
        # Weight gaps by severity
        severity_weights = {'critical': 0.4, 'high': 0.3, 'medium': 0.2, 'low': 0.1}
        total_weight = sum(severity_weights[gap.severity] for gap in gaps)
        
        # Calculate penalty based on gap severity
        max_possible_penalty = len(gaps)  # Assuming all gaps are critical
        actual_penalty = total_weight
        
        # Calculate score
        score = max(0.0, 1.0 - (actual_penalty / max_possible_penalty))
        
        return round(score, 2)
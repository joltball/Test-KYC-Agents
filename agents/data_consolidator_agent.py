import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict
import vertexai
from vertexai.generative_models import GenerativeModel

logger = logging.getLogger(__name__)


class DataConsolidatorAgent:
    """
    Data Consolidator Agent responsible for:
    1. Merging multiple parsed document JSONs
    2. Resolving conflicts between documents
    3. Creating a unified customer brief
    4. Validating data consistency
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
    
    async def consolidate_documents(
        self, 
        parsed_documents: List[Dict[str, Any]], 
        customer_id: str
    ) -> Dict[str, Any]:
        """
        Main consolidation method that merges all parsed documents into a unified brief.
        
        Args:
            parsed_documents: List of parsed document JSONs from DocumentScannerAgent
            customer_id: Customer identifier
            
        Returns:
            Unified customer brief JSON
        """
        try:
            logger.info(f"Starting data consolidation for customer {customer_id} with {len(parsed_documents)} documents")
            
            if not parsed_documents:
                raise ValueError("No parsed documents provided for consolidation")
            
            # Group documents by type
            document_groups = self._group_documents_by_type(parsed_documents)
            
            # Extract and consolidate personal information
            personal_info = await self._consolidate_personal_info(document_groups, customer_id)
            
            # Extract and consolidate address information
            address_info = await self._consolidate_address_info(document_groups, customer_id)
            
            # Extract and consolidate financial information
            financial_info = await self._consolidate_financial_info(document_groups, customer_id)
            
            # Extract and consolidate identity documents
            identity_documents = await self._consolidate_identity_documents(document_groups, customer_id)
            
            # Perform cross-document validation
            validation_results = await self._validate_consolidated_data(
                personal_info, address_info, financial_info, identity_documents
            )
            
            # Create unified brief
            unified_brief = {
                "customer_id": customer_id,
                "consolidation_timestamp": datetime.now().isoformat(),
                "source_documents": [doc['document_name'] for doc in parsed_documents],
                "personal_information": personal_info,
                "address_information": address_info,
                "financial_information": financial_info,
                "identity_documents": identity_documents,
                "data_validation": validation_results,
                "consolidation_metadata": {
                    "total_documents": len(parsed_documents),
                    "document_types": list(document_groups.keys()),
                    "conflicts_detected": validation_results.get('conflicts', []),
                    "confidence_score": self._calculate_confidence_score(validation_results)
                }
            }
            
            logger.info(f"Data consolidation completed for customer {customer_id}")
            return unified_brief
            
        except Exception as e:
            logger.error(f"Error consolidating documents for customer {customer_id}: {str(e)}")
            raise
    
    def _group_documents_by_type(self, parsed_documents: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group documents by their identified type."""
        groups = defaultdict(list)
        
        for doc in parsed_documents:
            doc_type = doc.get('document_type', 'unknown')
            groups[doc_type].append(doc)
        
        return dict(groups)
    
    async def _consolidate_personal_info(
        self, 
        document_groups: Dict[str, List[Dict[str, Any]]], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Consolidate personal information from all relevant documents."""
        try:
            personal_data = {}
            sources = []
            conflicts = []
            
            # Identity documents are primary sources for personal info
            identity_docs = []
            for doc_type in ['passport', 'driving_license', 'national_id']:
                identity_docs.extend(document_groups.get(doc_type, []))
            
            # Extract personal info from identity documents
            for doc in identity_docs:
                structured_data = doc.get('structured_data', {})
                personal_section = structured_data.get('personal_info', {})
                
                if personal_section:
                    # Merge data with conflict detection
                    for field, value in personal_section.items():
                        if value and value.strip():
                            if field in personal_data and personal_data[field] != value:
                                conflicts.append({
                                    'field': field,
                                    'existing_value': personal_data[field],
                                    'new_value': value,
                                    'source_document': doc['document_name']
                                })
                            else:
                                personal_data[field] = value
                                if doc['document_name'] not in sources:
                                    sources.append(doc['document_name'])
            
            # Also check financial documents for name information
            financial_docs = document_groups.get('bank_statement', []) + document_groups.get('income_document', [])
            for doc in financial_docs:
                structured_data = doc.get('structured_data', {})
                financial_section = structured_data.get('financial_info', {})
                
                if financial_section.get('account_holder_name'):
                    name = financial_section['account_holder_name']
                    if 'full_name' not in personal_data:
                        personal_data['full_name'] = name
                        sources.append(doc['document_name'])
                    elif personal_data['full_name'] != name:
                        conflicts.append({
                            'field': 'full_name',
                            'existing_value': personal_data['full_name'],
                            'new_value': name,
                            'source_document': doc['document_name']
                        })
            
            # Resolve conflicts using Vertex AI if available
            if conflicts and self.vertex_ai_project_id:
                resolved_data = await self._resolve_conflicts_with_vertex_ai(
                    personal_data, conflicts, 'personal_information'
                )
                personal_data.update(resolved_data)
            
            return {
                "data": personal_data,
                "sources": sources,
                "conflicts": conflicts,
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error consolidating personal info: {str(e)}")
            return {"data": {}, "sources": [], "conflicts": [], "error": str(e)}
    
    async def _consolidate_address_info(
        self, 
        document_groups: Dict[str, List[Dict[str, Any]]], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Consolidate address information from all relevant documents."""
        try:
            addresses = []
            sources = []
            
            # Check identity documents for address
            identity_docs = []
            for doc_type in ['passport', 'driving_license', 'national_id']:
                identity_docs.extend(document_groups.get(doc_type, []))
            
            for doc in identity_docs:
                structured_data = doc.get('structured_data', {})
                address_section = structured_data.get('address', {})
                
                if any(address_section.values()):
                    addresses.append({
                        'type': 'registered_address',
                        'address': address_section,
                        'source': doc['document_name'],
                        'document_type': doc['document_type']
                    })
                    sources.append(doc['document_name'])
            
            # Check utility bills for current address
            utility_docs = document_groups.get('utility_bill', [])
            for doc in utility_docs:
                structured_data = doc.get('structured_data', {})
                address_section = structured_data.get('address_proof', {})
                
                if address_section.get('service_address'):
                    addresses.append({
                        'type': 'current_address',
                        'address': {'full_address': address_section['service_address']},
                        'source': doc['document_name'],
                        'document_type': doc['document_type']
                    })
                    sources.append(doc['document_name'])
            
            # Deduplicate and validate addresses
            validated_addresses = await self._validate_addresses(addresses)
            
            return {
                "addresses": validated_addresses,
                "sources": sources,
                "address_count": len(validated_addresses),
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error consolidating address info: {str(e)}")
            return {"addresses": [], "sources": [], "error": str(e)}
    
    async def _consolidate_financial_info(
        self, 
        document_groups: Dict[str, List[Dict[str, Any]]], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Consolidate financial information from relevant documents."""
        try:
            financial_data = {
                'bank_accounts': [],
                'income_sources': [],
                'employment_info': {}
            }
            sources = []
            
            # Process bank statements
            bank_docs = document_groups.get('bank_statement', [])
            for doc in bank_docs:
                structured_data = doc.get('structured_data', {})
                financial_section = structured_data.get('financial_info', {})
                
                if financial_section:
                    account_info = {
                        'account_holder_name': financial_section.get('account_holder_name'),
                        'account_number': financial_section.get('account_number'),
                        'bank_name': financial_section.get('bank_name'),
                        'balance': financial_section.get('balance'),
                        'statement_period': financial_section.get('statement_period'),
                        'currency': financial_section.get('currency'),
                        'source_document': doc['document_name']
                    }
                    financial_data['bank_accounts'].append(account_info)
                    sources.append(doc['document_name'])
            
            # Process income documents
            income_docs = document_groups.get('income_document', [])
            for doc in income_docs:
                structured_data = doc.get('structured_data', {})
                financial_section = structured_data.get('financial_info', {})
                
                if financial_section:
                    income_info = {
                        'income_amount': financial_section.get('income_amount'),
                        'employer': financial_section.get('employer'),
                        'currency': financial_section.get('currency'),
                        'source_document': doc['document_name']
                    }
                    financial_data['income_sources'].append(income_info)
                    sources.append(doc['document_name'])
                    
                    # Update employment info
                    if financial_section.get('employer'):
                        financial_data['employment_info']['employer'] = financial_section['employer']
            
            return {
                "data": financial_data,
                "sources": sources,
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error consolidating financial info: {str(e)}")
            return {"data": {}, "sources": [], "error": str(e)}
    
    async def _consolidate_identity_documents(
        self, 
        document_groups: Dict[str, List[Dict[str, Any]]], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Create summary of all identity documents."""
        try:
            identity_summary = []
            
            for doc_type in ['passport', 'driving_license', 'national_id']:
                docs = document_groups.get(doc_type, [])
                for doc in docs:
                    structured_data = doc.get('structured_data', {})
                    personal_info = structured_data.get('personal_info', {})
                    
                    summary = {
                        'document_type': doc_type,
                        'document_name': doc['document_name'],
                        'document_number': personal_info.get('document_number'),
                        'issue_date': personal_info.get('issue_date'),
                        'expiry_date': personal_info.get('expiry_date'),
                        'issuing_authority': personal_info.get('issuing_authority'),
                        'verification_status': 'pending'  # Placeholder for future verification
                    }
                    identity_summary.append(summary)
            
            return {
                "documents": identity_summary,
                "document_count": len(identity_summary),
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error consolidating identity documents: {str(e)}")
            return {"documents": [], "error": str(e)}
    
    async def _validate_consolidated_data(
        self, 
        personal_info: Dict[str, Any], 
        address_info: Dict[str, Any], 
        financial_info: Dict[str, Any], 
        identity_documents: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate consolidated data for consistency and completeness."""
        try:
            validation_results = {
                'overall_status': 'valid',
                'completeness_score': 0.0,
                'consistency_score': 0.0,
                'issues': [],
                'warnings': [],
                'conflicts': []
            }
            
            # Check data completeness
            required_fields = [
                ('personal_info', 'full_name'),
                ('personal_info', 'date_of_birth'),
                ('identity_documents', 'documents')
            ]
            
            complete_fields = 0
            for section, field in required_fields:
                if section == 'personal_info' and personal_info.get('data', {}).get(field):
                    complete_fields += 1
                elif section == 'identity_documents' and identity_documents.get(field):
                    complete_fields += 1
            
            validation_results['completeness_score'] = complete_fields / len(required_fields)
            
            # Check for consistency issues
            consistency_issues = 0
            total_checks = 0
            
            # Name consistency across documents
            names = []
            if personal_info.get('data', {}).get('full_name'):
                names.append(personal_info['data']['full_name'])
            
            for account in financial_info.get('data', {}).get('bank_accounts', []):
                if account.get('account_holder_name'):
                    names.append(account['account_holder_name'])
            
            if len(set(names)) > 1:
                validation_results['issues'].append('Name inconsistency across documents')
                consistency_issues += 1
            total_checks += 1
            
            validation_results['consistency_score'] = max(0.0, (total_checks - consistency_issues) / total_checks)
            
            # Add conflicts from consolidation
            all_conflicts = []
            for section in [personal_info, address_info, financial_info]:
                all_conflicts.extend(section.get('conflicts', []))
            
            validation_results['conflicts'] = all_conflicts
            
            # Overall status
            if validation_results['completeness_score'] < 0.5:
                validation_results['overall_status'] = 'incomplete'
            elif len(all_conflicts) > 0:
                validation_results['overall_status'] = 'conflicts_detected'
            elif validation_results['consistency_score'] < 0.8:
                validation_results['overall_status'] = 'inconsistent'
            
            return validation_results
            
        except Exception as e:
            logger.error(f"Error validating consolidated data: {str(e)}")
            return {'overall_status': 'validation_failed', 'error': str(e)}
    
    async def _resolve_conflicts_with_vertex_ai(
        self, 
        base_data: Dict[str, Any], 
        conflicts: List[Dict[str, Any]], 
        data_type: str
    ) -> Dict[str, Any]:
        """Use Vertex AI to resolve data conflicts intelligently."""
        try:
            if not self.vertex_ai_project_id:
                return {}
            
            system_instruction = "You are a KYC data analyst expert. Resolve data conflicts logically and provide reasoning."
            
            prompt = f"""
Resolve conflicts in {data_type} data for KYC processing.

Base Data:
{json.dumps(base_data, indent=2)}

Conflicts:
{json.dumps(conflicts, indent=2)}

For each conflict, determine the most likely correct value based on:
1. Document reliability (passport > driving license > utility bill)
2. Data consistency patterns
3. Common data entry errors

Return a JSON object with resolved values for conflicted fields only.
Include a "resolution_reasoning" field explaining your decisions.

Return only valid JSON without additional text.
"""
            
            full_prompt = f"{system_instruction}\n\n{prompt}"
            
            response = await asyncio.to_thread(
                self.generative_model.generate_content,
                full_prompt,
                generation_config={
                    "temperature": 0.1,
                    "max_output_tokens": 500,
                    "top_p": 0.8,
                    "top_k": 40
                }
            )
            
            result = json.loads(response.text.strip())
            return result
            
        except Exception as e:
            logger.error(f"Vertex AI conflict resolution failed: {str(e)}")
            return {}
    
    async def _validate_addresses(self, addresses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and deduplicate addresses."""
        # Simple deduplication for now
        unique_addresses = []
        seen_addresses = set()
        
        for addr in addresses:
            addr_str = str(addr.get('address', {}))
            if addr_str not in seen_addresses:
                unique_addresses.append(addr)
                seen_addresses.add(addr_str)
        
        return unique_addresses
    
    def _calculate_confidence_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall confidence score for consolidated data."""
        completeness = validation_results.get('completeness_score', 0.0)
        consistency = validation_results.get('consistency_score', 1.0)
        conflict_penalty = len(validation_results.get('conflicts', [])) * 0.1
        
        confidence = (completeness + consistency) / 2.0 - conflict_penalty
        return max(0.0, min(1.0, confidence))
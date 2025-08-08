import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from google.cloud import storage
from google.cloud import documentai
import vertexai
from vertexai.generative_models import GenerativeModel
import base64
import io
from PIL import Image

logger = logging.getLogger(__name__)


class DocumentScannerAgent:
    """
    Document Scanner Agent responsible for:
    1. Scanning documents from Google Cloud Storage folder
    2. Parsing document content using Document AI
    3. Converting parsed content to structured JSON
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.gcs_client = storage.Client(project=config.get('gcp_project_id'))
        self.doc_ai_client = documentai.DocumentProcessorServiceClient()
        self.processor_name = config.get('document_ai_processor')
        
        # Initialize Vertex AI
        self.vertex_ai_project_id = config.get('vertex_ai_project_id')
        self.vertex_ai_location = config.get('vertex_ai_location', 'us-central1')
        self.vertex_ai_model = config.get('vertex_ai_model', 'gemini-1.5-pro')
        
        if self.vertex_ai_project_id:
            vertexai.init(project=self.vertex_ai_project_id, location=self.vertex_ai_location)
            self.generative_model = GenerativeModel(self.vertex_ai_model)
        
        self.supported_formats = ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp']
        
    async def scan_and_parse_documents(
        self, 
        gcs_folder_path: str, 
        customer_id: str
    ) -> List[Dict[str, Any]]:
        """
        Main method to scan GCS folder and parse all documents.
        
        Args:
            gcs_folder_path: GCS folder path (gs://bucket/folder/)
            customer_id: Customer identifier for context
            
        Returns:
            List of parsed document JSONs
        """
        try:
            logger.info(f"Scanning documents in {gcs_folder_path} for customer {customer_id}")
            
            # Extract bucket and folder from path
            bucket_name, folder_path = self._parse_gcs_path(gcs_folder_path)
            
            # List all documents in the folder
            documents = await self._list_documents_in_folder(bucket_name, folder_path)
            
            if not documents:
                logger.warning(f"No documents found in {gcs_folder_path}")
                return []
            
            # Process documents concurrently
            parsing_tasks = []
            for doc_info in documents:
                task = self._process_single_document(doc_info, customer_id)
                parsing_tasks.append(task)
            
            parsed_results = await asyncio.gather(*parsing_tasks, return_exceptions=True)
            
            # Filter successful results
            successful_parses = []
            for i, result in enumerate(parsed_results):
                if isinstance(result, Exception):
                    logger.error(f"Failed to parse document {documents[i]['name']}: {str(result)}")
                else:
                    successful_parses.append(result)
            
            logger.info(f"Successfully parsed {len(successful_parses)} out of {len(documents)} documents")
            return successful_parses
            
        except Exception as e:
            logger.error(f"Error scanning documents: {str(e)}")
            raise
    
    async def _process_single_document(
        self, 
        doc_info: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """
        Process a single document through Document AI and structure extraction.
        
        Args:
            doc_info: Document information dict
            customer_id: Customer identifier
            
        Returns:
            Structured JSON representation of the document
        """
        try:
            # Download document content
            document_content = await self._download_document_content(doc_info)
            
            # Parse with Document AI
            parsed_content = await self._parse_with_document_ai(
                document_content, doc_info['name']
            )
            
            # Extract structured data using LLM
            structured_data = await self._extract_structured_data(
                parsed_content, doc_info, customer_id
            )
            
            return {
                'document_name': doc_info['name'],
                'document_type': self._identify_document_type(doc_info['name']),
                'customer_id': customer_id,
                'parsed_content': parsed_content,
                'structured_data': structured_data,
                'processing_metadata': {
                    'file_size': doc_info.get('size', 0),
                    'content_type': doc_info.get('content_type', 'unknown'),
                    'processed_at': asyncio.get_event_loop().time()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing document {doc_info['name']}: {str(e)}")
            raise
    
    def _parse_gcs_path(self, gcs_path: str) -> tuple:
        """Parse GCS path into bucket and folder components."""
        if not gcs_path.startswith('gs://'):
            raise ValueError(f"Invalid GCS path format: {gcs_path}")
        
        path_parts = gcs_path[5:].split('/', 1)
        bucket_name = path_parts[0]
        folder_path = path_parts[1] if len(path_parts) > 1 else ''
        
        return bucket_name, folder_path
    
    async def _list_documents_in_folder(
        self, 
        bucket_name: str, 
        folder_path: str
    ) -> List[Dict[str, Any]]:
        """List all supported documents in the GCS folder."""
        bucket = self.gcs_client.bucket(bucket_name)
        
        # Add trailing slash if not present
        if folder_path and not folder_path.endswith('/'):
            folder_path += '/'
        
        documents = []
        for blob in bucket.list_blobs(prefix=folder_path):
            if blob.name == folder_path:  # Skip the folder itself
                continue
                
            # Check if file has supported extension
            file_extension = '.' + blob.name.split('.')[-1].lower() if '.' in blob.name else ''
            if file_extension in self.supported_formats:
                documents.append({
                    'name': blob.name,
                    'size': blob.size,
                    'content_type': blob.content_type,
                    'bucket': bucket_name,
                    'blob': blob
                })
        
        return documents
    
    async def _download_document_content(self, doc_info: Dict[str, Any]) -> bytes:
        """Download document content from GCS."""
        blob = doc_info['blob']
        return blob.download_as_bytes()
    
    async def _parse_with_document_ai(
        self, 
        document_content: bytes, 
        document_name: str
    ) -> Dict[str, Any]:
        """Parse document using Google Document AI."""
        try:
            # Prepare the document for Document AI
            raw_document = documentai.RawDocument(
                content=document_content,
                mime_type=self._get_mime_type(document_name)
            )
            
            # Configure the process request
            request = documentai.ProcessRequest(
                name=self.processor_name,
                raw_document=raw_document
            )
            
            # Process the document
            result = self.doc_ai_client.process_document(request=request)
            document = result.document
            
            # Extract key information
            parsed_data = {
                'text': document.text,
                'entities': [],
                'tables': [],
                'form_fields': []
            }
            
            # Extract entities
            for entity in document.entities:
                parsed_data['entities'].append({
                    'type': entity.type_,
                    'mention_text': entity.mention_text,
                    'confidence': entity.confidence,
                    'normalized_value': getattr(entity, 'normalized_value', None)
                })
            
            # Extract tables
            for page in document.pages:
                for table in page.tables:
                    table_data = []
                    for row in table.body_rows:
                        row_data = []
                        for cell in row.cells:
                            cell_text = self._get_text_from_layout(cell.layout, document.text)
                            row_data.append(cell_text.strip())
                        table_data.append(row_data)
                    parsed_data['tables'].append(table_data)
            
            # Extract form fields
            for page in document.pages:
                for form_field in page.form_fields:
                    field_name = self._get_text_from_layout(form_field.field_name, document.text)
                    field_value = self._get_text_from_layout(form_field.field_value, document.text)
                    
                    parsed_data['form_fields'].append({
                        'name': field_name.strip(),
                        'value': field_value.strip(),
                        'confidence': form_field.field_name.confidence
                    })
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Document AI parsing failed for {document_name}: {str(e)}")
            # Fallback to basic text extraction
            return await self._fallback_text_extraction(document_content, document_name)
    
    def _get_text_from_layout(self, layout, document_text: str) -> str:
        """Extract text from layout object."""
        if not layout or not layout.text_anchor:
            return ""
        
        text_segments = []
        for segment in layout.text_anchor.text_segments:
            start_index = int(segment.start_index) if segment.start_index else 0
            end_index = int(segment.end_index) if segment.end_index else len(document_text)
            text_segments.append(document_text[start_index:end_index])
        
        return "".join(text_segments)
    
    async def _fallback_text_extraction(
        self, 
        document_content: bytes, 
        document_name: str
    ) -> Dict[str, Any]:
        """Fallback text extraction for when Document AI fails."""
        try:
            text = ""
            
            if document_name.lower().endswith('.pdf'):
                try:
                    # Try to import PyMuPDF dynamically
                    import fitz
                    pdf_document = fitz.open(stream=document_content, filetype="pdf")
                    for page in pdf_document:
                        text += page.get_text()
                    pdf_document.close()
                except ImportError:
                    logger.warning("PyMuPDF not available for PDF text extraction")
                    text = ""
                except Exception as e:
                    logger.error(f"PDF extraction failed: {str(e)}")
                    text = ""
            else:
                # For images, return empty text (would need OCR)
                text = ""
            
            return {
                'text': text,
                'entities': [],
                'tables': [],
                'form_fields': [],
                'extraction_method': 'fallback'
            }
            
        except Exception as e:
            logger.error(f"Fallback text extraction failed: {str(e)}")
            return {
                'text': "",
                'entities': [],
                'tables': [],
                'form_fields': [],
                'extraction_method': 'failed'
            }
    
    async def _extract_structured_data(
        self, 
        parsed_content: Dict[str, Any], 
        doc_info: Dict[str, Any], 
        customer_id: str
    ) -> Dict[str, Any]:
        """Use LLM to extract structured KYC data from parsed content."""
        try:
            document_type = self._identify_document_type(doc_info['name'])
            
            # Create prompt for data extraction
            extraction_prompt = self._create_extraction_prompt(
                parsed_content, document_type, customer_id
            )
            
            if self.vertex_ai_project_id:
                # Use Vertex AI for structured data extraction
                response = await self._call_vertex_ai_extraction(extraction_prompt)
                return json.loads(response)
            else:
                # Return basic structure without LLM enhancement
                return self._create_basic_structure(parsed_content, document_type)
                
        except Exception as e:
            logger.error(f"Structured data extraction failed: {str(e)}")
            return self._create_basic_structure(parsed_content, doc_info['name'])
    
    def _identify_document_type(self, filename: str) -> str:
        """Identify document type based on filename patterns."""
        filename_lower = filename.lower()
        
        if any(term in filename_lower for term in ['passport', 'pp']):
            return 'passport'
        elif any(term in filename_lower for term in ['license', 'dl', 'driving']):
            return 'driving_license'
        elif any(term in filename_lower for term in ['id', 'identity', 'national']):
            return 'national_id'
        elif any(term in filename_lower for term in ['bank', 'statement', 'account']):
            return 'bank_statement'
        elif any(term in filename_lower for term in ['utility', 'bill', 'electric', 'water', 'gas']):
            return 'utility_bill'
        elif any(term in filename_lower for term in ['income', 'salary', 'pay']):
            return 'income_document'
        else:
            return 'unknown'
    
    def _create_extraction_prompt(
        self, 
        parsed_content: Dict[str, Any], 
        document_type: str, 
        customer_id: str
    ) -> str:
        """Create prompt for LLM-based data extraction."""
        return f"""
Extract structured KYC information from this {document_type} document for customer {customer_id}.

Document Text:
{parsed_content.get('text', '')[:2000]}  # Limit text length

Form Fields:
{json.dumps(parsed_content.get('form_fields', []), indent=2)}

Entities:
{json.dumps(parsed_content.get('entities', []), indent=2)}

Please extract and return a JSON object with the following structure based on the document type:

For identity documents (passport, driving_license, national_id):
{{
  "personal_info": {{
    "full_name": "",
    "date_of_birth": "",
    "place_of_birth": "",
    "nationality": "",
    "gender": "",
    "document_number": "",
    "issue_date": "",
    "expiry_date": "",
    "issuing_authority": ""
  }},
  "address": {{
    "street": "",
    "city": "",
    "state": "",
    "postal_code": "",
    "country": ""
  }}
}}

For financial documents (bank_statement, income_document):
{{
  "financial_info": {{
    "account_holder_name": "",
    "account_number": "",
    "bank_name": "",
    "statement_period": "",
    "balance": "",
    "income_amount": "",
    "employer": "",
    "currency": ""
  }}
}}

For utility_bill:
{{
  "address_proof": {{
    "full_name": "",
    "service_address": "",
    "billing_period": "",
    "utility_provider": "",
    "account_number": ""
  }}
}}

Return only valid JSON without any additional text or formatting.
"""
    
    async def _call_vertex_ai_extraction(self, prompt: str) -> str:
        """Call Vertex AI API for data extraction."""
        try:
            system_instruction = "You are a KYC document analysis expert. Extract structured data from documents and return valid JSON only."
            
            full_prompt = f"{system_instruction}\n\n{prompt}"
            
            response = await asyncio.to_thread(
                self.generative_model.generate_content,
                full_prompt,
                generation_config={
                    "temperature": 0.1,
                    "max_output_tokens": 1000,
                    "top_p": 0.8,
                    "top_k": 40
                }
            )
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Vertex AI API call failed: {str(e)}")
            raise
    
    def _create_basic_structure(
        self, 
        parsed_content: Dict[str, Any], 
        document_type: str
    ) -> Dict[str, Any]:
        """Create basic structure without LLM enhancement."""
        return {
            "extraction_method": "basic",
            "document_type": document_type,
            "raw_text": parsed_content.get('text', ''),
            "form_fields": parsed_content.get('form_fields', []),
            "entities": parsed_content.get('entities', []),
            "tables": parsed_content.get('tables', [])
        }
    
    def _get_mime_type(self, filename: str) -> str:
        """Get MIME type based on file extension."""
        extension = filename.lower().split('.')[-1]
        mime_types = {
            'pdf': 'application/pdf',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'tiff': 'image/tiff',
            'tif': 'image/tiff',
            'bmp': 'image/bmp'
        }
        return mime_types.get(extension, 'application/octet-stream')
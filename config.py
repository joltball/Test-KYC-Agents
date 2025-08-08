"""
Configuration settings for KYC Agents system.
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class KYCConfig:
    """Configuration class for KYC Agents system."""
    
    def __init__(self):
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from environment variables with defaults."""
        return {
            # Google Cloud Configuration
            'gcp_project_id': os.getenv('GCP_PROJECT_ID', 'your-gcp-project'),
            'gcp_region': os.getenv('GCP_REGION', 'us-central1'),
            'document_ai_processor': os.getenv('DOCUMENT_AI_PROCESSOR', 
                'projects/your-project/locations/us/processors/your-processor-id'),
            'gcs_credentials_path': os.getenv('GCS_CREDENTIALS_PATH', 
                'path/to/service-account-key.json'),
            
            # Vertex AI Configuration
            'vertex_ai_project_id': os.getenv('VERTEX_AI_PROJECT_ID', os.getenv('GCP_PROJECT_ID', 'your-gcp-project')),
            'vertex_ai_location': os.getenv('VERTEX_AI_LOCATION', 'us-central1'),
            'vertex_ai_model': os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro'),
            'vertex_ai_max_tokens': int(os.getenv('VERTEX_AI_MAX_TOKENS', '1000')),
            'vertex_ai_temperature': float(os.getenv('VERTEX_AI_TEMPERATURE', '0.1')),
            
            # Agent-specific configurations
            'document_scanner': {
                'gcp_project_id': os.getenv('GCP_PROJECT_ID', 'your-gcp-project'),
                'document_ai_processor': os.getenv('DOCUMENT_AI_PROCESSOR', 
                    'projects/your-project/locations/us/processors/your-processor-id'),
                'vertex_ai_project_id': os.getenv('VERTEX_AI_PROJECT_ID', os.getenv('GCP_PROJECT_ID', 'your-gcp-project')),
                'vertex_ai_location': os.getenv('VERTEX_AI_LOCATION', 'us-central1'),
                'vertex_ai_model': os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro'),
                'max_concurrent_docs': int(os.getenv('MAX_CONCURRENT_DOCS', '5')),
                'supported_formats': ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp']
            },
            
            'data_consolidator': {
                'vertex_ai_project_id': os.getenv('VERTEX_AI_PROJECT_ID', os.getenv('GCP_PROJECT_ID', 'your-gcp-project')),
                'vertex_ai_location': os.getenv('VERTEX_AI_LOCATION', 'us-central1'),
                'vertex_ai_model': os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro'),
                'conflict_resolution_enabled': os.getenv('CONFLICT_RESOLUTION_ENABLED', 'true').lower() == 'true',
                'confidence_threshold': float(os.getenv('CONFIDENCE_THRESHOLD', '0.7'))
            },
            
            'gap_analysis': {
                'vertex_ai_project_id': os.getenv('VERTEX_AI_PROJECT_ID', os.getenv('GCP_PROJECT_ID', 'your-gcp-project')),
                'vertex_ai_location': os.getenv('VERTEX_AI_LOCATION', 'us-central1'),
                'vertex_ai_model': os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro'),
                'critical_fields': {
                    'personal_information': ['full_name', 'date_of_birth', 'nationality'],
                    'identity_documents': ['documents'],
                    'address_information': ['addresses'],
                    'financial_information': ['bank_accounts']
                },
                'severity_thresholds': {
                    'critical': 0.9,
                    'high': 0.7,
                    'medium': 0.5,
                    'low': 0.3
                }
            },
            
            'profile_generation': {
                'vertex_ai_project_id': os.getenv('VERTEX_AI_PROJECT_ID', os.getenv('GCP_PROJECT_ID', 'your-gcp-project')),
                'vertex_ai_location': os.getenv('VERTEX_AI_LOCATION', 'us-central1'),
                'vertex_ai_model': os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-pro'),
                'enhance_with_llm': os.getenv('ENHANCE_WITH_VERTEX_AI', 'true').lower() == 'true',
                'report_formats': ['json', 'html', 'pdf'],
                'segment_priorities': {
                    'executive_summary': 'high',
                    'identity_verification': 'critical',
                    'compliance_status': 'critical',
                    'risk_assessment': 'high'
                }
            },
            
            # System Configuration
            'logging': {
                'level': os.getenv('LOG_LEVEL', 'INFO'),
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'file_path': os.getenv('LOG_FILE_PATH', 'kyc_agents.log')
            },
            
            'timeouts': {
                'document_processing': int(os.getenv('DOCUMENT_PROCESSING_TIMEOUT', '300')),
                'vertex_ai_request': int(os.getenv('VERTEX_AI_REQUEST_TIMEOUT', '60')),
                'gcs_operation': int(os.getenv('GCS_OPERATION_TIMEOUT', '120'))
            },
            
            'performance': {
                'max_concurrent_customers': int(os.getenv('MAX_CONCURRENT_CUSTOMERS', '10')),
                'batch_size': int(os.getenv('BATCH_SIZE', '5')),
                'enable_caching': os.getenv('ENABLE_CACHING', 'true').lower() == 'true'
            }
        }
    
    def get_config(self) -> Dict[str, Any]:
        """Get the complete configuration."""
        return self.config
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """Get configuration for a specific agent."""
        return self.config.get(agent_name, {})
    
    def validate_config(self) -> bool:
        """Validate that required configuration is present."""
        required_keys = [
            'gcp_project_id',
            'document_ai_processor',
            'vertex_ai_project_id'
        ]
        
        for key in required_keys:
            if not self.config.get(key) or self.config[key] == f'your-{key.replace("_", "-")}':
                print(f"Warning: {key} is not properly configured")
                return False
        
        return True
    
    def setup_environment(self):
        """Setup environment variables for Google Cloud authentication."""
        if self.config.get('gcs_credentials_path'):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = self.config['gcs_credentials_path']


# Global configuration instance
kyc_config = KYCConfig()


def get_config() -> Dict[str, Any]:
    """Get the global configuration."""
    return kyc_config.get_config()


def get_agent_config(agent_name: str) -> Dict[str, Any]:
    """Get configuration for a specific agent."""
    return kyc_config.get_agent_config(agent_name)
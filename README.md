# KYC Agents System

A comprehensive multi-agent system for processing KYC (Know Your Customer) documents using Google Cloud Storage, Document AI, and OpenAI for intelligent document analysis and gap detection.

## System Architecture

The system consists of 5 main agents orchestrated by a Master Agent:

1. **Master Agent** - Orchestrates the entire workflow
2. **Document Scanner Agent** - Scans and parses documents from Google Cloud Storage
3. **Data Consolidator Agent** - Consolidates parsed JSONs into unified customer brief
4. **Gap Analysis Agent** - Compares brief with existing customer profile to identify gaps
5. **Profile Generation Agent** - Creates comprehensive segmented reports

## Features

- ✅ **Multi-format Document Support**: PDF, JPG, PNG, TIFF, BMP
- ✅ **Fully Google Cloud Native**: Uses GCS, Document AI, and Vertex AI (Gemini)
- ✅ **AI-Enhanced Analysis**: Vertex AI integration for intelligent data extraction and conflict resolution
- ✅ **Gap Analysis**: Comprehensive comparison with existing customer data
- ✅ **Segmented Reporting**: Executive summaries, compliance status, risk assessment
- ✅ **Batch Processing**: Process multiple customers concurrently
- ✅ **Configurable**: Extensive configuration options via environment variables

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd Test-KYC-Agents

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# Required:
# - GCP_PROJECT_ID
# - DOCUMENT_AI_PROCESSOR
# - GCS_CREDENTIALS_PATH
# - VERTEX_AI_PROJECT_ID (usually same as GCP_PROJECT_ID)
# - VERTEX_AI_LOCATION (e.g., us-central1)
```

### 3. Google Cloud Setup

1. **Create a GCP project** and enable the following APIs:
   - Cloud Storage API
   - Document AI API
   - Vertex AI API

2. **Create a Document AI processor**:
   - Go to Document AI console
   - Create a Form Parser processor
   - Copy the processor ID to your config

3. **Create a service account**:
   - IAM & Admin > Service Accounts
   - Create account with the following roles:
     - Storage Admin
     - Document AI User
     - Vertex AI User
   - Download JSON key file

4. **Create a GCS bucket** for storing customer documents

### 4. Usage

```python
import asyncio
from master_agent import MasterAgent
from config import get_config

async def process_customer():
    # Initialize system
    config = get_config()
    master_agent = MasterAgent(config)
    
    # Process customer documents
    result = await master_agent.process_kyc_documents(
        customer_id="CUST_001",
        gcs_folder_path="gs://your-bucket/customer-docs/",
        existing_customer_profile={
            "customer_id": "CUST_001",
            "personal_information": {"data": {}},
            "address_information": {"addresses": []},
            "financial_information": {"data": {}},
            "identity_documents": {"documents": []}
        }
    )
    
    print(f"Processing Status: {result.status}")
    print(f"Data Quality Score: {result.gap_analysis['data_quality_score']}")

# Run the example
asyncio.run(process_customer())
```

### 5. Run Examples

```bash
# Run the comprehensive example
python example_usage.py
```

## Document Structure

```
Test KYC Agents/
├── master_agent.py              # Main orchestration agent
├── agents/
│   ├── __init__.py
│   ├── document_scanner_agent.py     # GCS scanning & Document AI parsing
│   ├── data_consolidator_agent.py    # JSON consolidation
│   ├── gap_analysis_agent.py         # Gap detection & analysis
│   └── profile_generation_agent.py   # Report generation
├── config.py                    # Configuration management
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── example_usage.py          # Usage examples
└── README.md                # This file
```

## Agent Workflow

```mermaid
graph TD
    A[Master Agent] --> B[Document Scanner Agent]
    B --> C[Data Consolidator Agent]
    C --> D[Gap Analysis Agent]
    D --> E[Profile Generation Agent]
    E --> F[Final Report]
    
    B --> B1[Scan GCS Folder]
    B1 --> B2[Parse with Document AI]
    B2 --> B3[Extract Structured Data]
    
    C --> C1[Consolidate JSONs]
    C1 --> C2[Resolve Conflicts]
    C2 --> C3[Create Unified Brief]
    
    D --> D1[Compare with Profile]
    D1 --> D2[Identify Gaps]
    D2 --> D3[Generate Recommendations]
    
    E --> E1[Create Segments]
    E1 --> E2[Executive Summary]
    E1 --> E3[Compliance Report]
    E1 --> E4[Risk Assessment]
```

## Configuration Options

### Core Settings
- `GCP_PROJECT_ID`: Google Cloud Project ID
- `VERTEX_AI_PROJECT_ID`: Vertex AI Project ID (usually same as GCP_PROJECT_ID)
- `VERTEX_AI_LOCATION`: Vertex AI location (e.g., us-central1)
- `VERTEX_AI_MODEL`: Vertex AI model name (default: gemini-1.5-pro)
- `DOCUMENT_AI_PROCESSOR`: Document AI processor resource name

### Processing Settings
- `MAX_CONCURRENT_DOCS`: Maximum concurrent document processing
- `MAX_CONCURRENT_CUSTOMERS`: Maximum concurrent customer processing
- `CONFIDENCE_THRESHOLD`: Data confidence threshold (0.0-1.0)

### Feature Flags
- `CONFLICT_RESOLUTION_ENABLED`: Enable AI-powered conflict resolution
- `ENHANCE_WITH_VERTEX_AI`: Use Vertex AI for enhanced insights
- `ENABLE_CACHING`: Enable response caching

## Output Examples

### Unified Brief
```json
{
  "customer_id": "CUST_001",
  "personal_information": {
    "data": {
      "full_name": "John Smith",
      "date_of_birth": "1985-06-15",
      "nationality": "US"
    }
  },
  "identity_documents": {
    "documents": [
      {
        "document_type": "passport",
        "document_number": "123456789",
        "expiry_date": "2028-06-15"
      }
    ]
  }
}
```

### Gap Analysis
```json
{
  "summary": {
    "total_gaps": 3,
    "critical_gaps": 1,
    "high_priority_gaps": 2
  },
  "compliance_status": "at_risk",
  "data_quality_score": 0.75,
  "recommendations": [
    {
      "priority": "URGENT",
      "title": "Missing Address Verification",
      "actions": ["Obtain utility bill or bank statement"]
    }
  ]
}
```

### Final Report Segments
- **Executive Summary**: High-level overview for management
- **Identity Verification**: Document verification status
- **Personal Details**: Consolidated personal information
- **Address Information**: Address verification and sources
- **Financial Profile**: Banking and income information
- **Risk Assessment**: Compliance and risk evaluation
- **Data Quality Report**: Technical data quality metrics
- **Recommendations**: Actionable next steps

## Error Handling

The system includes comprehensive error handling:
- Document processing failures are logged and don't stop the entire workflow
- Missing API keys gracefully degrade to basic functionality
- Network timeouts are handled with retries
- Invalid document formats are skipped with warnings

## Security & Compliance

- **Data Privacy**: No customer data is stored permanently
- **Access Control**: GCP service account with minimal required permissions
- **Audit Trail**: Comprehensive logging of all processing steps
- **Data Masking**: Sensitive information (account numbers) is masked in reports

## Performance

- **Concurrent Processing**: Multiple documents and customers processed in parallel
- **Batch Operations**: Efficient batch processing for multiple customers
- **Caching**: Optional caching for improved performance
- **Timeouts**: Configurable timeouts prevent hanging operations

## Troubleshooting

### Common Issues

1. **"Document AI authentication failed"**
   - Verify `GOOGLE_APPLICATION_CREDENTIALS` points to valid service account key
   - Ensure service account has Document AI User role

2. **"GCS bucket not accessible"**
   - Check GCS bucket permissions
   - Verify service account has Storage Admin role

3. **"Vertex AI authentication failed"**
   - Verify service account has Vertex AI User role
   - Check `VERTEX_AI_PROJECT_ID` and `VERTEX_AI_LOCATION` are correct
   - Ensure Vertex AI API is enabled in your project

4. **"No documents found"**
   - Check GCS folder path format: `gs://bucket-name/folder/`
   - Ensure documents are in supported formats

5. **"Gemini model quota exceeded"**
   - Check your Vertex AI quotas in Google Cloud Console
   - Consider using a different region or model variant

### Enable Debug Logging

```bash
export LOG_LEVEL=DEBUG
python example_usage.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues, please:
1. Check the troubleshooting section above
2. Review the example usage code
3. Open an issue in the repository

---

**Note**: This system is designed for defensive security and compliance purposes only. It helps organizations meet KYC requirements and improve data quality for customer onboarding processes. The system is fully Google Cloud native, leveraging GCP's AI/ML capabilities for secure, scalable document processing.
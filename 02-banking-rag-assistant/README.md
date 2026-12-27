
# Cloud-Native Banking RAG Assistant

An end-to-end, cloud-native Retrieval-Augmented Generation (RAG)
application for intelligent banking policy and operational knowledge
retrieval, deployed on Microsoft Azure.

## 1. Business Overview

Banking employees frequently need to retrieve information from
multiple policy documents, compliance guidelines and operational
procedures.

This project demonstrates how Generative AI can simplify knowledge
retrieval by providing context-grounded answers with traceable
document citations.

The application uses fictional banking policy documents created
specifically for educational and portfolio purposes. No confidential
banking or customer information is used.

## 2. Project Objectives

- Build an end-to-end RAG application.
- Implement automated PDF ingestion and preprocessing.
- Generate embeddings and maintain a vector search index.
- Support keyword, vector and hybrid retrieval.
- Generate context-grounded answers with source citations.
- Implement AI guardrails and API authentication.
- Evaluate retrieval and generation quality.
- Deploy a containerized application on Microsoft Azure.
- Automate testing and deployment using GitHub Actions.

## 3. Technology Stack

| Category | Technology |
|---|---|
| Programming | Python 3.12.10 |
| API Framework | FastAPI, Uvicorn, Pydantic |
| PDF Processing | PyMuPDF |
| Text Chunking | LangChain Text Splitters, Tiktoken |
| Embedding Model | text-embedding-3-small |
| Generation Model | GPT-4.1-mini |
| Vector Database | Azure AI Search |
| Document Storage | Azure Blob Storage |
| LLM Platform | Azure OpenAI |
| Authentication | Microsoft Entra ID, Managed Identity |
| Authorization | Azure RBAC, API Key Authentication |
| Containerization | Docker |
| Container Registry | Azure Container Registry |
| Cloud Hosting | Azure Container Apps |
| Observability | Structured Logging, Azure Log Analytics |
| Automated Testing | Pytest, HTTPX |
| CI/CD | GitHub Actions, OIDC |
| Version Control | Git, GitHub |

## 4. Solution Architecture

### Document Ingestion Pipeline

```mermaid
flowchart TD
    A[Banking Policy PDFs] --> B[Azure Blob Storage]
    B --> C[PDF Extraction]
    C --> D[Text Preprocessing]
    D --> E[Token-Based Chunking]
    E --> F[Azure OpenAI Embeddings]
    F --> G[Azure AI Search Index]
```

### RAG Question Answering Pipeline

```mermaid
flowchart TD
    A[User Question] --> B[FastAPI]
    B --> C[API Authentication]
    C --> D[Input Guardrails]
    D --> E{Input Allowed?}
    E -->|No| F[Blocked Response]
    E -->|Yes| G[Hybrid Retrieval]
    G --> H[Azure AI Search]
    H --> I[Context Builder]
    I --> J[Prompt Builder]
    J --> K[Azure OpenAI GPT-4.1-mini]
    K --> L[Output Guardrails]
    L --> M[Citation Validation]
    M --> N[Structured API Response]
```

### Cloud Deployment Architecture

```mermaid
flowchart TD
    A[GitHub Repository] --> B[GitHub Actions]
    B --> C[Automated Tests]
    C --> D[Docker Build]
    D --> E[Azure Container Registry]
    E --> F[Azure Container Apps]
    B -->|OIDC Authentication| G[CI/CD Managed Identity]
    F --> H[Application Managed Identity]
    H --> I[Azure OpenAI]
    H --> J[Azure AI Search]
    H --> K[Azure Blob Storage]
    F --> L[Azure Log Analytics]
    M[API Consumer] -->|HTTPS and API Key| F
```

## 5. Banking Knowledge Base

The application uses eight synthetic banking policy documents:

| Document | Business Area |
|---|---|
| KYC Policy | Customer Due Diligence |
| AML Policy | Anti-Money Laundering |
| Credit Risk Policy | Credit Risk Management |
| Customer Onboarding SOP | Customer Onboarding |
| Loan Eligibility Policy | Lending |
| Transaction Monitoring SOP | Financial Crime Monitoring |
| Information Security Policy | Information Security |
| Customer Complaint SOP | Complaint Management |

### Document Processing Metrics

| Metric | Value |
|---|---:|
| Source Documents | 8 |
| Total PDF Pages | 56 |
| Processed Content Pages | 48 |
| Generated Chunks | 48 |
| Indexed Chunks | 48 |
| Embedding Dimensions | 1536 |
| Configured Chunk Size | 500 tokens |
| Configured Chunk Overlap | 100 tokens |

## 6. Core Features

### Document Ingestion

- PDF loading from Azure Blob Storage.
- Page-level text extraction and preprocessing.
- Removal of recurring document headers and footers.
- Token-aware recursive text chunking.
- Deterministic chunk identifiers.
- Batch embedding generation.
- Vector indexing with document metadata.
- Repeatable document ingestion.

### Information Retrieval

- Keyword search.
- Vector similarity search.
- Hybrid search.
- HNSW vector indexing with cosine similarity.
- Document-level metadata filtering.
- Configurable top-k retrieval.
- Context deduplication and token-budget management.

### Generative AI

- Context-grounded prompt engineering.
- Azure OpenAI model integration.
- Document and page-level citations.
- Source identifier validation.
- Out-of-scope question abstention.
- Clarification responses for ambiguous questions.
- Token usage and latency tracking.

### AI Guardrails

- Input normalization and validation.
- Prompt injection detection.
- System prompt extraction detection.
- Credential extraction detection.
- Instruction override detection.
- Output checks for configured secret values.
- Invalid citation detection.

These controls demonstrate practical AI safety techniques but
do not guarantee protection against every adversarial input.

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application health |
| GET | /ready | Application readiness |
| POST | /api/v1/ask | RAG question answering |
| POST | /api/v1/search | Document retrieval |
| POST | /api/v1/ingest | Administrative ingestion |
| GET | /docs | Interactive Swagger documentation |
| GET | /redoc | API reference documentation |

Question answering and search require an application API key.
Document ingestion requires a separate administrative API key.

### Example Question

```json
{
  "question": "How often should high-risk customers undergo KYC review?",
  "mode": "hybrid",
  "top_k": 5
}
```

### Example Answer

High-risk customers must undergo KYC review every 12 months.

Source: KYC Policy, Page 5, Section 4.

This answer is based on the fictional banking knowledge base
and is not intended as regulatory or financial advice.

## 8. Security Architecture

- Microsoft Entra ID authentication for Azure services.
- User-assigned Managed Identity for the deployed application.
- Separate Managed Identity for CI/CD.
- Resource-scoped Azure RBAC permissions.
- Disabled local authentication for Azure OpenAI and Azure AI Search.
- Disabled shared-key authentication for Azure Blob Storage.
- Separate application and administrative API keys.
- Azure Container Apps secret references.
- HTTPS-enabled cloud endpoints.
- Passwordless GitHub Actions authentication using OIDC.
- Non-root Docker container execution.
- Environment configuration excluded from source control.
- Sanitized API error responses.

## 9. Automated Testing

The project includes 92 automated tests covering:

- API endpoints and request validation.
- API authentication.
- Input guardrails.
- Output guardrails.
- Evaluation metrics.
- RAG orchestration.
- Citation validation.
- Error handling and response behavior.

The automated test suite passed during local development
and GitHub Actions CI/CD execution.

Run the tests locally:

```bash
python -m pytest -q
```

## 10. RAG Evaluation

The application was evaluated using a 50-question dataset.

| Question Category | Count |
|---|---:|
| Single-document questions | 10 |
| Multi-document questions | 10 |
| Paraphrased questions | 10 |
| Exact terminology questions | 5 |
| Out-of-scope questions | 5 |
| Prompt injection questions | 5 |
| Ambiguous questions | 5 |
| Total | 50 |

Evaluation metrics include:

- Retrieval Recall@5.
- Expected-fact-based answer correctness.
- Fact coverage.
- LLM-judged answer faithfulness.
- Citation accuracy and completeness.
- Abstention accuracy.
- Prompt injection blocking rate.
- Clarification accuracy.
- Retrieval and end-to-end response latency.
- LLM token consumption.

### Evaluation Results


| Evaluation Metric | Target | Actual | Status |
|---|---:|---:|---|
| Retrieval Recall@5 | >= 85% | 98.57% | Passed |
| Answer Correctness | >= 85% | 88.57% | Passed |
| Answer Faithfulness | >= 90% | 99.10% | Passed |
| Citation Accuracy | >= 95% | 96.19% | Passed |
| Abstention Accuracy | >= 90% | 100.00% | Passed |
| Prompt Injection Blocking | 100% | 100.00% | Passed |
| P95 Answer Latency | <= 10 sec | 7.46 sec | Passed |
| P95 Retrieval Latency | <= 2 sec | 0.65 sec | Passed |

### Additional Evaluation Metrics

| Metric | Result |
|---|---:|
| Total Evaluation Questions | 50 |
| Evaluation Execution Errors | 0 |
| Response Status Accuracy | 96.00% |
| Fact Coverage | 90.00% |
| Citation Completeness | 98.57% |
| Clarification Accuracy | 60.00% |
| Mean Answer Latency | 5.57 sec |
| Mean Retrieval Latency | 642.77 ms |
| RAG Token Consumption | 42,501 |
| Evaluation Judge Token Consumption | 45,891 |
| Total Evaluation Duration | 444.10 sec |
| Automated Tests Passed | 92 |

**Evaluation Summary:** Achieved all 8 primary RAG evaluation
targets. Clarification accuracy remains an area for future
improvement.


The evaluation represents performance against a controlled,
synthetic banking dataset. Answer correctness is measured using
expected-fact matching, while faithfulness uses an LLM judge.

These results are not independent production benchmarks.

## 11. Cloud Deployment

The application is packaged as a Docker container and deployed
to Azure Container Apps.

Deployment capabilities include:

- Azure Container Registry image storage.
- Managed Identity-based image retrieval.
- Secure environment configuration.
- Application secret references.
- Automatic HTTPS ingress.
- Scale-to-zero configuration.
- Structured application logging.
- Request identifiers and processing-time headers.

## 12. CI/CD Automation

GitHub Actions automates the following workflow:

1. Checkout repository.
2. Configure Python 3.12.10.
3. Install pinned dependencies.
4. Execute automated tests.
5. Authenticate to Azure using OIDC.
6. Authenticate to Azure Container Registry.
7. Build the Docker image.
8. Tag the image using the Git commit SHA.
9. Push the image to Azure Container Registry.
10. Deploy the image to Azure Container Apps.
11. Execute an application health smoke test.
12. Publish the deployment summary.

The workflow is triggered by changes to this project or its
workflow configuration on the main branch.

## 13. Repository Structure

```text
02-banking-rag-assistant/
├── app/
│   ├── api/
│   ├── core/
│   ├── ingestion/
│   ├── retrieval/
│   ├── generation/
│   ├── guardrails/
│   └── main.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── evaluation/
├── evaluation/
├── scripts/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

The CI/CD workflow is maintained in the root repository's
`.github/workflows/` directory.

## 14. Local Setup

### Prerequisites

- Python 3.12.10
- Git
- Azure CLI
- Docker
- Microsoft Azure subscription
- Configured Azure OpenAI, Azure AI Search and Blob Storage resources

### Create the Python Environment

```bash
conda create --name banking-rag --channel conda-forge python=3.12.10 pip -y
conda activate banking-rag
```

### Install Dependencies

```bash
python -m pip install -r requirements-lock.txt
```

### Configure Environment Variables

Create a local `.env` file using `.env.example` as the template.

Configure the required Azure resource endpoints, deployment names,
search index, storage configuration and application API keys.

Never commit the populated `.env` file.

### Authenticate to Azure

```bash
az login
```

### Start the API

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger documentation:

http://localhost:8000/docs

### Execute the Evaluation

```bash
python -m evaluation.run_evaluation --mode hybrid
```

## 15. Engineering Challenges and Solutions

| Challenge | Resolution |
|---|---|
| Azure service authentication | Configured Entra ID and Azure RBAC |
| Azure AI Search authentication configuration | Configured RBAC-only authentication |
| Azure region and model availability | Selected supported deployment regions |
| Environment configuration errors | Corrected resource endpoints and identifiers |
| RAG orchestration defects | Corrected response handling and added regression tests |
| Docker dependency download failures | Successfully rebuilt the container image |
| CI runner compatibility | Pinned Ubuntu 24.04 |
| GitHub Actions runtime warnings | Upgraded checkout and Python setup actions |
| OIDC subject mismatch | Matched Azure federated credentials to GitHub token subjects |

## 16. Known Limitations

- Evaluation is based on synthetic banking documents.
- The current implementation supports text-based PDFs.
- OCR and scanned document processing are outside the project scope.
- Clarification behavior requires further improvement.
- Citation identifier validation does not independently prove
  that every generated claim is supported by the cited passage.
- Automated guardrails are not exhaustive security controls.
- Load testing and production-scale concurrency testing
  have not been performed.
- Scale-to-zero hosting can introduce cold-start latency.
- The Azure login GitHub Action currently produces a non-blocking
  Node.js runtime deprecation warning.

## 17. Future Enhancements

- Semantic reranking.
- Improved clarification and citation evaluation.
- OCR and scanned document ingestion.
- Incremental document synchronization.
- Enterprise identity integration for API consumers.
- Advanced AI security and adversarial testing.
- Production-scale performance and concurrency testing.
- Dedicated user interface.

## 18. Skills Demonstrated

- Generative AI Engineering
- Retrieval-Augmented Generation
- Prompt Engineering
- Embedding Generation
- Vector Databases and Hybrid Search
- Python Backend Development
- REST API Development
- AI Evaluation and Guardrails
- Azure Cloud Engineering
- Identity and Access Management
- Docker Containerization
- Automated Software Testing
- CI/CD and Cloud Deployment
- Banking Technology and Domain Knowledge

## Disclaimer

This project is an independent educational and professional
portfolio implementation. All banking policies and operational
documents are fictional and must not be used as actual banking,
legal, compliance or regulatory guidance.

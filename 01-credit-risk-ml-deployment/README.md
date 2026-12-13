# Cloud-Native Credit Risk ML Deployment

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Python](https://img.shields.io/badge/Python-3.12.10-blue)
![Azure](https://img.shields.io/badge/Cloud-Microsoft%20Azure-blue)
![Tests](https://img.shields.io/badge/API%20Tests-18%20Passed-brightgreen)
![Model](https://img.shields.io/badge/Model-XGBoost-orange)

## 1. Project Overview

An end-to-end machine learning engineering project that
predicts loan default risk and exposes predictions through
a secured, containerized REST API deployed on Microsoft Azure.

The project demonstrates the complete ML engineering
lifecycle, from data exploration and model development to
cloud deployment, security, observability and CI/CD.

- Start Date: December 3, 2026
- Completion Date: December 13, 2026
- Status: Completed
- Model Version: 1.0.0

## 2. Business Problem

Financial institutions need to assess potential credit risk
before approving loan applications.

This project develops a binary classification model that
estimates loan default risk using applicant financial
information, employment history, loan characteristics
and previous credit history.

The application is an educational demonstration and is
not intended for actual lending decisions.

## 3. Project Objectives

- Perform exploratory data analysis and data quality checks.
- Prevent data leakage during model development.
- Develop reusable preprocessing pipelines.
- Compare Logistic Regression and XGBoost models.
- Address class imbalance using weighted classifiers.
- Perform hyperparameter tuning and threshold optimization.
- Expose predictions through a FastAPI REST service.
- Implement automated API testing.
- Containerize the application using Docker.
- Deploy the application on Azure Container Apps.
- Secure authentication using Azure Key Vault.
- Implement cloud monitoring and health probes.
- Automate application delivery using GitHub Actions.
- Support reproducible model training and validation.

## 4. Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python 3.12.10 |
| Data Processing | NumPy, Pandas |
| Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn, XGBoost |
| Model Serialization | Joblib |
| REST API | FastAPI, Pydantic, Uvicorn |
| Automated Testing | Pytest, HTTPX |
| Containerization | Docker |
| Container Registry | Azure Container Registry |
| Cloud Hosting | Azure Container Apps |
| Security | Azure Key Vault, Managed Identity, RBAC |
| Authentication | API Key, OpenID Connect |
| Observability | Azure Monitor, Log Analytics |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |
| Development | VS Code, Conda, Jupyter Notebook |

## 5. Solution Architecture

```mermaid
flowchart TD
    A[Public Credit Risk Dataset] --> B[Data Exploration]
    B --> C[Data Cleaning and Feature Selection]
    C --> D[Group-Aware Data Splitting]
    D --> E[Preprocessing Pipeline]
    E --> F[Model Training and Evaluation]
    F --> G[Threshold Optimization]
    G --> H[Approved Model Artifact]
    H --> I[FastAPI Prediction Service]
    I --> J[Docker Image]
    J --> K[Azure Container Registry]
    K --> L[Azure Container Apps]
    M[Azure Key Vault] --> L
    L --> N[Azure Monitor and Log Analytics]
    O[Authorized API Consumer] --> L
```

## 6. Dataset

Dataset: Credit Risk Dataset

Source:
https://www.kaggle.com/datasets/laotse/credit-risk-dataset

The dataset is publicly available and is described by its
publisher as simulated credit bureau data.

| Dataset Characteristic | Value |
|---|---:|
| Original Records | 32,581 |
| Original Columns | 12 |
| Exact Duplicates Removed | 165 |
| Invalid Records Removed | 7 |
| Final Records | 32,409 |
| Selected Input Features | 9 |
| Target Variable | loan_status |

Target classes:

- 0: Non-Default
- 1: Default

The raw dataset is excluded from Git version control.

Dataset integrity is maintained using a SHA-256 checksum.

## 7. Exploratory Data Analysis

The exploratory analysis includes:

- Dataset structure and data types
- Missing value analysis
- Duplicate record identification
- Invalid age and employment values
- Numerical feature distributions
- Categorical feature distributions
- Outlier analysis
- Target class imbalance
- Numerical feature correlations
- Training-only default rate analysis

The original dataset contains approximately 78% non-default
records and 22% default records.

This imbalance makes accuracy alone insufficient for
evaluating model performance.

## 8. Feature Engineering and Preprocessing

### Selected Input Features

| Feature | Description |
|---|---|
| person_age | Applicant age |
| person_income | Applicant income |
| person_home_ownership | Home ownership category |
| person_emp_length | Employment duration |
| loan_intent | Purpose of the loan |
| loan_amnt | Requested loan amount |
| loan_percent_income | Loan amount relative to income |
| cb_person_default_on_file | Previous default indicator |
| cb_person_cred_hist_length | Credit history duration |

### Data Leakage Prevention

Loan grade and loan interest rate were excluded to support
a pre-approval prediction scenario.

These variables may reflect lending decisions that are not
available at the intended prediction stage.

Identical input feature combinations were grouped during
dataset splitting to prevent overlap across partitions.

### Dataset Splitting

| Dataset | Records | Approximate Share |
|---|---:|---:|
| Training | 22,680 | 70% |
| Validation | 4,865 | 15% |
| Test | 4,864 | 15% |

Random seed: 42

### Preprocessing

- Numerical missing values: Median imputation
- Categorical missing values: Most frequent imputation
- Categorical encoding: One-hot encoding
- Logistic Regression: Standard scaling
- XGBoost: No numerical scaling required
- Preprocessing fitted using training data only

The preprocessing pipeline is serialized together with
the trained model to ensure consistent inference.

## 9. Model Development

The following models were evaluated:

- Dummy Classifier
- Logistic Regression
- Weighted Logistic Regression
- XGBoost
- Weighted XGBoost
- Tuned XGBoost
- Tuned Weighted XGBoost

Hyperparameter tuning was performed using RandomizedSearchCV
with group-aware stratified cross-validation.

### Selected Model

Tuned XGBoost Classifier

| Hyperparameter | Value |
|---|---:|
| n_estimators | 300 |
| max_depth | 4 |
| learning_rate | 0.2 |
| subsample | 0.9 |
| colsample_bytree | 0.7 |
| min_child_weight | 3 |
| reg_alpha | 1 |
| reg_lambda | 1 |
| random_state | 42 |

The final classification threshold was selected by
maximizing F1 score on the validation dataset.

Optimized threshold: approximately 0.330733

## 10. Model Performance

| Metric | Validation | Test |
|---|---:|---:|
| Accuracy | 88.32% | 87.17% |
| Precision | 75.61% | 73.80% |
| Recall | 69.25% | 66.36% |
| F1 Score | 72.29% | 69.88% |
| ROC-AUC | 90.25% | 90.25% |
| Average Precision | 81.94% | 81.46% |

The final model was evaluated on the held-out test dataset
after model selection and threshold optimization.

### Test Confusion Matrix

| Actual / Predicted | Non-Default | Default |
|---|---:|---:|
| Non-Default | 3,516 | 257 |
| Default | 367 | 724 |

The optimized threshold balances precision and recall
for this educational classification use case.

The model score has not undergone probability calibration
and should not be interpreted as a validated banking
probability of default.

## 11. Reproducible Model Training

The notebook-based training workflow was consolidated into
a standalone Python training script.

Files:

- src/train_model.py
- src/compare_models.py
- src/dataset.sha256
- src/model.sha256

The training script reproduces:

- Data cleaning
- Feature selection
- Group-aware dataset splitting
- Preprocessing
- Tuned XGBoost training
- Threshold optimization
- Model evaluation
- Model serialization

The candidate model was compared against the original
approved model across 4,864 test records.

Validation included:

- Feature column equivalence
- Classification threshold equivalence
- Prediction probability equivalence within tolerance
- Exact classification agreement

Numerical tolerance: 0.000001

The approved model remains separate from candidate models.

## 12. REST API

The application uses FastAPI and Pydantic for REST API
development, request validation and response serialization.

### API Endpoints

| Method | Endpoint | API Key Required |
|---|---|---|
| GET | / | No |
| GET | /health | No |
| GET | /model-info | Yes |
| POST | /predict | Yes |
| GET | /docs | No |
| GET | /redoc | No |

Cloud access is additionally restricted by IP address.

### Sample Prediction Request

```json
{
  "person_age": 21,
  "person_income": 10000,
  "person_home_ownership": "OWN",
  "person_emp_length": 2,
  "loan_intent": "HOMEIMPROVEMENT",
  "loan_amnt": 4500,
  "loan_percent_income": 0.45,
  "cb_person_default_on_file": "N",
  "cb_person_cred_hist_length": 2
}
```

### Illustrative Prediction Response

```json
{
  "prediction": 1,
  "prediction_label": "Default",
  "default_probability": 0.9999,
  "threshold": 0.330733,
  "model_version": "1.0.0"
}
```

Numerical response values are rounded for illustration.

Protected endpoints require the X-API-Key request header.

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful request |
| 401 | Invalid or missing API key |
| 405 | Unsupported HTTP method |
| 422 | Request validation failure |
| 500 | Unexpected prediction failure |
| 503 | Application or authentication unavailable |

## 13. Automated Testing

The application includes 18 automated API tests covering:

- Root endpoint
- Health endpoint
- Model information endpoint
- Valid prediction
- Invalid age
- Invalid income
- Invalid categorical values
- Missing mandatory fields
- Optional employment duration
- Cross-field consistency validation
- Unexpected input fields
- Unsupported HTTP methods
- Missing API key
- Invalid API key
- Protected model information
- Missing server authentication configuration
- Model unavailability
- Health check authentication configuration

All 18 tests passed during local and GitHub Actions
validation.

## 14. Docker Containerization

The FastAPI application is packaged as a Docker image.

Container implementation includes:

- Python 3.12.10 slim base image
- Dedicated production dependencies
- Non-root application user
- Embedded approved model artifact
- Environment-based configuration
- Port 8000
- Docker build context exclusions
- Container health validation

The application was validated locally in Docker before
deployment to Azure.

## 15. Azure Cloud Deployment

```mermaid
flowchart LR
    A[Authorized Client] -->|HTTPS and API Key| B[Azure Container Apps]
    C[Azure Container Registry] -->|Managed Identity| B
    D[Azure Key Vault] -->|Secret Reference| B
    B --> E[Azure Monitor]
    B --> F[Log Analytics]
```

### Deployment Configuration

| Configuration | Value |
|---|---|
| Azure Region | Central India |
| ACR Tier | Basic |
| Container Apps Workload | Consumption |
| CPU | 0.5 vCPU |
| Memory | 1 GiB |
| Minimum Replicas | 0 |
| Maximum Replicas | 1 |
| Container Port | 8000 |
| External Access | IP Restricted |
| Transport Security | HTTPS |

Scale-to-zero reduces idle application compute usage.

Azure Container Registry and other services may continue
to incur charges independently of application replicas.

## 16. Security Architecture

Implemented security controls:

- HTTPS communication
- IP-based ingress restrictions
- API key authentication
- Azure Key Vault secret storage
- Managed Identity for registry authentication
- Managed Identity for Key Vault access
- Resource-scoped Azure RBAC
- Separate runtime and CI/CD identities
- GitHub Actions OIDC authentication
- Non-root Docker execution
- Request schema validation
- Model artifact checksum validation

No API keys, passwords, raw datasets or serialized model
files are committed to GitHub.

## 17. Health Probes

Azure Container Apps uses HTTP health probes to monitor
application availability.

| Configuration | Startup | Readiness | Liveness |
|---|---:|---:|---:|
| Endpoint | /health | /health | /health |
| Port | 8000 | 8000 | 8000 |
| Initial Delay | 5s | 5s | 10s |
| Period | 5s | 10s | 15s |
| Timeout | 3s | 3s | 3s |
| Failure Threshold | 30 | 3 | 3 |

The health endpoint checks model availability and
authentication configuration.

A shared endpoint is used for all three probe types as
a simplified portfolio implementation.

## 18. Monitoring and Observability

Implemented monitoring capabilities:

- Application startup and shutdown logging
- Prediction request logging
- Prediction error logging
- Authentication failure monitoring
- Azure Container Apps console logs
- Azure Container Apps system logs
- CPU usage monitoring
- Memory usage monitoring
- Request count monitoring
- Replica count monitoring
- Container restart monitoring

Azure Log Analytics supports Kusto Query Language (KQL)
queries for operational troubleshooting.

### Sample KQL Query

```kusto
ContainerAppConsoleLogs_CL
| where ContainerAppName_s == "credit-risk-api"
| project TimeGenerated, RevisionName_s, Log_s
| order by TimeGenerated desc
| take 50
```

Application logging avoids intentionally recording API
keys or complete prediction request payloads.

## 19. CI/CD Architecture

```mermaid
flowchart TD
    A[GitHub Push or Manual Trigger] --> B[GitHub Actions]
    B --> C[Azure OIDC Authentication]
    C --> D[Retrieve Approved Image from ACR]
    D --> E[Extract Approved Model]
    E --> F[Verify Model SHA-256 Checksum]
    F --> G[Install Python Dependencies]
    G --> H[Execute Automated API Tests]
    H --> I[Build Docker Image]
    I --> J[Container Health Validation]
    J --> K[Push Validated Image to ACR]
    K --> L[Deploy Azure Container Apps Revision]
    L --> M[Validate Revision Readiness]
```

### CI/CD Implementation

- GitHub-hosted Ubuntu 24.04 runner
- Python 3.12.10
- Passwordless Azure OIDC authentication
- Repository and main branch federated identity restriction
- Approved model retrieval from an immutable ACR image digest
- SHA-256 model integrity verification
- Automated API tests
- Docker image build and smoke testing
- Unique deployment image tags
- Automated Azure Container Apps deployment
- Azure revision readiness validation
- Manual and project-specific push triggers

### Model Training and Application Delivery

Model training is separated from application deployment.

The application pipeline reuses the approved model rather
than downloading the dataset and retraining the model
for every application code change.

This ensures consistent model behavior across application
releases and avoids unnecessary training overhead.

## 20. Repository Structure

```text
ai-ml-engineering-portfolio/
|
|-- .github/
|   `-- workflows/
|       `-- credit-risk-cicd.yml
|
`-- 01-credit-risk-ml-deployment/
    |-- app/
    |   |-- main.py
    |   |-- schemas.py
    |   |-- predictor.py
    |   `-- security.py
    |
    |-- data/
    |   |-- raw/
    |   `-- processed/
    |
    |-- models/
    |
    |-- notebooks/
    |   |-- 01_exploratory_data_analysis.ipynb
    |   |-- 02_data_preprocessing.ipynb
    |   |-- 03_model_training.ipynb
    |   `-- 04_model_evaluation.ipynb
    |
    |-- src/
    |   |-- train_model.py
    |   |-- compare_models.py
    |   |-- dataset.sha256
    |   `-- model.sha256
    |
    |-- scripts/
    |   `-- setup_azure_env.ps1
    |
    |-- tests/
    |   `-- test_api.py
    |
    |-- Dockerfile
    |-- .dockerignore
    |-- .gitignore
    |-- requirements.txt
    |-- requirements-prod.txt
    |-- requirements-lock.txt
    `-- README.md
```

Raw data, processed data and model artifacts are generated
locally and excluded from version control.

## 21. Local Setup and Execution

### Prerequisites

- Python 3.12.10
- Conda
- Git
- Docker Desktop
- Azure CLI for cloud operations

### Clone the Repository

```bash
git clone <repository-url>
cd ai-ml-engineering-portfolio/01-credit-risk-ml-deployment
```

### Create Python Environment

```bash
conda create -n credit-risk --override-channels \
  -c conda-forge python=3.12.10 pip -y

conda activate credit-risk

python -m pip install -r requirements.txt
```

### Generate Model Artifact

Download the dataset from the documented Kaggle source
and place it at:

```text
data/raw/credit_risk_dataset.csv
```

Verify the dataset checksum against src/dataset.sha256.

Execute:

```bash
python src/train_model.py
```

The training script generates:

```text
models/credit_risk_model_candidate.joblib
```

For a new local setup, review the candidate model results
before copying the candidate to:

```text
models/credit_risk_model.joblib
```

Do not overwrite an existing approved model without
performing model equivalence validation.

### Run the API

PowerShell:

```powershell
$env:CREDIT_RISK_API_KEY = "local-test-key"

python -m uvicorn app.main:app --reload
```

Swagger documentation:

http://127.0.0.1:8000/docs

### Run Automated Tests

```bash
python -m pytest tests/test_api.py -v
```

### Build Docker Image

```bash
docker build -t credit-risk-api:local .
```

### Run Docker Container

```powershell
docker run -d --name credit-risk-local `
  -p 127.0.0.1:8000:8000 `
  -e CREDIT_RISK_API_KEY=local-test-key `
  credit-risk-api:local
```

The example API key is intended for local testing only.

## 22. Project Milestones

- [x] Environment and repository setup
- [x] Exploratory data analysis
- [x] Data cleaning and preprocessing
- [x] Baseline and advanced model training
- [x] Hyperparameter tuning
- [x] Threshold optimization
- [x] Model serialization
- [x] FastAPI development
- [x] Automated API testing
- [x] Docker containerization
- [x] Azure Container Registry integration
- [x] Azure Container Apps deployment
- [x] Managed Identity and RBAC
- [x] Azure Key Vault integration
- [x] API authentication
- [x] Azure Monitor and Log Analytics
- [x] Startup, readiness and liveness probes
- [x] Reproducible model training
- [x] Model equivalence validation
- [x] GitHub Actions OIDC integration
- [x] Continuous Integration
- [x] Continuous Deployment
- [x] End-to-end cloud API validation

## 23. Limitations and Future Enhancements

The project demonstrates cloud-native ML engineering
patterns but is not a production-certified lending system.

Potential enhancements include:

- Model explainability and feature importance analysis
- Fairness and age-related feature assessment
- Probability calibration
- Business-cost-based threshold optimization
- Independent external model validation
- Model drift and data drift monitoring
- Automated model retraining and approval workflows
- Dedicated model registry
- Separate readiness and liveness endpoints
- Automated rollback and deployment approval gates
- Load and performance testing
- Automated monitoring alerts
- Dependency vulnerability scanning
- Docker image size optimization
- Infrastructure as Code

The dataset does not provide borrower identifiers or
reliable temporal information. Therefore, borrower-level
independence and time-based validation cannot be guaranteed.

## 24. Key Engineering Outcomes

- Developed an end-to-end ML classification pipeline.
- Achieved a held-out test ROC-AUC of approximately 90.25%.
- Implemented reproducible model training and validation.
- Developed a secured REST API with 18 automated tests.
- Deployed a containerized ML application on Microsoft Azure.
- Integrated Key Vault and Managed Identity authentication.
- Implemented cloud observability and health monitoring.
- Automated application delivery through GitHub Actions.
- Separated model development from application deployment.

## 25. Disclaimer

This project was developed independently for educational
and professional portfolio purposes using a publicly
available dataset.

No employer systems, proprietary code, confidential
information or customer data were used.

The model must not be used for real-world credit approval,
financial decisions or regulatory reporting.
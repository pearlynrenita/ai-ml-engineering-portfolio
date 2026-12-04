# Cloud-Native Credit Risk ML Deployment

## Project Status

- Status: In Progress
- Start Date: December 3, 2026
- Target Completion: December 15, 2026
- Current Phase: EDA completed; preparing for data preprocessing

## Business Problem

Financial institutions require reliable credit risk
prediction services that can be integrated into
banking application workflows.

Machine learning can support credit risk assessment
by identifying patterns in applicant characteristics,
loan attributes and historical credit information.

## Objective

Build and deploy a machine learning model that predicts
credit risk through a cloud-hosted REST API.

The project demonstrates an end-to-end ML engineering
workflow covering data analysis, preprocessing, model
development, API integration, containerization,
cloud deployment, automated testing and monitoring.

## Proposed Architecture

```mermaid
flowchart TD
    A[Client Application] --> B[FastAPI REST API]
    B --> C[Input Validation]
    C --> D[Data Preprocessing]
    D --> E[ML Model]
    E --> F[Credit Risk Prediction]
```

### Cloud Deployment Architecture

```mermaid
flowchart LR
    A[Python Application] --> B[Docker Image]
    B --> C[Azure Container Registry]
    C --> D[Azure Container Apps]
    D --> E[HTTPS Endpoint]
```

## Target Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.12.10 |
| Data Processing | NumPy, Pandas |
| Data Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn, XGBoost |
| Model Serialization | Joblib |
| API Development | FastAPI, Pydantic |
| API Server | Uvicorn |
| Automated Testing | Pytest, HTTPX |
| Containerization | Docker |
| Container Registry | Azure Container Registry |
| Cloud Deployment | Azure Container Apps |
| Secrets Management | Azure Key Vault |
| Cloud Monitoring | Azure Monitor, Log Analytics |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |
| Environment Management | Conda |
| Development Tools | VS Code, JupyterLab |

## Dataset

### Dataset Overview

| Attribute | Details |
|---|---|
| Dataset Name | Credit Risk Dataset |
| Source | Kaggle |
| Publisher | Lao Tse |
| Published Licence | CC0 |
| File Name | credit_risk_dataset.csv |
| Total Records | 32,581 |
| Total Columns | 12 |
| Candidate Input Features | 11 |
| Numerical Features | 7 |
| Categorical Features | 4 |
| Target Variable | loan_status |
| Learning Type | Supervised Learning |
| Problem Type | Binary Classification |

Dataset source:

[Credit Risk Dataset - Kaggle](https://www.kaggle.com/datasets/laotse/credit-risk-dataset)

The dataset simulates credit bureau data and is used
for educational and portfolio demonstration purposes.

### Target Variable

| Class | Description |
|---|---|
| 0 | Non-default |
| 1 | Default |

### Data Dictionary

| Feature | Type | Description |
|---|---|---|
| person_age | Numerical | Applicant age in years |
| person_income | Numerical | Annual applicant income |
| person_home_ownership | Categorical | Home ownership status |
| person_emp_length | Numerical | Employment duration in years |
| loan_intent | Categorical | Purpose of the loan |
| loan_grade | Categorical | Assigned loan risk grade |
| loan_amnt | Numerical | Loan amount |
| loan_int_rate | Numerical | Loan interest rate |
| loan_status | Binary Target | Loan default status |
| loan_percent_income | Numerical | Loan amount relative to income |
| cb_person_default_on_file | Categorical | Previous default history |
| cb_person_cred_hist_length | Numerical | Credit history length in years |

## Exploratory Data Analysis

### EDA Notebook

[View Exploratory Data Analysis Notebook](notebooks/01_exploratory_data_analysis.ipynb)

The notebook documents dataset exploration, data
quality assessment, statistical analysis and
visualization.

### Key EDA Findings

| Metric | Result |
|---|---:|
| Total Records | 32,581 |
| Distinct Records | 32,416 |
| Non-default Records | 25,473 |
| Default Records | 7,108 |
| Non-default Percentage | 78.18% |
| Default Percentage | 21.82% |
| Class Imbalance Ratio | 3.58:1 |
| Total Missing Values | 4,011 |
| Records with Missing Values | 3,943 |
| Records without Missing Values | 28,638 |
| Exact Duplicate Rows Beyond First Occurrence | 165 |
| Records Flagged by Age or Employment Rules | 7 |
| Missing Target Values | 0 |

### Missing Value Analysis

| Feature | Missing Count | Missing Percentage |
|---|---:|---:|
| loan_int_rate | 3,116 | 9.56% |
| person_emp_length | 895 | 2.75% |

The remaining ten columns contain no missing values.

### Data Quality Observations

- Implausible applicant age values were identified.
- Implausible employment duration values were identified.
- Exact duplicate rows were identified.
- Applicant income contains extreme high values.
- Several numerical features exhibit potential skewness.
- Statistical outliers require further investigation.
- Categorical features require appropriate encoding.
- Target class imbalance requires suitable evaluation metrics.
- Potential target leakage requires investigation.

Statistical outliers are not automatically considered
invalid records. Plausible extreme observations may
contain useful information for credit risk prediction.

### EDA Activities

- Dataset structure and schema analysis
- Numerical and categorical feature identification
- Descriptive statistical analysis
- Missing value analysis
- Duplicate record analysis
- Data consistency validation
- IQR-based outlier analysis
- Target class imbalance analysis
- Target distribution visualization
- Missing value visualization
- Numerical feature histograms
- Numerical feature box plots
- Categorical feature count plots
- Numerical correlation analysis
- Consolidated EDA documentation

Applicant age and credit history length exhibit a
strong positive correlation of 0.86, indicating
potential multicollinearity.

Loan amount and loan-to-income ratio exhibit a
positive correlation of 0.57.

These relationships will be reassessed using cleaned
training data before final feature selection.

Target-dependent feature analysis is deferred until
after dataset splitting to minimize information leakage.

## Proposed Data Preprocessing Strategy

- Investigate and resolve exact duplicate records.
- Handle invalid and inconsistent observations.
- Preserve plausible statistical outliers.
- Evaluate feature availability at prediction time.
- Investigate potential target leakage.
- Create stratified training, validation and test datasets.
- Perform target-dependent analysis on training data.
- Evaluate numerical missing value imputation.
- Implement suitable categorical feature encoding.
- Evaluate numerical feature scaling and transformation.
- Build reusable Scikit-learn preprocessing pipelines.
- Learn preprocessing parameters from training data only.
- Evaluate class imbalance handling techniques.
- Preserve the original raw dataset.

Final preprocessing decisions will be made after
practical investigation and validation.

## Proposed Model Development Strategy

The following models will be evaluated:

| Model | Purpose |
|---|---|
| Logistic Regression | Baseline classification model |
| Class-weighted Logistic Regression | Imbalance-aware baseline |
| XGBoost | Gradient-boosted classification model |
| Weighted XGBoost | Imbalance-aware classification model |

Model performance will be evaluated using appropriate
classification metrics, including:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Precision-recall metrics
- Confusion matrix

The majority-class baseline accuracy of the original
dataset is approximately 78.18%.

Accuracy alone is insufficient because a model that
always predicts non-default would fail to identify
defaulting borrowers.

The final model will be selected based on validation
performance and evaluated using held-out test data.

## Project Structure

```text
01-credit-risk-ml-deployment/
|
|-- app/
|-- data/
|   |-- raw/
|   |-- processed/
|-- docs/
|-- models/
|-- notebooks/
|   |-- 01_exploratory_data_analysis.ipynb
|-- src/
|-- tests/
|-- .gitignore
|-- README.md
|-- requirements.txt
|-- requirements-lock.txt
```

### Directory Responsibilities

| Directory | Purpose |
|---|---|
| app/ | FastAPI application and API components |
| data/raw/ | Original dataset |
| data/processed/ | Cleaned and processed datasets |
| docs/ | Architecture and project documentation |
| models/ | Serialized machine learning artifacts |
| notebooks/ | Exploratory analysis and experimentation |
| src/ | Reusable ML engineering source code |
| tests/ | Automated test cases |

Empty directories may not appear in GitHub until
they contain tracked files.

Raw datasets, processed datasets and generated model
artifacts are currently excluded from Git version
control.

## Reproducing the EDA

### Prerequisites

- Git
- Anaconda or Miniconda
- Visual Studio Code
- Microsoft Python extension for VS Code
- Microsoft Jupyter extension for VS Code

### Step 1: Clone the Repository

Clone the portfolio repository using its GitHub URL.

```bash
git clone https://github.com/pearlynrenita/ai-ml-engineering-portfolio.git
```

Navigate to the project directory.

```bash
cd ai-ml-engineering-portfolio/01-credit-risk-ml-deployment
```

### Step 2: Create the Python Environment

```bash
conda create -n credit-risk --override-channels -c conda-forge python=3.12.10 pip -y
```

Activate the environment.

```bash
conda activate credit-risk
```

Verify the Python version.

```bash
python --version
```

Expected Python version:

```text
Python 3.12.10
```

### Step 3: Install Project Dependencies

```bash
python -m pip install -r requirements.txt
```

Verify dependency compatibility.

```bash
python -m pip check
```

Expected output:

```text
No broken requirements found.
```

The requirements.txt file contains the standardized
direct project dependencies.

The requirements-lock.txt file captures the dependency
versions from the development environment.

Cross-platform dependency compatibility will be
validated during subsequent deployment activities.

### Step 4: Download the Dataset

Download the dataset from:

https://www.kaggle.com/datasets/laotse/credit-risk-dataset

Extract the downloaded ZIP file.

Create the data/raw directory if it does not exist.

Place the CSV file at the following location:

```text
data/raw/credit_risk_dataset.csv
```

The dataset is not included in the GitHub repository.

### Step 5: Open the Project in VS Code

From the project directory, execute:

```bash
code .
```

Open the EDA notebook:

```text
notebooks/01_exploratory_data_analysis.ipynb
```

Select the credit-risk Python kernel.

Execute all notebook cells sequentially.

## Implementation Checklist

### Development Environment

- [x] Development environment setup
- [x] Git and GitHub repository setup
- [x] Project folder structure creation
- [x] VS Code and Python interpreter configuration
- [x] Python dependency standardization
- [x] Dependency compatibility and import verification
- [x] Dependency snapshot creation
- [x] Dependency snapshot comparison across development laptops
- [x] Git exclusion configuration

### Dataset and Exploratory Data Analysis

- [x] Dataset selection and acquisition
- [x] Dataset consistency verification
- [x] Jupyter Notebook environment configuration
- [x] Dataset loading and inspection
- [x] Numerical and categorical feature identification
- [x] Descriptive statistical analysis
- [x] Missing value analysis
- [x] Duplicate record analysis
- [x] Data validation and consistency checks
- [x] IQR-based outlier analysis
- [x] Target class imbalance analysis
- [x] Numerical and categorical visualization
- [x] EDA findings documentation
- [x] Detailed correlation findings verification
- [x] Notebook reproducibility verification
- [x] Notebook privacy and publication checks
- [x] EDA notebook publication to GitHub

### Data Preparation and Feature Engineering

- [ ] Dataset cleaning
- [ ] Duplicate handling
- [ ] Invalid record handling
- [ ] Feature eligibility and leakage assessment
- [ ] Stratified dataset splitting
- [ ] Training-data default rate analysis
- [ ] Missing value imputation
- [ ] Categorical feature encoding
- [ ] Numerical feature scaling and transformation
- [ ] Preprocessing pipeline development
- [ ] Preprocessing validation

### Model Development

- [ ] Logistic Regression baseline model
- [ ] Class-weighted Logistic Regression
- [ ] XGBoost model development
- [ ] XGBoost class imbalance handling
- [ ] Model training and evaluation
- [ ] Hyperparameter tuning
- [ ] Final model selection
- [ ] Held-out test dataset evaluation
- [ ] Model serialization

### API Development and Testing

- [ ] FastAPI development
- [ ] Pydantic input validation
- [ ] Prediction endpoint implementation
- [ ] Health check endpoint
- [ ] Error handling
- [ ] API validation and testing
- [ ] Automated test cases

### Containerization and Cloud Deployment

- [ ] Docker environment configuration
- [ ] Dockerfile development
- [ ] Docker image creation
- [ ] Local container testing
- [ ] Azure Container Registry integration
- [ ] Azure Container Apps deployment
- [ ] HTTPS endpoint verification
- [ ] Azure Key Vault and secrets management
- [ ] API security validation

### CI/CD and Monitoring

- [ ] GitHub Actions workflow configuration
- [ ] Automated build and test integration
- [ ] CI/CD integration
- [ ] Application logging
- [ ] Azure Monitor integration
- [ ] Log Analytics integration
- [ ] Deployment health checks
- [ ] End-to-end testing

### Final Documentation

- [ ] Architecture documentation
- [ ] API usage documentation
- [ ] Deployment documentation
- [ ] Final project verification
- [ ] Portfolio documentation

## Expected Deliverables

- Documented exploratory data analysis notebook
- Reusable data preprocessing pipeline
- Trained machine learning model
- Model evaluation results
- Serialized machine learning artifacts
- REST API application
- Docker container
- Azure cloud deployment
- Automated API and ML test cases
- CI/CD workflow
- Application logging and monitoring
- Architecture and deployment documentation

## Responsible AI Considerations

- Potential target leakage will be investigated.
- Feature availability at prediction time will be assessed.
- Class imbalance will be addressed during model development.
- Applicant age and other features will be considered
  from a fairness and regulatory perspective.
- Model evaluation will use appropriate classification metrics.
- The held-out test dataset will be reserved for final evaluation.
- Dataset limitations will be documented.

The dataset may not represent real-world banking
customer populations.

The default observation period is not established,
and unique customer or loan identifiers are unavailable.

The resulting model is intended for educational and
portfolio demonstration purposes only.

It is not intended for production lending decisions
without appropriate validation, fairness assessment,
governance and regulatory review.

## Data Privacy

Only public or synthetic financial datasets will be used.

No confidential banking information, employer data,
private customer records or proprietary business
information will be included.

Raw and processed datasets are excluded from Git
version control.

Credentials, secrets and environment-specific
configuration must not be committed to GitHub.

Implementation artifacts will be published progressively.
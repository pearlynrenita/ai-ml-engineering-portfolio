# AI and Machine Learning Engineering Portfolio

**[Pearlyn Renita](https://github.com/pearlynrenita)** | Machine learning, cloud deployment and applied AI

I build banking applications that serve credit risk predictions through a secured API and retrieve supporting evidence from policy documents. Eight capstones explore model selection, evaluation and error analysis across tabular data, images and time series.

## Banking projects

### [Cloud-Native Credit Risk ML Deployment](./01-credit-risk-ml-deployment/README.md)

**Completed** | December 3-13, 2026

I compared logistic regression and XGBoost on 32,581 credit risk records and deployed the prediction service on Azure Container Apps.

| Test ROC-AUC | Test accuracy | Automated API tests |
|---|---|---|
| 90.25% | 87.17% | 18 passed |

- **Training and validation** - Built a reproducible training workflow and separated model training from application deployment.
- **API and deployment** - Implemented a FastAPI service with Pydantic validation, tested it with pytest and packaged it with Docker. Stored the image in Azure Container Registry.
- **Access controls** - Combined API authentication and IP restrictions with Azure Key Vault, managed identity and role-based access control.
- **Operations** - Configured Azure Monitor, Log Analytics and health probes. Automated deployment with GitHub Actions and Azure OIDC.

**Core libraries** | Python, pandas, scikit-learn, XGBoost, FastAPI, Pydantic and pytest


### [Cloud-Native Banking RAG Assistant](./02-banking-rag-assistant/)

**Status:** Completed

**Technology Stack:** Python | Azure OpenAI | Azure AI Search |
Azure Blob Storage | FastAPI | Docker | Azure Container Apps |
Managed Identity | GitHub Actions

An end-to-end, cloud-native Retrieval-Augmented Generation (RAG)
application for intelligent banking policy and operational
knowledge retrieval.

**Key Achievements:**

- Developed an automated document ingestion pipeline covering
  PDF extraction, preprocessing, token-based chunking,
  embedding generation and vector indexing.
- Processed 8 synthetic banking policy documents, generating
  48 indexed chunks with 1536-dimensional embeddings.
- Implemented keyword, vector and hybrid search with
  metadata filtering and context management.
- Integrated GPT-4.1-mini for context-grounded answers,
  document citations, abstention and clarification.
- Implemented AI guardrails, API authentication and
  administrative access controls.
- Achieved 98.57% Retrieval Recall@5 and 88.57% expected-fact
  answer correctness across a 50-question evaluation dataset.
- Achieved 100% abstention accuracy and prompt injection
  blocking on the respective evaluation test cases.
- Developed 92 passing automated tests.
- Containerized and deployed the application on Azure
  Container Apps with Managed Identity and RBAC.
- Automated testing, container builds and cloud deployment
  using GitHub Actions and passwordless OIDC authentication.

**Project Documentation:**
[View Project](./02-banking-rag-assistant/)


## [Machine learning and AI capstones](./00_ml_ai_learning_projects/)

Each link opens the project documentation, notebook and setup instructions. The first four results come from reruns of the revised notebooks.

| Data science project | Approach | Finding |
|---|---|---|
| [Earthquake damage prediction](./00_ml_ai_learning_projects/01-earthquake-damage-prediction/) | Five classifiers and a majority baseline | The neural network achieved 69.21% validation accuracy and 0.6274 macro F1. |
| [FIFA player analysis](./00_ml_ai_learning_projects/02-fifa-player-analysis/) | PCA and K-Means | Three profiles among 16,242 outfield players showed substantial overlap. |
| [Handwritten digit recognition](./00_ml_ai_learning_projects/03-handwritten-digit-recognition/) | Convolutional neural network | The model correctly classified 9,865 of 10,000 MNIST test images. |
| [Texas salary prediction](./00_ml_ai_learning_projects/04-texas-salary-prediction/) | Regression with cross-fitted target encoding | The decision tree had the lowest mean absolute error at $3,532. Random forest had the highest R-squared at 0.9294. |

The next four results come from the original experiments. The revised pipelines were checked with synthetic inputs and still require full runs on the original datasets.

| AI and forecasting project | Approach | Original finding |
|---|---|---|
| [Dog breed classification](./00_ml_ai_learning_projects/05-dog-breed-classification/) | MobileNetV2 transfer learning | Peak validation accuracy reached 69.30% across 120 breeds. |
| [Face image classification](./00_ml_ai_learning_projects/06-gender-detection/) | Custom CNN and three pretrained networks | The CNN matched 96% of validation folder labels. These labels cannot establish gender identity. |
| [Chest X-ray classification](./00_ml_ai_learning_projects/07-pneumonia-classification/) | Four image classifiers | VGG16 achieved 91% test accuracy. Class-level recall exposed a single-class failure in EfficientNetB0. Educational use only. |
| [Rainfall forecasting](./00_ml_ai_learning_projects/08-rainfall-time-series-forecasting/) | LSTM, GRU, ARIMA and SARIMA | SARIMA recorded a mean absolute error of 20.37 mm on a fixed 12-month forecast. |

## Running a project

Open the project's README for its environment and data requirements. The capstones use separate Python environments. Keep private datasets, credentials and trained weights outside Git. Individual project documentation includes contributor credits where recorded.

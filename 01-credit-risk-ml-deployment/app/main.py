import joblib
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException

from app.schemas import CreditRiskRequest, CreditRiskResponse
from app.predictor import predict_credit_risk
import logging

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

# Define the model artifact location
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "credit_risk_model.joblib"


# Manage application startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):

    # Load the trained model during startup
    app.state.model_artifact = joblib.load(MODEL_PATH)

    logger.info("Credit risk model loaded successfully.")
    logger.info("Model: %s", app.state.model_artifact["model_name"])
    logger.info("Version: %s", app.state.model_artifact["model_version"])

    yield

    # Release the model during shutdown
    app.state.model_artifact = None

    logger.info("Credit risk model released.")


# Create the FastAPI application
app = FastAPI(
    title="Credit Risk Prediction API",
    description="Machine Learning API for credit risk prediction",
    version="1.0.0",
    lifespan=lifespan
)


# Define the root endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to Credit Risk Prediction API",
        "version": "1.0.0"
    }


# Define the health check endpoint
@app.get("/health", tags=["Health"])
def health_check(request: Request):
    return {
        "status": "healthy",
        "service": "Credit Risk Prediction API",
        "version": "1.0.0",
        "model_loaded": request.app.state.model_artifact is not None
    }

# Define the credit risk prediction endpoint
@app.post(
    "/predict",
    response_model=CreditRiskResponse,
    tags=["Prediction"]
)
def predict(
    request_data: CreditRiskRequest,
    request: Request
):

    model_artifact = request.app.state.model_artifact

    # Check model availability
    if model_artifact is None:
        logger.error("ML model is unavailable")

        raise HTTPException(
            status_code=503,
            detail="Model service is unavailable"
        )

    try:
        logger.info("Prediction request received")

        # Generate prediction
        result = predict_credit_risk(
            request_data,
            model_artifact
        )

        logger.info("Prediction completed successfully")

        return result

    except Exception:
        logger.exception("Prediction failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected prediction error occurred"
        )
    
# Define the model information endpoint
@app.get("/model-info", tags=["Model Information"])
def model_info(request: Request):

    # Retrieve the loaded model artifact
    artifact = request.app.state.model_artifact

    # Return model metadata
    return {
        "model_name": artifact["model_name"],
        "model_version": artifact["model_version"],
        "threshold": artifact["threshold"],
        "feature_count": len(artifact["feature_columns"]),
        "feature_columns": artifact["feature_columns"],
        "target_column": artifact["target_column"],
        "validation_metrics": artifact["validation_metrics"],
        "test_metrics": artifact["test_metrics"]
    }
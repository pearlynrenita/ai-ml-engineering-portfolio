import pytest
from fastapi.testclient import TestClient
from app.main import app
import os
from unittest.mock import patch
TEST_API_KEY = "credit-risk-test-key"

# Initialize the API test client
@pytest.fixture(scope="module")
def client():
    # Configure a temporary API key for testing
    with patch.dict(os.environ, {
        "CREDIT_RISK_API_KEY": TEST_API_KEY
    }):
        with TestClient(app) as test_client:
            test_client.headers.update({
                "X-API-Key": TEST_API_KEY
            })
            yield test_client




# Prepare valid sample input
@pytest.fixture
def valid_payload():
    return {
        "person_age": 21,
        "person_income": 10000,
        "person_home_ownership": "OWN",
        "person_emp_length": 2.0,
        "loan_intent": "HOMEIMPROVEMENT",
        "loan_amnt": 4500,
        "loan_percent_income": 0.45,
        "cb_person_default_on_file": "N",
        "cb_person_cred_hist_length": 2
    }




# TC01 - Test root endpoint
def test_root(client):
    response = client.get("/")


    assert response.status_code == 200
    assert response.json()["version"] == "1.0.0"




# TC02 - Test health endpoint
def test_health(client):
    response = client.get("/health")


    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_loaded"] is True




# TC03 - Test model information endpoint
def test_model_info(client):
    response = client.get("/model-info")


    assert response.status_code == 200
    assert response.json()["feature_count"] == 9
    assert response.json()["model_version"] == "1.0.0"




# TC04 - Test valid prediction
def test_valid_prediction(client, valid_payload):
    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 200


    result = response.json()


    assert result["prediction"] == 1
    assert result["prediction_label"] == "Default"
    assert 0 <= result["default_probability"] <= 1
    assert result["model_version"] == "1.0.0"


    assert result["prediction"] == int(
        result["default_probability"] >= result["threshold"]
    )




# TC05 - Test invalid age
def test_invalid_age(client, valid_payload):
    valid_payload["person_age"] = 15


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC06 - Test negative income
def test_invalid_income(client, valid_payload):
    valid_payload["person_income"] = -10000


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC07 - Test invalid categorical value
def test_invalid_category(client, valid_payload):
    valid_payload["person_home_ownership"] = "UNKNOWN"


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC08 - Test missing mandatory field
def test_missing_required_field(client, valid_payload):
    del valid_payload["person_income"]


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC09 - Test missing optional field
def test_missing_optional_field(client, valid_payload):
    del valid_payload["person_emp_length"]


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 200




# TC10 - Test cross-field validation
def test_cross_field_validation(client, valid_payload):
    valid_payload["person_emp_length"] = 30


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC11 - Test unexpected input field
def test_extra_field(client, valid_payload):
    valid_payload["loan_grade"] = "A"


    response = client.post("/predict", json=valid_payload)


    assert response.status_code == 422




# TC12 - Test incorrect HTTP method
def test_invalid_http_method(client):
    response = client.get("/predict")


    assert response.status_code == 405

# Test prediction without an API key
def test_missing_api_key(client, valid_payload):
    with TestClient(app) as unauthenticated_client:
        response = unauthenticated_client.post(
            "/predict",
            json=valid_payload
        )

    assert response.status_code == 401


# Test prediction with an incorrect API key
def test_invalid_api_key(client, valid_payload):
    response = client.post(
        "/predict",
        json=valid_payload,
        headers={"X-API-Key": "incorrect-key"}
    )

    assert response.status_code == 401


# Test model information without authentication
def test_model_info_without_api_key(client):
    with TestClient(app) as unauthenticated_client:
        response = unauthenticated_client.get("/model-info")

    assert response.status_code == 401


# Test missing server-side API key configuration
def test_server_api_key_not_configured(client, valid_payload):
    with patch.dict(os.environ, {"CREDIT_RISK_API_KEY": ""}):
        response = client.post(
            "/predict",
            json=valid_payload
        )

    assert response.status_code == 503

# Test health endpoint when the ML model is unavailable
def test_health_model_unavailable(client):
    with patch.object(app.state, "model_artifact", None):
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "Application is not ready"


# Test health endpoint when API key configuration is missing
def test_health_api_key_not_configured(client):
    with patch.dict(os.environ, {"CREDIT_RISK_API_KEY": ""}):
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "Application is not ready"
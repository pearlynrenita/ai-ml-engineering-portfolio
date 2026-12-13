from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_PATH = PROJECT_ROOT / "models"

# Load original and candidate model artifacts
original = joblib.load(
    MODELS_PATH / "credit_risk_model.joblib"
)

candidate = joblib.load(
    MODELS_PATH / "credit_risk_model_candidate.joblib"
)

# Load the existing test dataset
test_data = pd.read_csv(
    PROJECT_ROOT / "data" / "processed" / "test.csv"
)

X_test = test_data[original["feature_columns"]]

# Generate probabilities from both models
original_probs = original["model"].predict_proba(X_test)[:, 1]
candidate_probs = candidate["model"].predict_proba(X_test)[:, 1]

# Generate classification results
original_preds = (
    original_probs >= original["threshold"]
).astype(int)

candidate_preds = (
    candidate_probs >= candidate["threshold"]
).astype(int)

# Compare model outputs
feature_match = (
    original["feature_columns"] == candidate["feature_columns"]
)

threshold_match = np.isclose(
    original["threshold"],
    candidate["threshold"],
    atol=1e-6,
    rtol=0
)

probability_match = np.allclose(
    original_probs,
    candidate_probs,
    atol=1e-6,
    rtol=0
)

prediction_match = np.array_equal(
    original_preds,
    candidate_preds
)

print("Model equivalence results:")
print(f"Test records: {len(X_test)}")
print(f"Feature columns match: {feature_match}")
print(f"Threshold match: {threshold_match}")
print(f"Probability match: {probability_match}")
print(f"Prediction match: {prediction_match}")

print(
    f"Maximum probability difference: "
    f"{np.max(np.abs(original_probs - candidate_probs)):.10f}"
)

# Fail validation if any comparison fails
assert feature_match, "Feature mismatch"
assert threshold_match, "Threshold mismatch"
assert probability_match, "Probability mismatch"
assert prediction_match, "Prediction mismatch"

print("\nModel equivalence validation PASSED.")
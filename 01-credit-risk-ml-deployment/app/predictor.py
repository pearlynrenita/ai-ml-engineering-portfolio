import pandas as pd
import numpy as np

from app.schemas import CreditRiskRequest, CreditRiskResponse


# Generate credit risk prediction
def predict_credit_risk(
    request_data: CreditRiskRequest,
    model_artifact: dict
) -> CreditRiskResponse:

    # Retrieve model and metadata
    model = model_artifact["model"]
    threshold = model_artifact["threshold"]
    feature_columns = model_artifact["feature_columns"]

    # Convert Pydantic input into a dictionary
    input_data = request_data.model_dump()

    # Convert missing employment length to NumPy NaN
    if input_data["person_emp_length"] is None:
        input_data["person_emp_length"] = np.nan

    # Create DataFrame with the expected feature order
    input_df = pd.DataFrame(
        [input_data],
        columns=feature_columns
    )

    # Generate default probability score
    default_probability = float(
        model.predict_proba(input_df)[0, 1]
    )

    # Apply the optimised classification threshold
    prediction = int(default_probability >= threshold)

    # Return validated prediction response
    return CreditRiskResponse(
        prediction=prediction,
        prediction_label=(
            "Default" if prediction == 1 else "Non-Default"
        ),
        default_probability=default_probability,
        threshold=threshold,
        model_version=model_artifact["model_version"]
    )
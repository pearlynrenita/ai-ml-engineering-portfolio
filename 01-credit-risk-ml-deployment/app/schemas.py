from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator


# Define input schema for loan applications
class CreditRiskRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    person_age: int = Field(ge=18, le=100)

    person_income: float = Field(gt=0)

    person_home_ownership: Literal[
        "RENT", "OWN", "MORTGAGE", "OTHER"
    ]

    person_emp_length: float | None = Field(
        default=None, ge=0, le=60
    )

    loan_intent: Literal[
        "PERSONAL",
        "EDUCATION",
        "MEDICAL",
        "VENTURE",
        "HOMEIMPROVEMENT",
        "DEBTCONSOLIDATION"
    ]

    loan_amnt: float = Field(gt=0)

    loan_percent_income: float = Field(ge=0)

    cb_person_default_on_file: Literal["Y", "N"]

    cb_person_cred_hist_length: int = Field(ge=0)

    # Validate relationships between input fields
    @model_validator(mode="after")
    def validate_consistency(self):

        if (
            self.person_emp_length is not None
            and self.person_emp_length > self.person_age
        ):
            raise ValueError(
                "Employment length cannot exceed age"
            )

        if self.cb_person_cred_hist_length > self.person_age:
            raise ValueError(
                "Credit history length cannot exceed age"
            )

        return self


# Define prediction response schema
class CreditRiskResponse(BaseModel):

    prediction: Literal[0, 1]

    prediction_label: Literal["Default", "Non-Default"]

    default_probability: float = Field(ge=0, le=1)

    threshold: float = Field(ge=0, le=1)

    model_version: str
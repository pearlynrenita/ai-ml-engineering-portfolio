import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    precision_recall_curve
)
from xgboost import XGBClassifier


# 1. Project configuration

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT / "data" / "raw" / "credit_risk_dataset.csv"
)

# Save separately until model comparison is completed
MODEL_PATH = (
    PROJECT_ROOT / "models" / "credit_risk_model_candidate.joblib"
)

RANDOM_STATE = 42
TARGET_COLUMN = "loan_status"

FEATURE_COLUMNS = [
    "person_age",
    "person_income",
    "person_home_ownership",
    "person_emp_length",
    "loan_intent",
    "loan_amnt",
    "loan_percent_income",
    "cb_person_default_on_file",
    "cb_person_cred_hist_length"
]

NUMERICAL_FEATURES = [
    "person_age",
    "person_income",
    "person_emp_length",
    "loan_amnt",
    "loan_percent_income",
    "cb_person_cred_hist_length"
]

CATEGORICAL_FEATURES = [
    "person_home_ownership",
    "loan_intent",
    "cb_person_default_on_file"
]


# 2. Load and clean the dataset

def load_and_clean_data():

    df = pd.read_csv(DATASET_PATH)

    print(f"Original records: {len(df)}")

    # Remove exact duplicate records
    df = df.drop_duplicates().reset_index(drop=True)

    # Identify invalid records
    invalid_age = (
        (df["person_age"] < 18)
        | (df["person_age"] > 100)
    )

    invalid_employment = (
        (df["person_emp_length"] < 0)
        | (df["person_emp_length"] > 60)
    )

    inconsistent_employment = (
        df["person_emp_length"] > df["person_age"]
    )

    invalid_mask = (
        invalid_age
        | invalid_employment
        | inconsistent_employment
    )

    df = df.loc[~invalid_mask].copy()

    print(f"Cleaned records: {len(df)}")

    X = df[FEATURE_COLUMNS].copy()
    y = df[TARGET_COLUMN].copy()

    return X, y


# 3. Create group-aware train, validation and test splits

def split_data(X, y):

    feature_groups = pd.util.hash_pandas_object(
        X,
        index=False
    )

    splitter = StratifiedGroupKFold(
        n_splits=20,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    fold_ids = np.full(len(X), -1, dtype=int)

    for fold_number, (_, fold_indexes) in enumerate(
        splitter.split(X, y, groups=feature_groups)
    ):
        fold_ids[fold_indexes] = fold_number

    train_mask = fold_ids < 14
    val_mask = (fold_ids >= 14) & (fold_ids < 17)
    test_mask = fold_ids >= 17

    X_train = X.loc[train_mask].copy()
    y_train = y.loc[train_mask].copy()

    X_val = X.loc[val_mask].copy()
    y_val = y.loc[val_mask].copy()

    X_test = X.loc[test_mask].copy()
    y_test = y.loc[test_mask].copy()

    print(f"Training records: {len(X_train)}")
    print(f"Validation records: {len(X_val)}")
    print(f"Test records: {len(X_test)}")

    return X_train, X_val, X_test, y_train, y_val, y_test


# 4. Build preprocessing and model pipeline

def build_pipeline():

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        ))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numerical_pipeline, NUMERICAL_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES)
        ],
        remainder="drop"
    )

    # Reuse the previously selected hyperparameters
    classifier = XGBClassifier(
        objective="binary:logistic",
        n_estimators=300,
        max_depth=4,
        learning_rate=0.2,
        subsample=0.9,
        colsample_bytree=0.7,
        min_child_weight=3,
        reg_alpha=1,
        reg_lambda=1,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=1
    )

    return Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])


# 5. Optimize classification threshold using validation data

def optimize_threshold(y_true, probabilities):

    precision, recall, thresholds = precision_recall_curve(
        y_true,
        probabilities
    )

    precision = precision[:-1]
    recall = recall[:-1]

    denominator = precision + recall

    f1_scores = np.divide(
        2 * precision * recall,
        denominator,
        out=np.zeros_like(denominator),
        where=denominator != 0
    )

    best_index = np.argmax(f1_scores)

    return float(thresholds[best_index])


# 6. Calculate model evaluation metrics

def evaluate_model(y_true, probabilities, threshold):

    predictions = (probabilities >= threshold).astype(int)

    return {
        "Accuracy": float(
            accuracy_score(y_true, predictions)
        ),
        "Precision": float(
            precision_score(y_true, predictions, zero_division=0)
        ),
        "Recall": float(
            recall_score(y_true, predictions, zero_division=0)
        ),
        "F1 Score": float(
            f1_score(y_true, predictions, zero_division=0)
        ),
        "ROC-AUC": float(
            roc_auc_score(y_true, probabilities)
        ),
        "Average Precision": float(
            average_precision_score(y_true, probabilities)
        )
    }


# 7. Execute the complete training workflow

def main():

    print("Starting credit risk model training...")

    X, y = load_and_clean_data()

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(X, y)

    # Train the complete pipeline
    model = build_pipeline()

    print("\nTraining Tuned XGBoost model...")

    model.fit(X_train, y_train)

    # Optimize threshold using validation data only
    val_probabilities = model.predict_proba(X_val)[:, 1]

    threshold = optimize_threshold(
        y_val,
        val_probabilities
    )

    validation_metrics = evaluate_model(
        y_val,
        val_probabilities,
        threshold
    )

    # Evaluate the selected model on test data
    test_probabilities = model.predict_proba(X_test)[:, 1]

    test_metrics = evaluate_model(
        y_test,
        test_probabilities,
        threshold
    )

    print(f"\nOptimized threshold: {threshold:.6f}")

    print("\nValidation metrics:")

    for metric, value in validation_metrics.items():
        print(f"{metric}: {value:.4f}")

    print("\nTest metrics:")

    for metric, value in test_metrics.items():
        print(f"{metric}: {value:.4f}")

    # Prepare model artifact for FastAPI
    model_artifact = {
        "model": model,
        "model_name": "Tuned XGBoost",
        "model_version": "1.0.0",
        "threshold": threshold,
        "feature_columns": FEATURE_COLUMNS,
        "target_column": TARGET_COLUMN,
        "validation_metrics": validation_metrics,
        "test_metrics": test_metrics
    }

    # Serialize the candidate model
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model_artifact, MODEL_PATH)

    print(f"\nCandidate model saved: {MODEL_PATH.name}")
    print("Model training completed successfully.")


# Execute only when the script is run directly
if __name__ == "__main__":
    main()
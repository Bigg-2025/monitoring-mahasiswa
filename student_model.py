"""Binary dropout model for the Jaya Jaya Institut submission.

Only completed student records (Dropout/Graduate) are used for training.
Enrolled records are held out and scored as the future-use cohort.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA_PATH = Path(__file__).with_name("student_data.csv")
MODEL_PATH = Path(__file__).with_name("model") / "dropout_pipeline.joblib"
TARGET = "Status"
LABELS = {"Graduate": 0, "Dropout": 1}
DROPOUT_LABEL = 1
OPERATING_THRESHOLD = 0.35
MODEL_FEATURES = [
    "Course", "Application_mode", "Gender", "Age_at_enrollment",
    "Debtor", "Tuition_fees_up_to_date", "Scholarship_holder",
    "Curricular_units_2nd_sem_approved",
]

CATEGORICAL = [
    "Marital_status", "Application_mode", "Application_order", "Course",
    "Daytime_evening_attendance", "Previous_qualification", "Nacionality",
    "Mothers_qualification", "Fathers_qualification", "Mothers_occupation",
    "Fathers_occupation", "Displaced",
    "Educational_special_needs", "Debtor", "Tuition_fees_up_to_date",
    "Gender", "Scholarship_holder", "International",
]


def read_data(path=DATA_PATH):
    """Read the source CSV (semicolon delimited)."""
    return pd.read_csv(path, sep=";")


def split_model_cohorts(df):
    """Return terminal training cohort and separate Enrolled scoring cohort."""
    terminal = df[df[TARGET].isin(LABELS)].copy()
    enrolled = df[df[TARGET].eq("Enrolled")].copy()
    X = terminal.drop(columns=[TARGET])
    y = terminal[TARGET].map(LABELS).astype("int8")
    X_enrolled = enrolled.drop(columns=[TARGET])
    return X, y, X_enrolled, terminal, enrolled


def build_pipeline(features):
    """Create preprocessing and a class-balanced logistic regression pipeline."""
    categorical = [c for c in CATEGORICAL if c in features]
    numeric = [c for c in features if c not in categorical]
    preprocess = ColumnTransformer([
        ("categorical", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical),
        ("numeric", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]), numeric),
    ])
    return Pipeline([
        ("preprocess", preprocess),
        ("classifier", LogisticRegression(
            max_iter=3000, class_weight="balanced", C=0.7, solver="lbfgs",
            random_state=42,
        )),
    ])


def train_and_save(data=None):
    """Train/evaluate on Dropout vs Graduate and save an Enrolled-ready model."""
    df = read_data() if data is None else data.copy()
    X, y, X_enrolled, terminal, enrolled = split_model_cohorts(df)
    features = MODEL_FEATURES.copy()
    categorical_features = [name for name in CATEGORICAL if name in features]
    X = X[features]
    X_enrolled = X_enrolled[features]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y,
    )

    pipeline = build_pipeline(features)
    pipeline.fit(X_train, y_train)
    dropout_index = list(pipeline.named_steps["classifier"].classes_).index(DROPOUT_LABEL)
    probabilities = pipeline.predict_proba(X_test)[:, dropout_index]
    predictions = (probabilities >= OPERATING_THRESHOLD).astype("int8")

    report = classification_report(
        y_test, predictions, labels=[0, 1], target_names=["Graduate", "Dropout"],
        output_dict=True, zero_division=0,
    )
    metrics = {
        "accuracy_at_threshold": accuracy_score(y_test, predictions),
        "macro_f1_at_threshold": f1_score(y_test, predictions, average="macro"),
        "dropout_precision": precision_score(y_test, predictions, zero_division=0),
        "dropout_recall": recall_score(y_test, predictions, zero_division=0),
        "dropout_f1": f1_score(y_test, predictions, zero_division=0),
        "dropout_roc_auc": roc_auc_score(y_test, probabilities),
        "threshold": OPERATING_THRESHOLD,
        "confusion_matrix_labels_graduate_dropout": confusion_matrix(y_test, predictions, labels=[0, 1]).tolist(),
        "classes": [0, 1],
        "target_mapping": LABELS,
        "n_source": int(len(df)),
        "n_terminal": int(len(terminal)),
        "n_enrolled_scoring_only": int(len(enrolled)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "train_dropout_rate": float(y_train.mean()),
        "test_dropout_rate": float(y_test.mean()),
        "report": report,
    }

    enrolled_probabilities = pipeline.predict_proba(X_enrolled)[:, dropout_index]
    bundle = {
        "pipeline": pipeline,
        "features": features,
        "model_features": features,
        "category_values": {name: sorted(X[name].dropna().unique().tolist()) for name in categorical_features if name in X.columns},
        "classes": [0, 1],
        "dropout_index": dropout_index,
        "threshold": OPERATING_THRESHOLD,
        "target_mapping": LABELS,
        "training_statuses": ["Dropout", "Graduate"],
        "scoring_only_status": "Enrolled",
        "source": "Dicoding students_performance / UCI dataset 697",
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)
    split = (X_train, X_test, y_train, y_test, predictions, probabilities,
             X_enrolled, enrolled_probabilities)
    return bundle, metrics, split


if __name__ == "__main__":
    import json

    _, result, _ = train_and_save()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"Model saved: {MODEL_PATH}")


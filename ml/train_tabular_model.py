"""
Lung Cancer Risk Prediction — Tabular Models
  Model 1 (binary)   : Cancer YES/NO  — lung_cancer_survey.csv
  Model 2 (severity)  : Low/Medium/High — cancer_patients_data sets.xlsx
"""

import os
import json
import warnings
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, accuracy_score
import xgboost as xgb

warnings.filterwarnings("ignore")

TABULAR_DIR = Path("../data/tabular")
SAVE_DIR    = Path("saved_models")


# ──────────────────────────────────────────────────────────────────────────────
# Model 1: Binary Cancer Prediction
# ──────────────────────────────────────────────────────────────────────────────
def train_binary_model():
    print("=" * 60)
    print("Model 1: Binary Cancer Prediction  (lung_cancer_survey.csv)")
    print("=" * 60)

    df = pd.read_csv(TABULAR_DIR / "lung_cancer_survey.csv")
    df.columns = df.columns.str.strip()
    print(f"Loaded {len(df)} rows | Columns: {list(df.columns)}")

    # Encode GENDER: M=1, F=0
    df["GENDER"] = (df["GENDER"].str.strip() == "M").astype(int)
    # Encode target
    df["LUNG_CANCER"] = (df["LUNG_CANCER"].str.strip() == "YES").astype(int)

    # All columns except target
    feature_cols = [c for c in df.columns if c != "LUNG_CANCER"]
    print(f"Features ({len(feature_cols)}): {feature_cols}")

    X = df[feature_cols].values.astype(float)
    y = df["LUNG_CANCER"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler  = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="logloss",
        random_state=42,
        verbosity=0,
    )
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

    y_pred = model.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred, target_names=["No Cancer", "Cancer"]))

    cv = cross_val_score(model, scaler.transform(X), y, cv=5, scoring="accuracy")
    print(f"5-Fold CV: {cv.mean():.4f} ± {cv.std():.4f}")

    joblib.dump(model,  SAVE_DIR / "binary_model.pkl")
    joblib.dump(scaler, SAVE_DIR / "binary_scaler.pkl")

    meta = {
        "feature_cols": feature_cols,
        "classes":      ["No Cancer", "Cancer"],
        "accuracy":     float(acc),
        "cv_mean":      float(cv.mean()),
        "cv_std":       float(cv.std()),
    }
    with open(SAVE_DIR / "binary_model_meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    print("Binary model saved.\n")
    return feature_cols


# ──────────────────────────────────────────────────────────────────────────────
# Model 2: Severity Level Prediction
# ──────────────────────────────────────────────────────────────────────────────
def train_severity_model():
    print("=" * 60)
    print("Model 2: Severity Level Prediction  (cancer_patients_data sets.xlsx)")
    print("=" * 60)

    df = pd.read_excel(TABULAR_DIR / "cancer_patients_data sets.xlsx")
    df.columns = df.columns.str.strip()
    print(f"Loaded {len(df)} rows | Columns: {list(df.columns)}")

    # Drop non-feature ID columns
    for col in ["Patient Id", "index", "Unnamed: 0"]:
        if col in df.columns:
            df.drop(columns=[col], inplace=True)

    # Encode Gender if it's a string
    if df["Gender"].dtype == object:
        df["Gender"] = (df["Gender"].str.strip().str.lower() == "male").astype(int)

    # Encode target
    le = LabelEncoder()
    df["Level"] = le.fit_transform(df["Level"].astype(str).str.strip())
    classes = list(le.classes_)
    print(f"Target classes: {classes}")

    feature_cols = [c for c in df.columns if c != "Level"]
    print(f"Features ({len(feature_cols)}): {feature_cols}")

    X = df[feature_cols].values.astype(float)
    y = df["Level"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler  = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="mlogloss",
        random_state=42,
        verbosity=0,
    )
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

    y_pred = model.predict(X_test)
    acc    = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred, target_names=classes))

    # Top feature importances
    fi_dict = dict(zip(feature_cols, model.feature_importances_.tolist()))
    top10   = sorted(fi_dict.items(), key=lambda x: x[1], reverse=True)[:10]
    print("\nTop-10 Important Features:")
    for feat, imp in top10:
        print(f"  {feat:<30} {imp:.4f}")

    joblib.dump(model,  SAVE_DIR / "severity_model.pkl")
    joblib.dump(scaler, SAVE_DIR / "severity_scaler.pkl")
    joblib.dump(le,     SAVE_DIR / "severity_label_encoder.pkl")

    meta = {
        "feature_cols":  feature_cols,
        "classes":       classes,
        "accuracy":      float(acc),
        "top_features":  top10,
    }
    with open(SAVE_DIR / "severity_model_meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    print("Severity model saved.\n")
    return feature_cols, classes


# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    SAVE_DIR.mkdir(exist_ok=True)
    train_binary_model()
    train_severity_model()
    print("All models trained and saved to ml/saved_models/")

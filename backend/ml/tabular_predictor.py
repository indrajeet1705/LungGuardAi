"""Tabular model inference — XGBoost models loaded from saved checkpoints."""

import json
import joblib
import numpy as np
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "ml" / "saved_models"

_binary_model   = None
_binary_scaler  = None
_binary_meta    = None

_sev_model  = None
_sev_scaler = None
_sev_le     = None
_sev_meta   = None


def _load_binary():
    global _binary_model, _binary_scaler, _binary_meta
    if _binary_model is not None:
        return
    p = MODELS_DIR / "binary_model.pkl"
    if not p.exists():
        raise FileNotFoundError(
            f"Binary model not found at {p}. Run ml/train_tabular_model.py first."
        )
    _binary_model  = joblib.load(MODELS_DIR / "binary_model.pkl")
    _binary_scaler = joblib.load(MODELS_DIR / "binary_scaler.pkl")
    with open(MODELS_DIR / "binary_model_meta.json") as f:
        _binary_meta = json.load(f)


def _load_severity():
    global _sev_model, _sev_scaler, _sev_le, _sev_meta
    if _sev_model is not None:
        return
    p = MODELS_DIR / "severity_model.pkl"
    if not p.exists():
        raise FileNotFoundError(
            f"Severity model not found at {p}. Run ml/train_tabular_model.py first."
        )
    _sev_model  = joblib.load(MODELS_DIR / "severity_model.pkl")
    _sev_scaler = joblib.load(MODELS_DIR / "severity_scaler.pkl")
    _sev_le     = joblib.load(MODELS_DIR / "severity_label_encoder.pkl")
    with open(MODELS_DIR / "severity_model_meta.json") as f:
        _sev_meta = json.load(f)


def _build_vector(feature_cols: list, data: dict) -> np.ndarray:
    """Build a feature vector in the exact order saved during training."""
    row = []
    for col in feature_cols:
        # Try exact key, then stripped key
        val = data.get(col, data.get(col.strip(), 0))
        row.append(float(val))
    return np.array([row])


def predict_binary(patient_data: dict) -> dict:
    _load_binary()
    feature_cols = _binary_meta["feature_cols"]
    X = _build_vector(feature_cols, patient_data)
    X_scaled = _binary_scaler.transform(X)

    pred  = int(_binary_model.predict(X_scaled)[0])
    proba = _binary_model.predict_proba(X_scaled)[0]

    return {
        "prediction":           "Cancer" if pred == 1 else "No Cancer",
        "has_cancer":           bool(pred == 1),
        "cancer_probability":   round(float(proba[1]), 4),
        "no_cancer_probability":round(float(proba[0]), 4),
        "confidence":           round(float(max(proba)), 4),
    }


def predict_severity(patient_data: dict) -> dict:
    _load_severity()
    feature_cols = _sev_meta["feature_cols"]
    X = _build_vector(feature_cols, patient_data)
    X_scaled = _sev_scaler.transform(X)

    pred_idx  = int(_sev_model.predict(X_scaled)[0])
    proba     = _sev_model.predict_proba(X_scaled)[0]
    classes   = list(_sev_le.classes_)
    pred_cls  = _sev_le.inverse_transform([pred_idx])[0]

    return {
        "risk_level":       pred_cls,
        "confidence":       round(float(max(proba)), 4),
        "probabilities":    {c: round(float(p), 4) for c, p in zip(classes, proba)},
        "top_risk_factors": _sev_meta.get("top_features", [])[:5],
    }

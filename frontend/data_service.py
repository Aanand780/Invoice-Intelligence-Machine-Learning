"""Cached data loading and model inference adapters wrapping the existing backend."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "data" / "inventory.db"
MODELS_DIR = ROOT_DIR / "models"


def _load_module(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_flag_dp = _load_module(
    "invoice_flagging_dp", ROOT_DIR / "Invoice Flagging" / "data_preprocessing.py"
)
_freight_inf = _load_module(
    "inference_predict_freight", ROOT_DIR / "Inference" / "predict_freight.py"
)
_flag_inf = _load_module(
    "inference_predict_invoice_flag", ROOT_DIR / "Inference" / "predict_invoice_flag.py"
)


@st.cache_data(show_spinner=False)
def load_enriched_invoices() -> pd.DataFrame:
    """Load vendor invoices joined with aggregated purchase metrics and official risk labels."""
    query = """
    WITH purchase_agg AS (
        SELECT
            p.PONumber,
            COUNT(DISTINCT p.Brand) AS total_brands,
            SUM(p.Quantity) AS total_item_quantity,
            SUM(p.Dollars) AS total_item_dollars,
            AVG(julianday(p.ReceivingDate) - julianday(p.PODate)) AS avg_receiving_delay
        FROM purchases p
        GROUP BY p.PONumber
    )
    SELECT
        vi.PONumber,
        vi.VendorNumber,
        TRIM(vi.VendorName) AS VendorName,
        vi.InvoiceDate,
        vi.PODate,
        vi.PayDate,
        vi.Quantity AS invoice_quantity,
        vi.Dollars AS invoice_dollars,
        vi.Freight,
        vi.Approval,
        julianday(vi.InvoiceDate) - julianday(vi.PODate) AS days_po_to_invoice,
        julianday(vi.PayDate) - julianday(vi.InvoiceDate) AS days_to_pay,
        pa.total_brands,
        pa.total_item_quantity,
        pa.total_item_dollars,
        pa.avg_receiving_delay
    FROM vendor_invoice vi
    LEFT JOIN purchase_agg pa
        ON vi.PONumber = pa.PONumber
    ORDER BY vi.InvoiceDate DESC, vi.PONumber DESC
    """
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    df = _flag_dp.apply_labels(df)
    df["InvoiceDate_dt"] = pd.to_datetime(df["InvoiceDate"])
    df["dollar_diff_pct"] = (
        (df["invoice_dollars"] - df["total_item_dollars"]).abs()
        / df["total_item_dollars"].replace(0, pd.NA)
    ).fillna(0.0)
    df["freight_pct"] = (
        df["Freight"] / df["invoice_dollars"].replace(0, pd.NA)
    ).fillna(0.0)
    return df


@st.cache_resource(show_spinner=False)
def load_freight_model_info() -> dict:
    """Load the saved freight model parameters and benchmark comparison JSON."""
    model = joblib.load(MODELS_DIR / "predict_freight_model.pkl")
    results_path = MODELS_DIR / "model_results.json"
    benchmarks = json.loads(results_path.read_text(encoding="utf-8")) if results_path.exists() else []
    features = (
        list(model.feature_names_in_)
        if hasattr(model, "feature_names_in_")
        else ["Dollars", "Quantity"]
    )
    coefficients = (
        {feat: float(coef) for feat, coef in zip(features, model.coef_)}
        if hasattr(model, "coef_")
        else {}
    )
    return {
        "model": model,
        "model_type": type(model).__name__,
        "features": features,
        "coefficients": coefficients,
        "intercept": float(model.intercept_) if hasattr(model, "intercept_") else None,
        "benchmarks": benchmarks,
    }


@st.cache_data(show_spinner=False)
def load_flag_model_evaluation() -> dict:
    """Compute held-out test metrics and feature importances for the saved invoice classifier."""
    df = load_enriched_invoices()
    features = list(_flag_inf.FEATURE_COLS)
    target = "flag_invoice"

    _, X_test, _, y_test = _flag_dp.split_data(df, features, target)
    scaler = joblib.load(MODELS_DIR / "scaler.pkl")
    model = joblib.load(MODELS_DIR / "predict_flag_invoice.pkl")

    X_test_scaled = scaler.transform(X_test)
    preds = model.predict(X_test_scaled)

    importance_df = (
        pd.DataFrame(
            {
                "feature": features,
                "importance": model.feature_importances_,
            }
        )
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "model_type": type(model).__name__,
        "params": {
            "n_estimators": model.n_estimators,
            "max_depth": model.max_depth,
            "random_state": model.random_state,
        },
        "test_size": len(y_test),
        "accuracy": float(accuracy_score(y_test, preds)),
        "precision": float(precision_score(y_test, preds, zero_division=0)),
        "recall": float(recall_score(y_test, preds, zero_division=0)),
        "f1": float(f1_score(y_test, preds, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
        "feature_importances": importance_df,
        "features": features,
    }


def run_freight_prediction(input_data: dict | pd.DataFrame) -> pd.DataFrame:
    """Delegate freight prediction to Inference/predict_freight.py."""
    return _freight_inf.predict_freight_cost(input_data)


def run_invoice_flag_prediction(input_data: dict | pd.DataFrame) -> pd.DataFrame:
    """Delegate invoice risk scoring to Inference/predict_invoice_flag.py."""
    return _flag_inf.predict_invoice_flag(input_data)


def get_flag_feature_cols() -> list[str]:
    """Return the exact feature column order expected by the invoice flag classifier."""
    return list(_flag_inf.FEATURE_COLS)

from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "predict_flag_invoice.pkl"
SCALER_PATH = BASE_DIR / "models" / "scaler.pkl"

FEATURE_COLS = [
    "invoice_dollars",
    "Freight",
    "total_item_quantity",
    "total_item_dollars",
    "days_po_to_invoice",
    "days_to_pay",
    "avg_receiving_delay",
]


def predict_invoice_flag(input_data: dict | pd.DataFrame) -> pd.DataFrame:
    """Predict whether vendor invoices should be flagged for manual review."""
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    df = pd.DataFrame(input_data).copy()
    missing_cols = [col for col in FEATURE_COLS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required feature columns: {missing_cols}")

    X_scaled = scaler.transform(df[FEATURE_COLS])
    df["Predicted_Flag"] = model.predict(X_scaled).astype(int)
    df["Flag_Probability"] = model.predict_proba(X_scaled)[:, 1].round(4)

    return df


if __name__ == "__main__":
    sample_data = {
        "invoice_dollars": [24050.0, 35000.0],
        "Freight": [125.0, 180.0],
        "total_item_quantity": [500, 500],
        "total_item_dollars": [24000.0, 20000.0],
        "days_po_to_invoice": [12, 15],
        "days_to_pay": [30, 45],
        "avg_receiving_delay": [7.5, 9.0],
    }

    results = predict_invoice_flag(sample_data)
    print("\n--- Invoice Flag Predictions ---")
    print(
        results[
            [
                "invoice_dollars",
                "total_item_dollars",
                "Predicted_Flag",
                "Flag_Probability",
            ]
        ]
    )

from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "predict_freight_model.pkl"
FEATURE_COLS = ["Dollars", "Quantity"]


def predict_freight_cost(input_data: dict | pd.DataFrame) -> pd.DataFrame:
    """Predict invoice freight cost from invoice dollar amount and item quantity."""
    model = joblib.load(MODEL_PATH)
    df = pd.DataFrame(input_data).copy()

    # Accept common alias column names when provided.
    if "Dollars" not in df.columns and "invoice_dollars" in df.columns:
        df["Dollars"] = df["invoice_dollars"]
    if "Quantity" not in df.columns:
        if "invoice_quantity" in df.columns:
            df["Quantity"] = df["invoice_quantity"]
        elif "total_item_quantity" in df.columns:
            df["Quantity"] = df["total_item_quantity"]

    missing_cols = [col for col in FEATURE_COLS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required feature columns: {missing_cols}")

    df["Predicted_Freight_Amt"] = model.predict(df[FEATURE_COLS]).round(2)
    return df


if __name__ == "__main__":
    sample_data = {
        "Dollars": [25000, 500],
        "Quantity": [200, 10],
    }

    results = predict_freight_cost(sample_data)
    print("\n--- Freight Cost Predictions ---")
    print(results[["Dollars", "Quantity", "Predicted_Freight_Amt"]])

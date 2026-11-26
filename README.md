# Invoice Intelligence Machine Learning

Machine learning pipelines for vendor invoice analytics using SQLite procurement data (`data/inventory.db`):

1. **Freight Cost Prediction** (`freight_cost_predict/`): Regresses `Freight` from invoice `Dollars` and `Quantity` using `LinearRegression` (selected over Decision Tree and Random Forest by lowest MAE).
2. **Invoice Risk Flagging** (`Invoice Flagging/`): Classifies whether a vendor invoice should be flagged for manual review (`flag_invoice`) using a tuned `RandomForestClassifier` with `StandardScaler`.

## Project Structure

- `app.py` & `frontend/` — LedgerFlow India Streamlit SaaS web application (`Overview`, `Freight Estimator`, `Risk Screening`, `Model Insights`) with INR (`₹` Lakhs/Crores), `DD-MM-YYYY` dates, GSTIN/GST split, e-Way Bill (`>= ₹50,000`), and MSME 43B(h) (`45-day`) UI diagnostics
- `data/inventory.db` — SQLite database (`vendor_invoice`, `purchases`, `purchase_prices`, `begin_inventory`, `end_inventory`)
- `freight_cost_predict/` — Freight cost preprocessing, model evaluation, and training (`train.py`)
- `Invoice Flagging/` — Invoice risk preprocessing, model evaluation, and training (`train.py`)
- `Inference/` — Inference scripts (`predict_freight.py`, `predict_invoice_flag.py`)
- `models/` — Saved models (`predict_freight_model.pkl`, `predict_flag_invoice.pkl`, `scaler.pkl`, `model_results.json`)
- `notebooks/` — Exploratory analysis and prototyping notebooks

## Setup

```bash
pip install -r requirements.txt
```

## Training

Run either training pipeline from the repository root:

```bash
python freight_cost_predict/train.py
python "Invoice Flagging/train.py"
```

## Web Application (Streamlit)

```bash
streamlit run app.py
```

## Inference (CLI)

```bash
python Inference/predict_freight.py
python Inference/predict_invoice_flag.py
```

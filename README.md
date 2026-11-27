# Invoice Intelligence

Invoice Intelligence is a small tool that helps a team look at vendor bills. It can estimate freight cost and point out bills that may need a closer look.

Think of it like a helpful desk assistant: it checks the numbers and raises its hand when something looks unusual. A person should still make the final decision.

## Problem statement

Businesses receive many invoices. Checking every number by hand takes time, and unusual bills can be easy to miss.

This project uses past invoice and purchase data to help answer two questions:

1. **How much freight might this invoice have?**
2. **Does this invoice match simple warning rules, so a person should review it?**

## Key features

- A web dashboard with an overview of invoices.
- A freight estimator for one invoice or a CSV file of invoices.
- An invoice risk screen for past invoices or a CSV file.
- A model insights page with model scores and feature importance.
- CSV downloads for prediction results.
- INR, GST, e-Way Bill, and MSME payment timing information in the dashboard.

## System architecture

The flow diagram below shows how information moves through the project.

```mermaid
flowchart TD
    DB[(SQLite database<br/>Invoices and purchases)] --> Prep[Prepare and combine data]
    Prep --> FreightTrain[Train and compare freight models]
    Prep --> RiskRules[Create invoice labels with risk rules]
    RiskRules --> RiskTrain[Train invoice risk model]
    FreightTrain --> FreightSaved[(Saved freight model)]
    RiskTrain --> RiskSaved[(Saved risk model and scaler)]
    FreightSaved --> FreightPredict[Freight prediction]
    RiskSaved --> RiskPredict[Invoice risk prediction]
    User[Person enters details or uploads a CSV] --> FreightPredict
    User --> RiskPredict
    FreightPredict --> App[Streamlit dashboard]
    RiskPredict --> App
    DB --> App
    App --> Results[Estimates, review flags, charts, and CSV results]
    Results --> Reviewer[Person reviews the results]
```

There are two main paths:

- **Freight:** invoice value and item quantity go into a regression model. It returns an estimated freight amount.
- **Risk:** invoice, purchase, and date information become model features. Simple rules create the training label, and a classifier predicts whether those rules may flag an invoice.

## How invoice risk is labelled

The training code gives an invoice the label **Flagged (1)** if at least one of these checks is true:

- Invoice value differs from the total purchase value by more than **20%**.
- Average time to receive the goods is more than **30 days**.
- Freight is more than **20%** of the invoice value.
- Payment took more than **90 days** after the invoice date.

If none of these checks are true, the label is **Normal (0)**. The Random Forest model learns these labels from past rows. This means the model is learning to find invoices that match these rules. A flag is a reason to review a bill, not proof that anything wrong happened.

## Feature engineering

Feature engineering means turning the raw tables into useful numbers for the models. The project:

- Groups purchase rows by purchase order (PO).
- Adds up item quantity and item value for each PO.
- Counts different brands in each PO.
- Finds the average number of days from PO date to receiving date.
- Calculates days from PO to invoice and invoice to payment.
- Uses invoice value, freight, item quantity, and item value as model inputs.
- Scales the risk model's input numbers with `StandardScaler`.

The freight model uses two inputs: `Dollars` (invoice value) and `Quantity`. The risk model uses seven inputs, listed in `Inference/predict_invoice_flag.py`.

## Model performance

The scores below come from the saved project results and the dashboard's 20% test split. They describe these data and this split; scores on new invoices may be different.

### Freight estimate

The project compared three models and saved the one with the lowest MAE:

| Model | MAE | RMSE | R-squared | What it means |
|---|---:|---:|---:|---|
| Linear Regression (selected) | 24.46 | 124.43 | 97.00% | Its average prediction miss was the smallest. |
| Decision Tree | 33.37 | 150.60 | 95.61% | Its average miss was larger than Linear Regression's. |
| Random Forest | 27.02 | 130.82 | 96.69% | Its average miss was larger than Linear Regression's. |

| Score | Simple meaning |
|---|---|
| MAE | The average size of the prediction miss, in the same units as `Freight` in the data. Smaller is better. |
| RMSE | A score that gives extra weight to big misses. Smaller is better. |
| R-squared | A score for how closely estimates follow the test data. Closer to 100% is better. |

### Invoice risk screen

The saved Random Forest classifier was evaluated on **1,109 held-out invoices**:

| Score or result | Value | Simple meaning |
|---|---:|---|
| Accuracy | 99.46% | It matched the rule labels for about 99 out of every 100 test invoices. |
| Precision for flagged invoices | 99.60% | Almost all invoices it flagged were also flagged by the rules. |
| Recall for flagged invoices | 98.04% | It found 250 of the 255 invoices flagged by the rules. |
| F1 score | 0.988 | One score that combines precision and recall; closer to 1 is better. |
| Missed rule-flagged invoices | 5 | The rules flagged these, but the model did not. |
| Extra model flags | 1 | The model flagged this, but the rules called it normal. |
| Important note | These scores compare the model with the project's own rule labels. They do not measure confirmed fraud detection. A flag is a reason for a person to review an invoice. |
## Project structure

```text
.
├── app.py                         # Starts the Streamlit dashboard
├── data/
│   └── inventory.db               # SQLite invoices and purchase data
├── frontend/                      # Dashboard pages and display helpers
├── freight_cost_predict/          # Freight data prep, training, evaluation
├── Invoice Flagging/              # Risk data prep, training, evaluation
├── Inference/                     # Functions and demo scripts for predictions
├── models/
│   ├── predict_freight_model.pkl  # Saved freight model
│   ├── predict_flag_invoice.pkl   # Saved risk model
│   ├── scaler.pkl                 # Saved risk input scaler
│   └── model_results.json         # Freight model comparison scores
├── notebooks/                     # Exploration notebooks
├── requirements.txt               # Python packages
└── README.md
```

## Tech stack

| Tool | What it does in this project |
|---|---|
| Python | Runs the data work and machine learning code. |
| pandas and NumPy | Work with tables and numbers. |
| scikit-learn | Trains, scales, and scores the models. |
| SQLite | Stores invoice and purchase data. |
| Streamlit | Builds the web dashboard. |
| Plotly | Draws charts. |
| Joblib | Saves and loads trained models. |
## Installation

You need Python 3.10 or newer. Open a terminal in the project folder, then create an environment and install the packages.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The app expects `data/inventory.db` and the saved files in `models/` to be present in the project folder.

## Run locally

From the project folder, start the dashboard:

```bash
streamlit run app.py
```

Streamlit will print a local web address in the terminal. Open that address in your browser. Use the menu to open Overview, Freight Estimator, Risk Screening, or Model Insights.

You can also run the small prediction examples from the terminal:

```bash
python Inference/predict_freight.py
python Inference/predict_invoice_flag.py
```

The freight CSV screen expects `Dollars` and `Quantity` columns. The risk CSV screen expects these seven columns, with the exact spelling shown here:

```text
invoice_dollars, Freight, total_item_quantity, total_item_dollars,
days_po_to_invoice, days_to_pay, avg_receiving_delay
```

Both screens let you download a sample CSV from the dashboard.

## Retrain the models

Put the updated invoice and purchase data in `data/inventory.db`. Then, from the project folder, run:

```bash
python freight_cost_predict/train.py
python "Invoice Flagging/train.py"
```

The freight script compares three models and updates `models/predict_freight_model.pkl` and `models/model_results.json`. The risk script rebuilds the rule labels, searches for a good Random Forest setup, and updates `models/predict_flag_invoice.pkl` and `models/scaler.pkl`.

Restart the dashboard after training so it loads the new model files. Keep the database columns and feature meanings the same when updating the data.

## Business impact

This project can help a finance or buying team:

- Spend less time estimating freight by hand.
- Find invoices that deserve an extra look sooner.
- Review many invoices together with a CSV upload.
- See why a bill may have been flagged by looking at the rule checks.

The project does not approve, reject, or pay invoices for a business. A person checks the results and decides what to do.

"""Model Insights view: benchmark metrics, confusion matrix, and feature importance."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components import (
    badge_html,
    plotly_layout_defaults,
    render_header,
    render_html_table,
    render_metric_strip,
    render_notice,
    render_section_heading,
)
from frontend.data_service import load_flag_model_evaluation, load_freight_model_info
from frontend.formatting import format_inr
from frontend.theme import COLORS


def render_model_insights() -> None:
    """Render technical evaluation metrics for both production ML pipelines."""
    render_header(
        eyebrow="Model Governance",
        title="Model Insights & Benchmarks",
        description="Inspect held-out validation metrics, model selection results, and feature attribution across both pipelines.",
    )

    freight_info = load_freight_model_info()
    flag_eval = load_flag_model_evaluation()
    benchmarks = freight_info.get("benchmarks", [])
    best_freight = min(benchmarks, key=lambda x: x["mae"]) if benchmarks else None
    freight_name = best_freight["model_name"] if best_freight else "Linear Regression"
    freight_sub = (
        f"MAE {format_inr(best_freight['mae'])} · R² {best_freight['r2']:.2f}% · {', '.join(freight_info['features'])}"
        if best_freight
        else f"Features: {', '.join(freight_info['features'])}"
    )

    render_metric_strip(
        [
            {
                "label": "Freight Production Model",
                "value": freight_name,
                "sub": freight_sub,
            },
            {
                "label": "Flagging Production Model",
                "value": flag_eval["model_type"],
                "sub": f"{flag_eval['params']['n_estimators']} trees · {len(flag_eval['features'])} features",
            },
            {
                "label": "Flagging F1 / Precision",
                "value": f"{flag_eval['f1']:.3f}",
                "sub": f"Precision {flag_eval['precision'] * 100:.1f}% · Recall {flag_eval['recall'] * 100:.1f}%",
            },
            {
                "label": "Flagging Test Accuracy",
                "value": f"{flag_eval['accuracy'] * 100:.2f}%",
                "sub": f"Evaluated on {flag_eval['test_size']:,} stratified rows",
            },
        ]
    )

    render_notice(
        "India localization applies INR (₹), DD-MM-YYYY dates, GST, e-Way Bill (₹50,000), and MSME 43B(h) (45-day) checks at the UI layer while preserving existing trained model weights and inventory.db.",
        tone="info",
    )

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        render_section_heading("Freight Model Selection", "Evaluated on 20% test split (models/model_results.json)")
        if benchmarks:
            b_df = pd.DataFrame(benchmarks)
            fig_bench = go.Figure()
            fig_bench.add_trace(
                go.Bar(
                    x=b_df["model_name"],
                    y=b_df["mae"],
                    name="MAE (₹)",
                    marker_color=COLORS["primary"],
                    hovertemplate="%{x}<br>MAE: ₹%{y:.2f}<extra></extra>",
                )
            )
            fig_bench.add_trace(
                go.Bar(
                    x=b_df["model_name"],
                    y=b_df["rmse"],
                    name="RMSE (₹)",
                    marker_color="#CBD5E1",
                    hovertemplate="%{x}<br>RMSE: ₹%{y:.2f}<extra></extra>",
                )
            )
            fig_bench.update_layout(
                **plotly_layout_defaults(),
                height=260,
                barmode="group",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                xaxis=dict(showgrid=False),
                yaxis=dict(title="Error (₹ INR)", gridcolor="#F3F4F6", zeroline=False),
            )
            st.plotly_chart(fig_bench, width="stretch", config={"displayModeBar": False})

            b_cols = [
                {"key": "name", "label": "Candidate Model"},
                {"key": "mae", "label": "MAE (INR)", "align": "right"},
                {"key": "rmse", "label": "RMSE (INR)", "align": "right"},
                {"key": "r2", "label": "R²", "align": "right"},
                {"key": "status", "label": "Selection", "raw_html": True},
            ]
            best_name = min(benchmarks, key=lambda x: x["mae"])["model_name"]
            b_rows = [
                {
                    "name": item["model_name"],
                    "mae": format_inr(item["mae"]),
                    "rmse": format_inr(item["rmse"]),
                    "r2": f"{item['r2']:.2f}%",
                    "status": badge_html("Selected", "primary")
                    if item["model_name"] == best_name
                    else badge_html("Evaluated", "neutral"),
                }
                for item in benchmarks
            ]
            render_html_table(b_cols, b_rows)

    with col_right:
        render_section_heading("Classifier Feature Importance", "Gini importance from predict_flag_invoice.pkl")
        imp_df = flag_eval["feature_importances"].iloc[::-1]
        fig_imp = go.Figure(
            go.Bar(
                y=imp_df["feature"],
                x=imp_df["importance"] * 100,
                orientation="h",
                marker_color=COLORS["primary"],
                hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
            )
        )
        fig_imp.update_layout(
            **plotly_layout_defaults(),
            height=260,
            xaxis=dict(title="Relative Importance (%)", gridcolor="#F3F4F6", zeroline=False),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig_imp, width="stretch", config={"displayModeBar": False})

        render_section_heading("Test-Set Confusion Matrix", f"Stratified 20% holdout ({flag_eval['test_size']:,} rows)")
        cm = flag_eval["confusion_matrix"]
        cm_cols = [
            {"key": "actual", "label": "Actual Class"},
            {"key": "pred_0", "label": "Predicted Normal (0)", "align": "right"},
            {"key": "pred_1", "label": "Predicted Flagged (1)", "align": "right"},
        ]
        cm_rows = [
            {"actual": "Actual Normal (0)", "pred_0": f"{cm[0][0]:,}", "pred_1": f"{cm[0][1]:,}"},
            {"actual": "Actual Flagged (1)", "pred_0": f"{cm[1][0]:,}", "pred_1": f"{cm[1][1]:,}"},
        ]
        render_html_table(cm_cols, cm_rows)

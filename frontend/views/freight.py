"""Freight Estimator view: INR freight prediction by Dollars & Quantity, e-Way Bill & GST."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components import (
    badge_html,
    plotly_layout_defaults,
    render_header,
    render_html_table,
    render_notice,
    render_section_heading,
)
from frontend.data_service import (
    load_enriched_invoices,
    load_freight_model_info,
    run_freight_prediction,
)
from frontend.formatting import EWAY_BILL_THRESHOLD_INR, compute_gst_breakdown, format_inr
from frontend.theme import COLORS


def render_freight_estimator() -> None:
    """Render the India-localized Freight Cost Estimator page."""
    render_header(
        eyebrow="Cost Modeling · India",
        title="Freight Cost Estimator",
        description="Estimate vendor freight charges in INR using invoice value and quantity, check e-Way Bill rules (>= ₹50,000), and preview GTA GST.",
    )

    df_hist = load_enriched_invoices()
    model_info = load_freight_model_info()

    tab_single, tab_batch = st.tabs(["Single Estimate", "Batch CSV Estimate"])

    with tab_single:
        col_input, col_output = st.columns([1, 1.3], gap="large")

        with col_input:
            with st.container(border=True):
                render_section_heading("Consignment Parameters", "Enter invoice value and unit quantity or load a PO")

                po_options = ["Custom amount"] + [
                    f"PO-{int(r['PONumber'])} · {str(r['VendorName'])[:20]} ({format_inr(r['invoice_dollars'], compact=True)} · {int(r['invoice_quantity']):,} u)"
                    for _, r in df_hist.head(60).iterrows()
                ]
                chosen_po = st.selectbox("Reference purchase order (optional)", po_options, key="fr_ref_po")

                default_amount = 18500.0
                default_qty = 150
                actual_freight = None
                if chosen_po != "Custom amount":
                    po_num = int(chosen_po.split(" · ")[0].replace("PO-", ""))
                    matched = df_hist[df_hist["PONumber"] == po_num].iloc[0]
                    default_amount = float(matched["invoice_dollars"])
                    default_qty = int(matched["invoice_quantity"])
                    actual_freight = float(matched["Freight"])

                p1, p2, p3 = st.columns(3, gap="small")
                if p1.button("₹2,500 · 25u", type="tertiary", key="fr_p1", width="stretch"):
                    st.session_state["fr_dollars_val"] = 2500.0
                    st.session_state["fr_qty_val"] = 25
                if p2.button("₹18,500 · 150u", type="tertiary", key="fr_p2", width="stretch"):
                    st.session_state["fr_dollars_val"] = 18500.0
                    st.session_state["fr_qty_val"] = 150
                if p3.button("₹1,25,000 · 1k u", type="tertiary", key="fr_p3", width="stretch"):
                    st.session_state["fr_dollars_val"] = 125000.0
                    st.session_state["fr_qty_val"] = 1000

                v1, v2 = st.columns(2, gap="small")
                amount_input = v1.number_input(
                    "Taxable value (₹ INR)",
                    min_value=0.0,
                    max_value=5_000_000.0,
                    value=float(st.session_state.pop("fr_dollars_val", default_amount)),
                    step=500.0,
                    format="%.2f",
                    key="fr_dollars_input",
                )
                qty_input = v2.number_input(
                    "Item quantity (units)",
                    min_value=1,
                    max_value=1_000_000,
                    value=int(st.session_state.pop("fr_qty_val", default_qty)),
                    step=10,
                    key="fr_qty_input",
                )

                g1, g2 = st.columns(2, gap="small")
                gta_rate = g1.selectbox(
                    "GTA GST rate",
                    [0.0, 5.0, 12.0],
                    index=1,
                    format_func=lambda r: f"{int(r)}% GST",
                    key="fr_gta_rate",
                )
                supply_type = g2.selectbox(
                    "Supply type",
                    ["Intra-state (CGST + SGST)", "Inter-state (IGST)"],
                    key="fr_supply_type",
                )

                b1, b2 = st.columns([2, 1], gap="small")
                run_clicked = b1.button("Estimate Freight", type="primary", key="fr_submit", width="stretch")
                reset_clicked = b2.button("Reset", type="secondary", key="fr_reset", width="stretch")
                if reset_clicked:
                    st.session_state["fr_dollars_val"] = 18500.0
                    st.session_state["fr_qty_val"] = 150
                    st.rerun()

        with col_output:
            pred_df = run_freight_prediction({"Dollars": [amount_input], "Quantity": [qty_input]})
            predicted_freight = float(pred_df["Predicted_Freight_Amt"].iloc[0])
            eff_rate = (predicted_freight / amount_input * 100) if amount_input > 0 else 0.0
            freight_per_unit = predicted_freight / qty_input if qty_input > 0 else 0.0
            gst_split = compute_gst_breakdown(predicted_freight, gta_rate, supply_type)
            eway_required = amount_input >= EWAY_BILL_THRESHOLD_INR

            with st.container(border=True):
                render_section_heading(
                    "Estimated Freight & GST Summary",
                    f"{model_info['model_type']} (Dollars + Quantity)",
                )

                badge_col1, badge_col2 = st.columns([1.2, 1])
                with badge_col1:
                    eway_badge = (
                        badge_html("e-Way Bill Mandatory (>= ₹50,000)", "primary")
                        if eway_required
                        else badge_html("e-Way Bill Exempt (< ₹50,000)", "neutral")
                    )
                    st.markdown(eway_badge, unsafe_allow_html=True)
                with badge_col2:
                    st.caption(f"GTA Total: {format_inr(gst_split['gross_total'])} incl. {int(gta_rate)}% GST")

                st.write("")
                m1, m2, m3 = st.columns(3)
                m1.metric("Base Freight", format_inr(predicted_freight))
                m2.metric("Freight Incl. GST", format_inr(gst_split["gross_total"]))
                m3.metric("Unit & Rate", f"{format_inr(freight_per_unit)}/u · {eff_rate:.2f}%")

                if actual_freight is not None:
                    diff = actual_freight - predicted_freight
                    diff_note = (
                        f"Actual billed freight on this PO was {format_inr(actual_freight)} "
                        f"({diff:+,.2f} INR vs. model estimate)."
                    )
                    tone = "warning" if abs(diff) > max(25.0, predicted_freight * 0.2) else "success"
                    render_notice(diff_note, tone=tone)
                elif run_clicked:
                    tax_detail = (
                        f"CGST {format_inr(gst_split['cgst'])} + SGST {format_inr(gst_split['sgst'])}"
                        if supply_type.startswith("Intra")
                        else f"IGST {format_inr(gst_split['igst'])}"
                    )
                    coeffs = model_info["coefficients"]
                    if coeffs and model_info["intercept"] is not None:
                        formula_text = (
                            f"Formula: ₹{model_info['intercept']:.2f} "
                            f"+ {coeffs.get('Dollars', 0):.6f}×Dollars "
                            f"{coeffs.get('Quantity', 0):+.6f}×Quantity."
                        )
                    else:
                        formula_text = f"Scored with {model_info['model_type']}."
                    render_notice(
                        f"Estimated {format_inr(predicted_freight)} ({tax_detail}). {formula_text}",
                        tone="info",
                    )

                sample_hist = df_hist[df_hist["Freight"] <= df_hist["Freight"].quantile(0.98)]
                fig = go.Figure()
                fig.add_trace(
                    go.Histogram(
                        x=sample_hist["Freight"],
                        nbinsx=35,
                        marker_color="#DBE4FF",
                        name="Historical Invoices",
                        hovertemplate="Freight: ₹%{x:,.0f}<br>Count: %{y}<extra></extra>",
                    )
                )
                fig.add_vline(
                    x=predicted_freight,
                    line_width=2,
                    line_color=COLORS["primary"],
                    annotation_text=f"Estimate: {format_inr(predicted_freight)}",
                    annotation_position="top right",
                    annotation_font_color=COLORS["primary"],
                )
                if actual_freight is not None:
                    fig.add_vline(
                        x=actual_freight,
                        line_width=2,
                        line_dash="dot",
                        line_color="#D97706",
                        annotation_text=f"Actual: {format_inr(actual_freight)}",
                        annotation_position="top left",
                        annotation_font_color="#B45309",
                    )
                fig.update_layout(
                    **plotly_layout_defaults(),
                    height=230,
                    showlegend=False,
                    xaxis=dict(title="Freight (₹ INR)", gridcolor="#F3F4F6", zeroline=False),
                    yaxis=dict(title="Invoices", gridcolor="#F3F4F6", zeroline=False),
                )
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with tab_batch:
        render_section_heading(
            "Batch Freight Prediction",
            "Upload a CSV containing Dollars and Quantity columns (or invoice_dollars / invoice_quantity)",
        )

        sample_csv = (
            df_hist[["PONumber", "VendorName", "invoice_dollars", "invoice_quantity"]]
            .rename(columns={"invoice_dollars": "Dollars", "invoice_quantity": "Quantity"})
            .head(15)
            .to_csv(index=False)
            .encode("utf-8")
        )
        c_up, c_tmpl = st.columns([3, 1], gap="small")
        with c_up:
            uploaded = st.file_uploader("Upload invoice CSV", type=["csv"], key="fr_batch_csv")
        with c_tmpl:
            st.write("")
            st.write("")
            st.download_button(
                "Download Sample CSV",
                data=sample_csv,
                file_name="freight_sample_input.csv",
                mime="text/csv",
                key="fr_dl_sample",
                width="stretch",
            )

        if uploaded is None:
            render_notice(
                "Upload a CSV file with Dollars and Quantity columns or download the sample CSV above.",
                tone="info",
            )
        else:
            try:
                batch_df = pd.read_csv(uploaded)
                with st.spinner("Running freight predictions..."):
                    scored = run_freight_prediction(batch_df)
                scored["EWay_Bill_Required"] = scored["Dollars"] >= EWAY_BILL_THRESHOLD_INR
                render_notice(
                    f"Estimated freight charges for {len(scored):,} rows ({int(scored['EWay_Bill_Required'].sum()):,} require e-Way Bill >= ₹50,000).",
                    tone="success",
                )
                preview_cols = [
                    {
                        "key": col,
                        "label": col,
                        "align": "right" if pd.api.types.is_numeric_dtype(scored[col]) else "left",
                    }
                    for col in scored.columns[:6]
                ]
                preview_rows = [
                    {
                        c["key"]: (
                            format_inr(row[c["key"]])
                            if c["key"] in {"Dollars", "invoice_dollars", "Predicted_Freight_Amt"}
                            else (f"{row[c['key']]:,.0f}" if c["key"] == "Quantity" else (f"{row[c['key']]:,.2f}" if isinstance(row[c["key"]], float) else str(row[c["key"]])))
                        )
                        for c in preview_cols
                    }
                    for _, row in scored.head(25).iterrows()
                ]
                render_html_table(preview_cols, preview_rows)
                st.write("")
                st.download_button(
                    "Export Predictions CSV",
                    data=scored.to_csv(index=False).encode("utf-8"),
                    file_name="freight_predictions_india.csv",
                    mime="text/csv",
                    type="primary",
                    key="fr_dl_out",
                )
            except Exception as exc:
                render_notice(f"Could not score uploaded CSV: {exc}", tone="error")

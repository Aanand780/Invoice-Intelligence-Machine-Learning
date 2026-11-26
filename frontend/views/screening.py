"""Risk Screening view: INR invoice scoring with GST, e-Way Bill, and MSME 43B(h) diagnostics."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from frontend.components import (
    badge_html,
    render_header,
    render_html_table,
    render_notice,
    render_section_heading,
)
from frontend.data_service import (
    get_flag_feature_cols,
    load_enriched_invoices,
    run_invoice_flag_prediction,
)
from frontend.formatting import (
    EWAY_BILL_THRESHOLD_INR,
    MSME_PAYMENT_LIMIT_DAYS,
    compute_gst_breakdown,
    format_inr,
    validate_gstin,
)


def _load_po_defaults(df_hist: pd.DataFrame, po_label: str) -> dict[str, float]:
    if po_label == "Custom manual entry":
        return {
            "invoice_dollars": 54500.0,
            "Freight": 280.0,
            "total_item_quantity": 500.0,
            "total_item_dollars": 54000.0,
            "days_po_to_invoice": 12.0,
            "days_to_pay": 30.0,
            "avg_receiving_delay": 7.5,
        }
    po_num = int(po_label.split(" · ")[0].replace("PO-", ""))
    row = df_hist[df_hist["PONumber"] == po_num].iloc[0]
    return {
        "invoice_dollars": float(row["invoice_dollars"]),
        "Freight": float(row["Freight"]),
        "total_item_quantity": float(row["total_item_quantity"]),
        "total_item_dollars": float(row["total_item_dollars"]),
        "days_po_to_invoice": float(row["days_po_to_invoice"]),
        "days_to_pay": float(row["days_to_pay"]),
        "avg_receiving_delay": float(row["avg_receiving_delay"]),
    }


def render_risk_screening() -> None:
    """Render the India-localized Invoice Risk Screening view."""
    render_header(
        eyebrow="Risk & Compliance · India",
        title="Invoice Risk Screening",
        description="Score invoices with the Random Forest classifier alongside Indian GSTIN, CGST/SGST/IGST, e-Way Bill, and MSME 43B(h) checks.",
    )

    df_hist = load_enriched_invoices()
    feature_cols = get_flag_feature_cols()

    tab_interactive, tab_audit = st.tabs(["Interactive Scorer", "Database & CSV Audit"])

    with tab_interactive:
        flagged_samples = df_hist[df_hist["flag_invoice"] == 1].head(25)
        normal_samples = df_hist[df_hist["flag_invoice"] == 0].head(25)
        combined_samples = pd.concat([flagged_samples, normal_samples])

        po_choices = ["Custom manual entry"] + [
            f"PO-{int(r['PONumber'])} · {'Flagged' if int(r['flag_invoice']) == 1 else 'Normal'} · {str(r['VendorName'])[:20]}"
            for _, r in combined_samples.iterrows()
        ]
        selected_sample = st.selectbox(
            "Load an existing invoice from inventory.db (or enter values manually)",
            po_choices,
            key="sc_sample_select",
        )
        defaults = _load_po_defaults(df_hist, selected_sample)

        col_form, col_result = st.columns([1.22, 1], gap="large")

        with col_form:
            with st.form("invoice_risk_form"):
                render_section_heading("Invoice & Purchase Order Inputs", "7 ML features + Indian GST details")

                c1, c2 = st.columns(2)
                inv_amt = c1.number_input(
                    "Taxable invoice amount (₹ INR)",
                    min_value=0.0,
                    value=defaults["invoice_dollars"],
                    step=500.0,
                    format="%.2f",
                )
                freight = c2.number_input(
                    "Freight charge (₹ INR)",
                    min_value=0.0,
                    value=defaults["Freight"],
                    step=50.0,
                    format="%.2f",
                )

                c3, c4 = st.columns(2)
                po_amt = c3.number_input(
                    "PO item total (₹ INR)",
                    min_value=0.0,
                    value=defaults["total_item_dollars"],
                    step=500.0,
                    format="%.2f",
                )
                po_qty = c4.number_input(
                    "PO total item quantity",
                    min_value=0.0,
                    value=defaults["total_item_quantity"],
                    step=10.0,
                    format="%.0f",
                )

                c5, c6, c7 = st.columns(3)
                days_po_inv = c5.number_input(
                    "PO to invoice (days)",
                    value=defaults["days_po_to_invoice"],
                    step=1.0,
                    format="%.1f",
                )
                days_pay = c6.number_input(
                    "Days to pay (MSME <=45d)",
                    value=defaults["days_to_pay"],
                    step=1.0,
                    format="%.1f",
                )
                recv_delay = c7.number_input(
                    "Avg receiving delay (days)",
                    value=defaults["avg_receiving_delay"],
                    step=0.5,
                    format="%.1f",
                )

                g1, g2, g3 = st.columns([1.4, 0.8, 1.2])
                gstin_input = g1.text_input(
                    "Vendor GSTIN (optional)",
                    placeholder="e.g. 27AABCU9603R1ZM",
                )
                gst_rate = g2.selectbox(
                    "GST slab",
                    [0.0, 5.0, 12.0, 18.0, 28.0],
                    index=3,
                    format_func=lambda r: f"{int(r)}%",
                )
                supply_type = g3.selectbox(
                    "Supply type",
                    ["Intra-state (CGST + SGST)", "Inter-state (IGST)"],
                )

                submitted = st.form_submit_button("Score Invoice Risk", type="primary", width="stretch")

        payload = {
            "invoice_dollars": [inv_amt],
            "Freight": [freight],
            "total_item_quantity": [po_qty],
            "total_item_dollars": [po_amt],
            "days_po_to_invoice": [days_po_inv],
            "days_to_pay": [days_pay],
            "avg_receiving_delay": [recv_delay],
        }
        scored = run_invoice_flag_prediction(payload)
        pred_flag = int(scored["Predicted_Flag"].iloc[0])
        pred_prob = float(scored["Flag_Probability"].iloc[0])

        dollar_diff_pct = (abs(inv_amt - po_amt) / po_amt * 100) if po_amt > 0 else 0.0
        freight_pct = (freight / inv_amt * 100) if inv_amt > 0 else 0.0
        gst_ok, gst_msg = validate_gstin(gstin_input)
        gst_split = compute_gst_breakdown(inv_amt, gst_rate, supply_type)
        eway_req = inv_amt >= EWAY_BILL_THRESHOLD_INR
        msme_risk = days_pay > MSME_PAYMENT_LIMIT_DAYS

        with col_result:
            with st.container(border=True):
                render_section_heading("Screening Verdict & Indian Compliance", "Random Forest + statutory rules")

                if pred_flag == 1:
                    st.markdown(badge_html("Flagged for Manual Review", "warning"), unsafe_allow_html=True)
                else:
                    st.markdown(badge_html("Normal · Auto-Pass Eligible", "success"), unsafe_allow_html=True)

                st.write("")
                r1, r2 = st.columns(2)
                r1.metric("ML Risk Probability", f"{pred_prob * 100:.1f}%")
                r2.metric("Gross Incl. GST", format_inr(gst_split["gross_total"]))
                st.progress(min(max(pred_prob, 0.0), 1.0))

                if supply_type.startswith("Intra"):
                    st.caption(
                        f"Tax split ({int(gst_rate)}%): CGST {format_inr(gst_split['cgst'])} + SGST {format_inr(gst_split['sgst'])}"
                    )
                else:
                    st.caption(f"Tax split ({int(gst_rate)}%): IGST {format_inr(gst_split['igst'])}")

                if submitted:
                    render_notice(
                        "Invoice scored against the trained classifier and Indian statutory checks.",
                        tone="warning" if (pred_flag == 1 or not gst_ok) else "success",
                    )

                diag_cols = [
                    {"key": "check", "label": "Check"},
                    {"key": "observed", "label": "Observed", "align": "right"},
                    {"key": "threshold", "label": "Benchmark", "align": "right"},
                    {"key": "state", "label": "Status", "raw_html": True},
                ]
                diag_rows = [
                    {
                        "check": "Invoice vs. PO Variance",
                        "observed": f"{dollar_diff_pct:.1f}%",
                        "threshold": "> 20.0%",
                        "state": badge_html("Exceeded", "error") if dollar_diff_pct > 20 else badge_html("OK", "success"),
                    },
                    {
                        "check": "MSME Sec 43B(h) Window",
                        "observed": f"{days_pay:.0f} d",
                        "threshold": "<= 45 d",
                        "state": badge_html("> 45d Risk", "warning") if msme_risk else badge_html("Compliant", "success"),
                    },
                    {
                        "check": "e-Way Bill (CGST Rule 138)",
                        "observed": format_inr(inv_amt, compact=True),
                        "threshold": ">= ₹50,000",
                        "state": badge_html("Mandatory", "primary") if eway_req else badge_html("Exempt", "neutral"),
                    },
                    {
                        "check": "Freight-to-Invoice Ratio",
                        "observed": f"{freight_pct:.2f}%",
                        "threshold": "<= 20.0%",
                        "state": badge_html("Exceeded", "error") if freight_pct > 20 else badge_html("OK", "success"),
                    },
                    {
                        "check": "Vendor GSTIN Format",
                        "observed": gstin_input.strip().upper() or "—",
                        "threshold": "15 chars",
                        "state": (
                            badge_html(gst_msg, "success")
                            if (gst_ok and gstin_input.strip())
                            else (badge_html("Optional", "neutral") if gst_ok else badge_html(gst_msg, "error"))
                        ),
                    },
                ]
                render_html_table(diag_cols, diag_rows)

    with tab_audit:
        render_section_heading(
            "Batch Risk Scoring",
            "Run the trained classifier over database slices or upload a CSV",
        )
        mode = st.radio(
            "Data source",
            ["Recent database invoices (200 rows)", "Upload CSV file"],
            horizontal=True,
            key="sc_batch_mode",
        )

        if mode == "Recent database invoices (200 rows)":
            if st.button("Run Model Audit", type="primary", key="sc_run_db_audit"):
                subset = df_hist.head(200).copy()
                with st.spinner("Scoring 200 invoices..."):
                    scored_db = run_invoice_flag_prediction(subset[feature_cols])
                subset["Predicted_Flag"] = scored_db["Predicted_Flag"].values
                subset["Flag_Probability"] = scored_db["Flag_Probability"].values

                matches = int((subset["Predicted_Flag"] == subset["flag_invoice"]).sum())
                st.session_state["sc_db_audit_df"] = subset
                render_notice(
                    f"Scored {len(subset)} invoices: {matches}/{len(subset)} ({matches / len(subset) * 100:.1f}%) match policy labels.",
                    tone="info",
                )

            if "sc_db_audit_df" in st.session_state:
                audit_df = st.session_state["sc_db_audit_df"]
                only_disagree = st.checkbox("Show only model vs. policy disagreements", key="sc_disagree_only")
                view_df = (
                    audit_df[audit_df["Predicted_Flag"] != audit_df["flag_invoice"]]
                    if only_disagree
                    else audit_df
                )
                cols = [
                    {"key": "po", "label": "PO", "mono": True},
                    {"key": "vendor", "label": "Vendor"},
                    {"key": "inv", "label": "Invoice (INR)", "align": "right"},
                    {"key": "po_val", "label": "PO (INR)", "align": "right"},
                    {"key": "policy", "label": "Policy Label", "raw_html": True},
                    {"key": "model", "label": "Model Prediction", "raw_html": True},
                    {"key": "prob", "label": "Risk Prob", "align": "right"},
                ]
                rows = [
                    {
                        "po": f"PO-{int(r['PONumber'])}",
                        "vendor": str(r["VendorName"])[:26],
                        "inv": format_inr(r["invoice_dollars"]),
                        "po_val": format_inr(r["total_item_dollars"]),
                        "policy": badge_html("Flagged", "warning") if r["flag_invoice"] == 1 else badge_html("Normal", "neutral"),
                        "model": badge_html("Flagged", "warning") if r["Predicted_Flag"] == 1 else badge_html("Normal", "success"),
                        "prob": f"{r['Flag_Probability'] * 100:.1f}%",
                    }
                    for _, r in view_df.head(30).iterrows()
                ]
                if rows:
                    render_html_table(cols, rows)
                else:
                    render_notice("No disagreements found in this sample.", tone="success")
        else:
            tmpl_csv = df_hist[["PONumber"] + feature_cols].head(15).to_csv(index=False).encode("utf-8")
            c_u, c_t = st.columns([3, 1], gap="small")
            with c_u:
                up = st.file_uploader("Upload CSV with all 7 feature columns", type=["csv"], key="sc_csv_up")
            with c_t:
                st.write("")
                st.write("")
                st.download_button(
                    "Download Sample CSV",
                    data=tmpl_csv,
                    file_name="invoice_flag_sample.csv",
                    mime="text/csv",
                    key="sc_dl_sample",
                    width="stretch",
                )
            if up is not None:
                try:
                    in_df = pd.read_csv(up)
                    with st.spinner("Scoring uploaded invoices..."):
                        out_df = run_invoice_flag_prediction(in_df)
                    flagged_n = int((out_df["Predicted_Flag"] == 1).sum())
                    render_notice(
                        f"Scored {len(out_df):,} invoices: {flagged_n:,} flagged for manual review.",
                        tone="warning" if flagged_n > 0 else "success",
                    )
                    st.dataframe(out_df.head(50), width="stretch", hide_index=True)
                    st.download_button(
                        "Export Scored CSV",
                        data=out_df.to_csv(index=False).encode("utf-8"),
                        file_name="invoice_risk_predictions_india.csv",
                        mime="text/csv",
                        type="primary",
                        key="sc_dl_scored",
                    )
                except Exception as exc:
                    render_notice(f"Unable to score CSV: {exc}", tone="error")

"""Overview view: INR spend, freight, e-Way Bill, and MSME invoice risk monitoring."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components import (
    badge_html,
    plotly_layout_defaults,
    render_empty_state,
    render_header,
    render_html_table,
    render_metric_strip,
    render_section_heading,
)
from frontend.data_service import load_enriched_invoices
from frontend.formatting import (
    EWAY_BILL_THRESHOLD_INR,
    MSME_PAYMENT_LIMIT_DAYS,
    format_date_in,
    format_inr,
)
from frontend.theme import COLORS


def _build_ledger_rows(df: pd.DataFrame, limit: int) -> list[dict[str, str]]:
    rows = []
    for _, r in df.head(limit).iterrows():
        is_flagged = int(r["flag_invoice"]) == 1
        risk_badge = badge_html("Flagged", "warning") if is_flagged else badge_html("Normal", "success")

        eway_req = float(r["invoice_dollars"]) >= EWAY_BILL_THRESHOLD_INR
        msme_over = pd.notna(r["days_to_pay"]) and float(r["days_to_pay"]) > MSME_PAYMENT_LIMIT_DAYS
        if eway_req and msme_over:
            compliance_badge = badge_html("e-Way + >45d", "warning")
        elif eway_req:
            compliance_badge = badge_html("e-Way Req", "primary")
        elif msme_over:
            compliance_badge = badge_html("MSME >45d", "warning")
        else:
            compliance_badge = badge_html("Compliant", "neutral")

        approval = str(r["Approval"]).strip() if pd.notna(r["Approval"]) else ""
        approval_badge = (
            badge_html(approval, "primary") if approval else badge_html("Unassigned", "neutral")
        )
        rows.append(
            {
                "po": f"PO-{int(r['PONumber'])}",
                "vendor": str(r["VendorName"])[:28],
                "date": format_date_in(r["InvoiceDate"]),
                "inv_amt": format_inr(r["invoice_dollars"]),
                "po_amt": format_inr(r["total_item_dollars"]),
                "variance": f"{r['dollar_diff_pct'] * 100:.1f}%",
                "freight": format_inr(r["Freight"]),
                "risk": risk_badge,
                "compliance": compliance_badge,
                "approval": approval_badge,
            }
        )
    return rows


def render_overview() -> None:
    """Render the India-localized operational overview dashboard."""
    render_header(
        eyebrow="India Operations",
        title="Invoice & Freight Overview",
        description="Monitor vendor spend in INR, freight ratios, e-Way Bill applicability (>= ₹50,000), and MSME 45-day payment cycles.",
    )

    df = load_enriched_invoices()
    min_date = df["InvoiceDate_dt"].min().date()
    max_date = df["InvoiceDate_dt"].max().date()
    vendors = ["All vendors"] + sorted(df["VendorName"].dropna().unique().tolist())

    # Filter toolbar
    col_search, col_vendor, col_status, col_dates = st.columns([1.4, 1.3, 0.9, 1.4], gap="small")
    with col_search:
        search_q = st.text_input(
            "Search PO or vendor",
            placeholder="Search PO number or vendor...",
            key="ov_search",
        )
    with col_vendor:
        selected_vendor = st.selectbox("Vendor", vendors, key="ov_vendor")
    with col_status:
        risk_filter = st.selectbox(
            "Risk status",
            ["All invoices", "Flagged only", "Normal only"],
            key="ov_status",
        )
    with col_dates:
        date_range = st.date_input(
            "Invoice date range (DD-MM-YYYY)",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="DD-MM-YYYY",
            key="ov_dates",
        )

    filtered = df.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        filtered = filtered[(filtered["InvoiceDate_dt"] >= start_d) & (filtered["InvoiceDate_dt"] <= end_d)]
    if selected_vendor != "All vendors":
        filtered = filtered[filtered["VendorName"] == selected_vendor]
    if risk_filter == "Flagged only":
        filtered = filtered[filtered["flag_invoice"] == 1]
    elif risk_filter == "Normal only":
        filtered = filtered[filtered["flag_invoice"] == 0]
    if search_q.strip():
        q = search_q.strip().lower()
        filtered = filtered[
            filtered["PONumber"].astype(str).str.contains(q, na=False)
            | filtered["VendorName"].str.lower().str.contains(q, na=False)
        ]

    if filtered.empty:
        render_empty_state(
            title="No invoices match the current filters",
            description="Try widening the invoice date range, clearing the search query, or switching back to all vendors.",
            icon="search",
        )
        return

    total_spend = float(filtered["invoice_dollars"].sum())
    total_freight = float(filtered["Freight"].sum())
    freight_rate = (total_freight / total_spend * 100) if total_spend > 0 else 0.0
    flagged_count = int((filtered["flag_invoice"] == 1).sum())
    flagged_share = flagged_count / len(filtered) * 100
    eway_count = int((filtered["invoice_dollars"] >= EWAY_BILL_THRESHOLD_INR).sum())
    msme_breach_count = int((filtered["days_to_pay"] > MSME_PAYMENT_LIMIT_DAYS).sum())

    render_metric_strip(
        [
            {
                "label": "Total Invoice Spend",
                "value": format_inr(total_spend, compact=True),
                "sub": f"{len(filtered):,} invoices across {filtered['VendorNumber'].nunique():,} vendors",
            },
            {
                "label": "Total Freight Cost",
                "value": format_inr(total_freight, compact=True),
                "sub": f"{freight_rate:.2f}% effective freight · {eway_count:,} e-Way Bills",
            },
            {
                "label": "Flagged for Review",
                "value": f"{flagged_count:,}",
                "sub": f"{flagged_share:.1f}% of filtered volume",
            },
            {
                "label": "MSME 45d Watch",
                "value": f"{msme_breach_count:,}",
                "sub": f"Avg pay {filtered['days_to_pay'].mean():.1f}d · Delay {filtered['avg_receiving_delay'].mean():.1f}d",
            },
        ]
    )

    chart_left, chart_right = st.columns(2, gap="large")

    with chart_left:
        render_section_heading("Monthly Spend & Freight (INR)", "Aggregated by invoice month")
        monthly = (
            filtered.assign(month=filtered["InvoiceDate_dt"].dt.to_period("M").dt.to_timestamp())
            .groupby("month", as_index=False)
            .agg(spend=("invoice_dollars", "sum"), freight=("Freight", "sum"))
            .sort_values("month")
        )
        monthly["spend_lakh"] = monthly["spend"] / 1e5
        monthly["freight_lakh"] = monthly["freight"] / 1e5

        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Bar(
                x=monthly["month"],
                y=monthly["spend_lakh"],
                name="Invoice Spend (₹ Lakhs)",
                marker_color="#DBE4FF",
                hovertemplate="%{x|%b %Y}<br>Spend: ₹%{y:,.2f} L<extra></extra>",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=monthly["month"],
                y=monthly["freight_lakh"],
                name="Freight (₹ Lakhs)",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color=COLORS["primary"], width=2),
                marker=dict(size=5, color=COLORS["primary"]),
                hovertemplate="%{x|%b %Y}<br>Freight: ₹%{y:,.2f} L<extra></extra>",
            )
        )
        fig_trend.update_layout(
            **plotly_layout_defaults(),
            height=290,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(showgrid=False, tickformat="%b %y"),
            yaxis=dict(title="Spend (₹ Lakhs)", gridcolor="#F3F4F6", zeroline=False),
            yaxis2=dict(
                title="Freight (₹ Lakhs)",
                overlaying="y",
                side="right",
                showgrid=False,
                zeroline=False,
            ),
        )
        st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

    with chart_right:
        render_section_heading("Top Vendors by Spend", "Segmented by normal vs. flagged spend (₹ Crores)")
        top_v = (
            filtered.assign(
                flagged_spend=filtered["invoice_dollars"].where(filtered["flag_invoice"] == 1, 0.0)
            )
            .groupby("VendorName", as_index=False)
            .agg(total=("invoice_dollars", "sum"), flagged=("flagged_spend", "sum"))
            .sort_values("total", ascending=False)
            .head(8)
            .iloc[::-1]
        )
        top_v["normal_cr"] = (top_v["total"] - top_v["flagged"]) / 1e7
        top_v["flagged_cr"] = top_v["flagged"] / 1e7
        top_v["short_name"] = top_v["VendorName"].str.slice(0, 22)

        fig_vendors = go.Figure()
        fig_vendors.add_trace(
            go.Bar(
                y=top_v["short_name"],
                x=top_v["normal_cr"],
                name="Normal",
                orientation="h",
                marker_color=COLORS["primary"],
                hovertemplate="%{y}<br>Normal: ₹%{x:,.2f} Cr<extra></extra>",
            )
        )
        fig_vendors.add_trace(
            go.Bar(
                y=top_v["short_name"],
                x=top_v["flagged_cr"],
                name="Flagged",
                orientation="h",
                marker_color="#D97706",
                hovertemplate="%{y}<br>Flagged: ₹%{x:,.2f} Cr<extra></extra>",
            )
        )
        fig_vendors.update_layout(
            **plotly_layout_defaults(),
            height=290,
            barmode="stack",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            xaxis=dict(gridcolor="#F3F4F6", zeroline=False, title="Invoice Spend (₹ Crores)"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig_vendors, width="stretch", config={"displayModeBar": False})

    tab_flagged, tab_all, tab_vendors = st.tabs(
        [f"Flagged Queue ({flagged_count:,})", f"All Invoices ({len(filtered):,})", "Vendor Summary"]
    )

    columns = [
        {"key": "po", "label": "PO Number", "mono": True},
        {"key": "vendor", "label": "Vendor"},
        {"key": "date", "label": "Invoice Date"},
        {"key": "inv_amt", "label": "Invoice (INR)", "align": "right"},
        {"key": "po_amt", "label": "PO Value (INR)", "align": "right"},
        {"key": "variance", "label": "Variance", "align": "right"},
        {"key": "freight", "label": "Freight", "align": "right"},
        {"key": "risk", "label": "Status", "raw_html": True},
        {"key": "compliance", "label": "IN Compliance", "raw_html": True},
        {"key": "approval", "label": "Approval", "raw_html": True},
    ]

    with tab_flagged:
        flagged_df = filtered[filtered["flag_invoice"] == 1]
        if flagged_df.empty:
            render_empty_state(
                title="No flagged invoices in selection",
                description="All invoices matching your current filter criteria are within normal variance thresholds.",
                icon="check-circle",
            )
        else:
            c_info, c_dl = st.columns([3, 1])
            with c_info:
                st.caption(f"Showing top 25 of {len(flagged_df):,} flagged invoices (DD-MM-YYYY).")
            with c_dl:
                st.download_button(
                    "Export Flagged CSV",
                    data=flagged_df.drop(columns=["InvoiceDate_dt"]).to_csv(index=False).encode("utf-8"),
                    file_name="flagged_invoices_india.csv",
                    mime="text/csv",
                    key="dl_flagged_csv",
                    width="stretch",
                )
            render_html_table(columns, _build_ledger_rows(flagged_df, limit=25))

    with tab_all:
        c_limit, c_dl = st.columns([3, 1])
        with c_limit:
            row_limit = st.selectbox("Rows to display", [25, 50, 100], index=0, key="ov_limit")
        with c_dl:
            st.write("")
            st.download_button(
                "Export Filtered CSV",
                data=filtered.drop(columns=["InvoiceDate_dt"]).to_csv(index=False).encode("utf-8"),
                file_name="filtered_invoices_india.csv",
                mime="text/csv",
                key="dl_all_csv",
                width="stretch",
            )
        render_html_table(columns, _build_ledger_rows(filtered, limit=row_limit))

    with tab_vendors:
        v_summary = (
            filtered.groupby(["VendorNumber", "VendorName"], as_index=False)
            .agg(
                invoices=("PONumber", "count"),
                spend=("invoice_dollars", "sum"),
                freight=("Freight", "sum"),
                flagged=("flag_invoice", "sum"),
                avg_delay=("avg_receiving_delay", "mean"),
            )
            .sort_values("spend", ascending=False)
            .head(25)
        )
        v_cols = [
            {"key": "vendor_no", "label": "Vendor ID", "mono": True},
            {"key": "vendor", "label": "Vendor Name"},
            {"key": "invoices", "label": "Invoices", "align": "right"},
            {"key": "spend", "label": "Total Spend", "align": "right"},
            {"key": "freight", "label": "Total Freight", "align": "right"},
            {"key": "rate", "label": "Freight %", "align": "right"},
            {"key": "flagged", "label": "Flagged", "align": "right"},
            {"key": "delay", "label": "Avg Delay", "align": "right"},
        ]
        v_rows = [
            {
                "vendor_no": str(int(r["VendorNumber"])),
                "vendor": str(r["VendorName"])[:36],
                "invoices": f"{int(r['invoices']):,}",
                "spend": format_inr(r["spend"], compact=True),
                "freight": format_inr(r["freight"], compact=True),
                "rate": f"{(r['freight'] / r['spend'] * 100) if r['spend'] > 0 else 0:.2f}%",
                "flagged": f"{int(r['flagged']):,}",
                "delay": f"{r['avg_delay']:.1f} d",
            }
            for _, r in v_summary.iterrows()
        ]
        render_html_table(v_cols, v_rows)

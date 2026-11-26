"""Streamlit entrypoint for the LedgerFlow Invoice Intelligence SaaS application."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="LedgerFlow India · Invoice Intelligence",
    layout="wide",
    initial_sidebar_state="expanded",
)

from frontend.components import render_sidebar
from frontend.data_service import load_enriched_invoices
from frontend.theme import inject_global_styles
from frontend.views.freight import render_freight_estimator
from frontend.views.models_view import render_model_insights
from frontend.views.overview import render_overview
from frontend.views.screening import render_risk_screening

NAV_ITEMS = [
    {"id": "overview", "key": "nav_overview", "label": "Overview", "icon": "layout-dashboard"},
    {"id": "freight", "key": "nav_freight", "label": "Freight Estimator", "icon": "truck"},
    {"id": "screening", "key": "nav_screening", "label": "Risk Screening", "icon": "shield-alert"},
    {"id": "models", "key": "nav_models", "label": "Model Insights", "icon": "cpu"},
]


def main() -> None:
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "overview"

    inject_global_styles(NAV_ITEMS)

    invoices_df = load_enriched_invoices()
    selected = render_sidebar(
        nav_items=NAV_ITEMS,
        active_page=st.session_state["active_page"],
        total_invoices=len(invoices_df),
    )
    if selected != st.session_state["active_page"]:
        st.session_state["active_page"] = selected
        st.rerun()

    page = st.session_state["active_page"]
    if page == "overview":
        render_overview()
    elif page == "freight":
        render_freight_estimator()
    elif page == "screening":
        render_risk_screening()
    elif page == "models":
        render_model_insights()


if __name__ == "__main__":
    main()

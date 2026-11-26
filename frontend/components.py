"""Reusable SaaS UI components built on the Invoice Intelligence design system."""

from __future__ import annotations

import html
from typing import Iterable
import streamlit as st

from frontend.theme import COLORS, lucide_svg


def _render_html(markup: str) -> None:
    """Strip line indentation and blank lines so CommonMark never renders HTML as code."""
    clean = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(clean, unsafe_allow_html=True)


def render_sidebar(nav_items: list[dict[str, str]], active_page: str, total_invoices: int) -> str:
    """Render the SaaS navigation sidebar and return the selected page key."""
    with st.sidebar:
        brand_icon = lucide_svg("file-text", size=15, stroke_width=2, color="#FFFFFF")
        _render_html(
            f"""
            <div class="sb-brand">
                <div class="sb-logo">{brand_icon}</div>
                <div>
                    <div class="sb-title">LedgerFlow India</div>
                    <div class="sb-subtitle">GST &amp; Invoice Intelligence</div>
                </div>
            </div>
            <div class="sb-section-label">Workspace</div>
            """
        )

        selected = active_page
        for item in nav_items:
            is_active = item["id"] == active_page
            if st.button(
                item["label"],
                key=item["key"],
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                selected = item["id"]

        db_icon = lucide_svg("database", size=13, stroke_width=1.75, color=COLORS["text_secondary"])
        _render_html(
            f"""
            <div class="sb-footer">
                <div class="sb-status-row">
                    <span class="sb-dot"></span>
                    <span>Models Active</span>
                </div>
                <div style="display:flex;align-items:center;gap:6px;">
                    {db_icon}
                    <span>inventory.db &middot; {total_invoices:,} invoices</span>
                </div>
            </div>
            """
        )

    return selected


def render_header(
    eyebrow: str,
    title: str,
    description: str,
    status_label: str = "India Ops · INR",
    initials: str = "IN",
) -> None:
    """Render a clean SaaS top header with title, description, and workspace pill."""
    _render_html(
        f"""
        <div class="saas-header">
            <div>
                <div class="saas-eyebrow">{html.escape(eyebrow)}</div>
                <h1 class="saas-title">{html.escape(title)}</h1>
                <div class="saas-desc">{html.escape(description)}</div>
            </div>
            <div class="saas-header-right">
                <div class="workspace-chip">
                    <span class="workspace-avatar">{html.escape(initials)}</span>
                    <span>{html.escape(status_label)}</span>
                </div>
            </div>
        </div>
        """
    )


def render_metric_strip(items: list[dict[str, str]]) -> None:
    """Render a compact 4-column horizontal metric strip."""
    cells = []
    for item in items:
        sub = html.escape(item.get("sub", ""))
        cells.append(
            f'<div class="metric-cell">'
            f'<div class="metric-label">{html.escape(item["label"])}</div>'
            f'<div class="metric-value">{html.escape(item["value"])}</div>'
            f'<div class="metric-sub">{sub}</div>'
            f'</div>'
        )
    _render_html(f'<div class="metric-strip">{"".join(cells)}</div>')


def render_section_heading(title: str, caption: str = "") -> None:
    """Render a restrained section heading with optional right-aligned caption."""
    cap_html = f'<span class="section-caption">{html.escape(caption)}</span>' if caption else ""
    _render_html(
        f"""
        <div class="section-head">
            <div class="section-title">{html.escape(title)}</div>
            {cap_html}
        </div>
        """
    )


def badge_html(label: str, tone: str = "neutral") -> str:
    """Return an inline HTML badge in neutral, primary, success, warning, or error tone."""
    valid_tones = {"neutral", "primary", "success", "warning", "error"}
    tone_cls = tone if tone in valid_tones else "neutral"
    return f'<span class="badge badge-{tone_cls}">{html.escape(label)}</span>'


def render_notice(message: str, tone: str = "info") -> None:
    """Render a restrained inline status notice with a matching Lucide icon."""
    icon_map = {
        "success": "check-circle",
        "warning": "alert-triangle",
        "error": "shield-alert",
        "info": "sparkles",
    }
    tone_cls = tone if tone in icon_map else "info"
    icon_svg = lucide_svg(icon_map[tone_cls], size=16, stroke_width=1.9)
    _render_html(
        f"""
        <div class="notice-box notice-{tone_cls}">
            <span style="flex-shrink:0;margin-top:1px;">{icon_svg}</span>
            <span>{html.escape(message)}</span>
        </div>
        """
    )


def render_empty_state(title: str, description: str, icon: str = "search") -> None:
    """Render a thoughtful empty state for zero-result filters or missing inputs."""
    icon_svg = lucide_svg(icon, size=18, stroke_width=1.75)
    _render_html(
        f"""
        <div class="empty-state">
            <div class="empty-icon">{icon_svg}</div>
            <div class="empty-title">{html.escape(title)}</div>
            <div class="empty-desc">{html.escape(description)}</div>
        </div>
        """
    )


def render_html_table(columns: list[dict[str, str]], rows: Iterable[dict[str, str]]) -> None:
    """Render a clean SaaS HTML table with right-aligned numeric columns and badges.

    Each column dict supports: `key`, `label`, `align` ('left'|'right'), `raw_html` (bool).
    """
    th_html = []
    for col in columns:
        cls = ' class="num"' if col.get("align") == "right" else ""
        th_html.append(f"<th{cls}>{html.escape(col['label'])}</th>")

    tr_html = []
    for row in rows:
        tds = []
        for col in columns:
            val = row.get(col["key"], "")
            cls_parts = []
            if col.get("align") == "right":
                cls_parts.append("num")
            if col.get("mono"):
                cls_parts.append("mono")
            cls_attr = f' class="{" ".join(cls_parts)}"' if cls_parts else ""
            cell_content = val if col.get("raw_html") else html.escape(str(val))
            tds.append(f"<td{cls_attr}>{cell_content}</td>")
        tr_html.append(f"<tr>{''.join(tds)}</tr>")

    _render_html(
        f"""
        <div class="table-wrap">
            <table class="saas-table">
                <thead><tr>{"".join(th_html)}</tr></thead>
                <tbody>{"".join(tr_html)}</tbody>
            </table>
        </div>
        """
    )


def plotly_layout_defaults() -> dict:
    """Return consistent restrained Plotly layout settings."""
    return dict(
        font=dict(family="Inter, -apple-system, sans-serif", size=12, color=COLORS["text_secondary"]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=12, b=8),
        hoverlabel=dict(
            bgcolor="#1F2937",
            bordercolor="#1F2937",
            font=dict(color="#FFFFFF", size=12, family="Inter, sans-serif"),
        ),
    )

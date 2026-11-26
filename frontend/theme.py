"""Design tokens, Lucide SVG icon registry, and global CSS for Streamlit."""

from __future__ import annotations

from urllib.parse import quote
import streamlit as st

COLORS = {
    "bg": "#F8F9FB",
    "surface": "#FFFFFF",
    "surface_muted": "#F3F4F6",
    "primary": "#3B5BDB",
    "primary_hover": "#364FC7",
    "primary_soft": "#EEF2FF",
    "text": "#1F2937",
    "text_secondary": "#6B7280",
    "text_muted": "#9CA3AF",
    "border": "#E5E7EB",
    "border_strong": "#D1D5DB",
    "success": "#15803D",
    "success_bg": "#ECFDF5",
    "success_border": "#BBF7D0",
    "warning": "#B45309",
    "warning_bg": "#FFFBEB",
    "warning_border": "#FDE68A",
    "error": "#B91C1C",
    "error_bg": "#FEF2F2",
    "error_border": "#FECACA",
}

LUCIDE_PATHS: dict[str, str] = {
    "layout-dashboard": (
        '<rect width="7" height="9" x="3" y="3" rx="1"/>'
        '<rect width="7" height="5" x="14" y="3" rx="1"/>'
        '<rect width="7" height="9" x="14" y="12" rx="1"/>'
        '<rect width="7" height="5" x="3" y="16" rx="1"/>'
    ),
    "truck": (
        '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/>'
        '<path d="M15 18H9"/>'
        '<path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/>'
        '<circle cx="17" cy="18" r="2"/>'
        '<circle cx="7" cy="18" r="2"/>'
    ),
    "shield-alert": (
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="M12 8v4"/>'
        '<path d="M12 16h.01"/>'
    ),
    "cpu": (
        '<rect width="16" height="16" x="4" y="4" rx="2"/>'
        '<rect width="6" height="6" x="9" y="9" rx="1"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/>'
        '<path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/>'
    ),
    "search": (
        '<circle cx="11" cy="11" r="8"/>'
        '<path d="m21 21-4.3-4.3"/>'
    ),
    "check-circle": (
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<path d="m9 11 3 3L22 4"/>'
    ),
    "alert-triangle": (
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>'
        '<path d="M12 9v4"/>'
        '<path d="M12 17h.01"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "file-text": (
        '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
        '<path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
        '<path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>'
    ),
    "sliders": (
        '<line x1="4" x2="4" y1="21" y2="14"/>'
        '<line x1="4" x2="4" y1="10" y2="3"/>'
        '<line x1="12" x2="12" y1="21" y2="12"/>'
        '<line x1="12" x2="12" y1="8" y2="3"/>'
        '<line x1="20" x2="20" y1="21" y2="16"/>'
        '<line x1="20" x2="20" y1="12" y2="3"/>'
        '<line x1="2" x2="6" y1="14" y2="14"/>'
        '<line x1="10" x2="14" y1="8" y2="8"/>'
        '<line x1="18" x2="22" y1="16" y2="16"/>'
    ),
    "sparkles": (
        '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
    ),
}


def lucide_svg(name: str, size: int = 16, stroke_width: float = 1.75, color: str = "currentColor") -> str:
    """Return an inline Lucide-style SVG string."""
    paths = LUCIDE_PATHS.get(name, LUCIDE_PATHS["file-text"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{paths}</svg>'
    )


def _nav_icon_css(key: str, icon_name: str) -> str:
    """Generate CSS attaching a Lucide mask-image icon to a keyed sidebar button."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        'stroke="black" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">'
        f'{LUCIDE_PATHS[icon_name]}</svg>'
    )
    encoded = quote(svg)
    return f"""
    .st-key-{key} button::before {{
        content: "";
        display: inline-block;
        width: 16px;
        height: 16px;
        flex-shrink: 0;
        background-color: currentColor;
        -webkit-mask-image: url("data:image/svg+xml,{encoded}");
        mask-image: url("data:image/svg+xml,{encoded}");
        -webkit-mask-repeat: no-repeat;
        mask-repeat: no-repeat;
        -webkit-mask-size: contain;
        mask-size: contain;
        -webkit-mask-position: center;
        mask-position: center;
    }}
    """


def inject_global_styles(nav_items: list[dict[str, str]]) -> None:
    """Inject the unified SaaS design system stylesheet into Streamlit."""
    nav_icon_rules = "\n".join(
        _nav_icon_css(item["key"], item["icon"]) for item in nav_items
    )

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {{
        --bg: {COLORS['bg']};
        --surface: {COLORS['surface']};
        --surface-muted: {COLORS['surface_muted']};
        --primary: {COLORS['primary']};
        --primary-hover: {COLORS['primary_hover']};
        --primary-soft: {COLORS['primary_soft']};
        --text: {COLORS['text']};
        --text-secondary: {COLORS['text_secondary']};
        --text-muted: {COLORS['text_muted']};
        --border: {COLORS['border']};
        --border-strong: {COLORS['border_strong']};
        --radius-sm: 6px;
        --radius-md: 8px;
        --radius-lg: 10px;
    }}

    html, body, [class*="css"], .stApp {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: var(--text);
        background-color: var(--bg);
        -webkit-font-smoothing: antialiased;
    }}

    /* Hide default Streamlit chrome while keeping sidebar toggle accessible */
    #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{
        display: none !important;
    }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 2.5rem;
    }}

    /* Main content container rhythm */
    .main .block-container {{
        max-width: 1280px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 2.25rem;
        padding-right: 2.25rem;
    }}

    /* Sidebar shell */
    section[data-testid="stSidebar"] {{
        background-color: #FFFFFF;
        border-right: 1px solid var(--border);
        width: 248px !important;
    }}
    section[data-testid="stSidebar"] > div {{
        padding-top: 1.25rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }}

    .sb-brand {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 4px 8px 16px 8px;
        margin-bottom: 12px;
        border-bottom: 1px solid var(--border);
    }}
    .sb-logo {{
        width: 28px;
        height: 28px;
        border-radius: 7px;
        background: var(--primary);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .sb-title {{
        font-size: 14px;
        font-weight: 600;
        letter-spacing: -0.015em;
        color: var(--text);
        line-height: 1.2;
    }}
    .sb-subtitle {{
        font-size: 11px;
        font-weight: 500;
        color: var(--text-secondary);
        line-height: 1.2;
    }}

    .sb-section-label {{
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-muted);
        padding: 8px 10px 6px 10px;
    }}

    /* Sidebar nav buttons */
    section[data-testid="stSidebar"] .stButton {{
        margin-bottom: 2px;
    }}
    section[data-testid="stSidebar"] .stButton button {{
        width: 100%;
        justify-content: flex-start !important;
        gap: 10px;
        padding: 8px 11px !important;
        min-height: 36px !important;
        border-radius: 8px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        border: 1px solid transparent !important;
        box-shadow: none !important;
        transition: background-color 120ms ease, color 120ms ease, border-color 120ms ease;
    }}
    section[data-testid="stSidebar"] .stButton button[kind="secondary"] {{
        background-color: transparent !important;
        color: var(--text-secondary) !important;
    }}
    section[data-testid="stSidebar"] .stButton button[kind="secondary"]:hover {{
        background-color: #F3F4F6 !important;
        color: var(--text) !important;
    }}
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {{
        background-color: var(--primary-soft) !important;
        color: var(--primary) !important;
        border-color: #DBE4FF !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] .stButton button[kind="primary"]:hover {{
        background-color: #E0E7FF !important;
    }}

    {nav_icon_rules}

    .sb-footer {{
        margin-top: 24px;
        padding: 12px 10px;
        border-top: 1px solid var(--border);
        font-size: 12px;
        color: var(--text-secondary);
    }}
    .sb-status-row {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        color: var(--text);
        margin-bottom: 4px;
    }}
    .sb-dot {{
        width: 7px;
        height: 7px;
        border-radius: 999px;
        background: #16A34A;
        display: inline-block;
    }}

    /* Top SaaS Header */
    .saas-header {{
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 16px;
        padding-bottom: 18px;
        margin-bottom: 20px;
        border-bottom: 1px solid var(--border);
    }}
    .saas-eyebrow {{
        font-size: 11.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--primary);
        margin-bottom: 4px;
    }}
    .saas-title {{
        font-size: 24px;
        font-weight: 600;
        letter-spacing: -0.025em;
        color: var(--text);
        margin: 0;
        line-height: 1.25;
    }}
    .saas-desc {{
        font-size: 13.5px;
        color: var(--text-secondary);
        margin-top: 4px;
        line-height: 1.45;
    }}
    .saas-header-right {{
        display: flex;
        align-items: center;
        gap: 10px;
        flex-shrink: 0;
    }}
    .workspace-chip {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 5px 10px 5px 6px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 999px;
        font-size: 12.5px;
        font-weight: 500;
        color: var(--text);
    }}
    .workspace-avatar {{
        width: 22px;
        height: 22px;
        border-radius: 999px;
        background: var(--primary-soft);
        color: var(--primary);
        font-size: 11px;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }}

    /* Metric strip (compact, flat SaaS rhythm) */
    .metric-strip {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        overflow: hidden;
        margin-bottom: 20px;
    }}
    .metric-cell {{
        padding: 16px 20px;
        border-right: 1px solid var(--border);
    }}
    .metric-cell:last-child {{
        border-right: none;
    }}
    .metric-label {{
        font-size: 12px;
        font-weight: 500;
        color: var(--text-secondary);
        margin-bottom: 6px;
    }}
    .metric-value {{
        font-size: 22px;
        font-weight: 600;
        letter-spacing: -0.02em;
        color: var(--text);
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }}
    .metric-sub {{
        margin-top: 6px;
        font-size: 12px;
        color: var(--text-secondary);
        font-variant-numeric: tabular-nums;
    }}

    /* Section headings (no heavy card wrappers everywhere) */
    .section-head {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 12px;
        margin-top: 8px;
        margin-bottom: 10px;
    }}
    .section-title {{
        font-size: 15px;
        font-weight: 600;
        letter-spacing: -0.01em;
        color: var(--text);
    }}
    .section-caption {{
        font-size: 12.5px;
        color: var(--text-secondary);
    }}

    /* Subtle surface panel (used selectively) */
    .surface-panel {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 18px 20px;
    }}

    /* Semantic badges */
    .badge {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 500;
        line-height: 1.5;
        white-space: nowrap;
        border: 1px solid transparent;
    }}
    .badge-neutral {{
        background: #F3F4F6;
        color: #374151;
        border-color: #E5E7EB;
    }}
    .badge-primary {{
        background: {COLORS['primary_soft']};
        color: {COLORS['primary']};
        border-color: #DBE4FF;
    }}
    .badge-success {{
        background: {COLORS['success_bg']};
        color: {COLORS['success']};
        border-color: {COLORS['success_border']};
    }}
    .badge-warning {{
        background: {COLORS['warning_bg']};
        color: {COLORS['warning']};
        border-color: {COLORS['warning_border']};
    }}
    .badge-error {{
        background: {COLORS['error_bg']};
        color: {COLORS['error']};
        border-color: {COLORS['error_border']};
    }}

    /* Inline notice & empty state */
    .notice-box {{
        display: flex;
        align-items: flex-start;
        gap: 10px;
        padding: 12px 14px;
        border-radius: var(--radius-md);
        border: 1px solid var(--border);
        background: var(--surface);
        font-size: 13px;
        line-height: 1.45;
        margin: 8px 0 14px 0;
    }}
    .notice-success {{
        background: {COLORS['success_bg']};
        border-color: {COLORS['success_border']};
        color: {COLORS['success']};
    }}
    .notice-warning {{
        background: {COLORS['warning_bg']};
        border-color: {COLORS['warning_border']};
        color: {COLORS['warning']};
    }}
    .notice-error {{
        background: {COLORS['error_bg']};
        border-color: {COLORS['error_border']};
        color: {COLORS['error']};
    }}
    .notice-info {{
        background: {COLORS['primary_soft']};
        border-color: #DBE4FF;
        color: {COLORS['primary']};
    }}

    .empty-state {{
        background: var(--surface);
        border: 1px dashed var(--border-strong);
        border-radius: var(--radius-lg);
        padding: 36px 24px;
        text-align: center;
        margin: 12px 0;
    }}
    .empty-icon {{
        width: 36px;
        height: 36px;
        border-radius: 8px;
        background: var(--surface-muted);
        color: var(--text-secondary);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
    }}
    .empty-title {{
        font-size: 14px;
        font-weight: 600;
        color: var(--text);
        margin-bottom: 4px;
    }}
    .empty-desc {{
        font-size: 13px;
        color: var(--text-secondary);
        max-width: 420px;
        margin: 0 auto;
    }}

    /* Clean SaaS HTML ledger table */
    .table-wrap {{
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        overflow-x: auto;
    }}
    table.saas-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
        text-align: left;
    }}
    table.saas-table thead th {{
        background: #F9FAFB;
        color: var(--text-secondary);
        font-size: 11.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        padding: 10px 14px;
        border-bottom: 1px solid var(--border);
        white-space: nowrap;
    }}
    table.saas-table tbody td {{
        padding: 10px 14px;
        border-bottom: 1px solid #F3F4F6;
        color: var(--text);
        font-variant-numeric: tabular-nums;
        vertical-align: middle;
        white-space: nowrap;
    }}
    table.saas-table tbody tr:last-child td {{
        border-bottom: none;
    }}
    table.saas-table tbody tr:hover {{
        background: #F9FAFB;
    }}
    .num {{
        text-align: right !important;
    }}
    .mono {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 12.5px;
    }}

    /* Streamlit main buttons (Primary, Secondary, Tertiary/Ghost) */
    .main .stButton button, .main .stDownloadButton button, .main .stFormSubmitButton button {{
        border-radius: 8px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        min-height: 36px !important;
        padding: 6px 14px !important;
        transition: all 120ms ease;
        box-shadow: none !important;
    }}
    .main .stButton button[kind="primary"], .main .stFormSubmitButton button[kind="primary"] {{
        background-color: var(--primary) !important;
        border: 1px solid var(--primary) !important;
        color: #FFFFFF !important;
    }}
    .main .stButton button[kind="primary"]:hover, .main .stFormSubmitButton button[kind="primary"]:hover {{
        background-color: var(--primary-hover) !important;
        border-color: var(--primary-hover) !important;
    }}
    .main .stButton button[kind="secondary"], .main .stDownloadButton button {{
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        color: var(--text) !important;
    }}
    .main .stButton button[kind="secondary"]:hover, .main .stDownloadButton button:hover {{
        background-color: #F9FAFB !important;
        border-color: var(--border-strong) !important;
    }}
    .main .stButton button[kind="tertiary"] {{
        background-color: transparent !important;
        border: 1px solid transparent !important;
        color: var(--text-secondary) !important;
    }}
    .main .stButton button[kind="tertiary"]:hover {{
        background-color: #F3F4F6 !important;
        color: var(--text) !important;
    }}

    /* Inputs, selects, tabs, dataframes */
    .stTextInput input, .stNumberInput input, .stDateInput input,
    [data-baseweb="select"] > div {{
        border-radius: 8px !important;
        border-color: var(--border) !important;
        background-color: var(--surface) !important;
        font-size: 13.5px !important;
    }}
    .stTextInput input:focus, .stNumberInput input:focus {{
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 2px rgba(59, 91, 219, 0.12) !important;
    }}

    /* Tabs styled like Linear/Vercel underline tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 20px;
        border-bottom: 1px solid var(--border);
        margin-bottom: 16px;
    }}
    .stTabs [data-baseweb="tab"] {{
        padding: 8px 2px 10px 2px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        color: var(--text-secondary) !important;
        background: transparent !important;
    }}
    .stTabs [aria-selected="true"] {{
        color: var(--text) !important;
        font-weight: 600 !important;
    }}
    .stTabs [data-baseweb="tab-highlight"] {{
        background-color: var(--primary) !important;
        height: 2px !important;
    }}

    /* Containers with border=True */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        border-radius: var(--radius-lg) !important;
        border-color: var(--border) !important;
        background-color: var(--surface) !important;
    }}

    /* Responsive adjustments */
    @media (max-width: 960px) {{
        .main .block-container {{
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 1rem;
        }}
        .metric-strip {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
        .metric-cell {{
            border-bottom: 1px solid var(--border);
        }}
        .saas-header {{
            flex-direction: column;
            align-items: flex-start;
        }}
    }}
    @media (max-width: 560px) {{
        .metric-strip {{
            grid-template-columns: 1fr;
        }}
        .metric-cell {{
            border-right: none;
        }}
    }}
    </style>
    """
    clean_css = "\n".join(line.strip() for line in css.splitlines() if line.strip())
    st.markdown(clean_css, unsafe_allow_html=True)

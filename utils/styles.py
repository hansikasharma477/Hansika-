"""
Global CSS styles injected into the Streamlit app at startup.
"""

GLOBAL_CSS = """
<style>
/* ── Brand colours ─────────────────────────────────────────────────── */
:root {
    --primary:   #1E3A5F;
    --accent:    #2E86AB;
    --success:   #28A745;
    --warning:   #FFC107;
    --danger:    #DC3545;
    --bg-card:   #FFFFFF;
    --bg-page:   #F0F4F8;
    --text-main: #1A1A2E;
    --text-sub:  #5A6474;
    --border:    #E2E8F0;
    --shadow:    0 2px 12px rgba(0,0,0,0.08);
    --shadow-hover: 0 6px 24px rgba(30,58,95,0.15);
    --radius:    12px;
    --radius-sm: 8px;
}

/* ── Global page ───────────────────────────────────────────────────── */
.stApp {
    background-color: var(--bg-page);
}

/* ── Sidebar ───────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #1E3A5F 0%, #16213E 100%);
    border-right: none !important;
}
[data-testid="stSidebar"] * {
    color: #E8EEF4 !important;
}
[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.07);
    border-radius: var(--radius-sm);
    padding: 8px 12px;
    margin: 3px 0;
    transition: background 0.2s;
    cursor: pointer;
    display: block;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.15) !important;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.12) !important;
}
[data-testid="stSidebar"] .stDownloadButton button {
    background: rgba(46,134,171,0.8) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: white !important;
    border-radius: var(--radius-sm) !important;
    transition: all 0.2s !important;
}
[data-testid="stSidebar"] .stDownloadButton button:hover {
    background: #2E86AB !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
}

/* ── Page header ───────────────────────────────────────────────────── */
.page-header {
    background: linear-gradient(135deg, #1E3A5F 0%, #2E86AB 100%);
    border-radius: var(--radius);
    padding: 28px 32px;
    margin-bottom: 24px;
    box-shadow: var(--shadow);
}
.page-header h1 {
    color: #FFFFFF !important;
    font-size: 1.9rem;
    font-weight: 700;
    margin: 0 0 4px 0;
}
.page-header p {
    color: rgba(255,255,255,0.78) !important;
    font-size: 0.95rem;
    margin: 0;
}

/* ── KPI metric cards ──────────────────────────────────────────────── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
}
.kpi-card {
    background: var(--bg-card);
    border-radius: var(--radius);
    padding: 20px 22px;
    box-shadow: var(--shadow);
    border-left: 4px solid var(--accent);
    transition: transform 0.2s, box-shadow 0.2s;
    cursor: default;
}
.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: var(--shadow-hover);
}
.kpi-card.green  { border-left-color: #28A745; }
.kpi-card.orange { border-left-color: #FD7E14; }
.kpi-card.purple { border-left-color: #6F42C1; }
.kpi-card.teal   { border-left-color: #20C997; }
.kpi-card.red    { border-left-color: #DC3545; }
.kpi-icon  { font-size: 1.6rem; margin-bottom: 8px; }
.kpi-label { font-size: 0.78rem; font-weight: 600; color: var(--text-sub);
             text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
.kpi-value { font-size: 1.7rem; font-weight: 700; color: var(--text-main); line-height: 1.1; }
.kpi-delta { font-size: 0.78rem; color: #28A745; margin-top: 4px; }

/* ── Section cards ─────────────────────────────────────────────────── */
.section-card {
    background: var(--bg-card);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: var(--shadow);
    transition: box-shadow 0.2s;
}
.section-card:hover { box-shadow: var(--shadow-hover); }
.section-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--primary);
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 2px solid var(--border);
}

/* ── Quality score badge ───────────────────────────────────────────── */
.quality-score {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 90px; height: 90px;
    border-radius: 50%;
    font-size: 1.5rem;
    font-weight: 800;
    color: white;
    box-shadow: 0 4px 14px rgba(0,0,0,0.2);
}
.quality-score.excellent { background: linear-gradient(135deg,#28A745,#20C997); }
.quality-score.good      { background: linear-gradient(135deg,#2E86AB,#17A2B8); }
.quality-score.fair      { background: linear-gradient(135deg,#FFC107,#FD7E14); }
.quality-score.poor      { background: linear-gradient(135deg,#DC3545,#C82333); }

/* ── Table enhancements ────────────────────────────────────────────── */
[data-testid="stDataFrame"] { border-radius: var(--radius-sm) !important; }

/* ── Footer ────────────────────────────────────────────────────────── */
.app-footer {
    text-align: center;
    padding: 20px;
    margin-top: 32px;
    color: var(--text-sub);
    font-size: 0.82rem;
    border-top: 1px solid var(--border);
}

/* ── Buttons ───────────────────────────────────────────────────────── */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(30,58,95,0.2) !important;
}

/* ── Tabs ──────────────────────────────────────────────────────────── */
[data-baseweb="tab-list"] {
    background: transparent !important;
    gap: 4px;
}
[data-baseweb="tab"] {
    border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
    transition: background 0.15s !important;
}

/* ── Info / success banners ────────────────────────────────────────── */
[data-testid="stAlert"] {
    border-radius: var(--radius-sm) !important;
}

/* ── Chips (ask data) ──────────────────────────────────────────────── */
.chip-btn > button {
    background: rgba(30,58,95,0.06) !important;
    border: 1px solid var(--border) !important;
    color: var(--primary) !important;
    font-size: 0.82rem !important;
    padding: 6px 12px !important;
    border-radius: 20px !important;
    transition: all 0.2s !important;
}
.chip-btn > button:hover {
    background: var(--accent) !important;
    color: white !important;
    border-color: var(--accent) !important;
    transform: translateY(-1px) !important;
}
</style>
"""


def inject_styles():
    """Call this once at the top of app.py to apply global styles."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "") -> None:
    """Render a gradient page header."""
    import streamlit as st
    sub_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f'<div class="page-header"><h1>{title}</h1>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def section_card(title: str, body_html: str) -> None:
    """Render a content card with a section title."""
    import streamlit as st
    st.markdown(
        f'<div class="section-card"><div class="section-title">{title}</div>{body_html}</div>',
        unsafe_allow_html=True,
    )


def footer() -> None:
    """Render the app-wide footer."""
    import streamlit as st
    st.markdown(
        '<div class="app-footer">'
        'Developed using <strong>Python</strong>, <strong>Pandas</strong>, '
        '<strong>Plotly</strong> and <strong>Streamlit</strong>'
        '</div>',
        unsafe_allow_html=True,
    )

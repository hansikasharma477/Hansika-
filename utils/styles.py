"""
Global CSS injected once at app startup.
Defines colour tokens, card styles, sidebar, KPI grid, and footer.
"""

GLOBAL_CSS = """
<style>
/* ── Design tokens ─────────────────────────────────────────────────── */
:root {
    --c-primary:    #1E3A5F;
    --c-accent:     #2E86AB;
    --c-success:    #28A745;
    --c-warning:    #FFC107;
    --c-danger:     #DC3545;
    --c-bg:         #F0F4F8;
    --c-card:       #FFFFFF;
    --c-text:       #1A1A2E;
    --c-muted:      #5A6474;
    --c-border:     #E2E8F0;
    --shadow-sm:    0 1px 4px rgba(0,0,0,0.06);
    --shadow-md:    0 2px 12px rgba(0,0,0,0.08);
    --shadow-lg:    0 6px 24px rgba(30,58,95,0.14);
    --radius:       12px;
    --radius-sm:    8px;
    --transition:   0.2s ease;
}

/* ── Page background ────────────────────────────────────────────────── */
.stApp { background-color: var(--c-bg); }

/* ── Sidebar ────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(165deg, #1E3A5F 0%, #16213E 100%);
    border-right: none !important;
}
[data-testid="stSidebar"] * { color: #E8EEF4 !important; }
[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.07);
    border-radius: var(--radius-sm);
    padding: 9px 14px;
    margin: 3px 0;
    transition: background var(--transition);
    display: block;
    cursor: pointer;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.16) !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.10) !important; }
[data-testid="stSidebar"] .stDownloadButton button {
    background: rgba(46,134,171,0.75) !important;
    border: 1px solid rgba(255,255,255,0.18) !important;
    color: white !important;
    border-radius: var(--radius-sm) !important;
    transition: all var(--transition) !important;
}
[data-testid="stSidebar"] .stDownloadButton button:hover {
    background: #2E86AB !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(0,0,0,0.28) !important;
}

/* ── Page header banner ─────────────────────────────────────────────── */
.page-header {
    background: linear-gradient(135deg, #1E3A5F 0%, #2E86AB 100%);
    border-radius: var(--radius);
    padding: 26px 30px;
    margin-bottom: 22px;
    box-shadow: var(--shadow-md);
}
.page-header h1 { color:#FFF !important; font-size:1.75rem; font-weight:700; margin:0 0 3px; }
.page-header p  { color:rgba(255,255,255,0.76) !important; font-size:0.93rem; margin:0; }

/* ── KPI cards ──────────────────────────────────────────────────────── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
    gap: 14px;
    margin-bottom: 22px;
}
.kpi-card {
    background: var(--c-card);
    border-radius: var(--radius);
    padding: 18px 20px 16px;
    box-shadow: var(--shadow-md);
    border-left: 4px solid var(--c-accent);
    transition: transform var(--transition), box-shadow var(--transition);
    cursor: default;
}
.kpi-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }
.kpi-card.blue   { border-left-color: #2E86AB; }
.kpi-card.green  { border-left-color: #28A745; }
.kpi-card.orange { border-left-color: #FD7E14; }
.kpi-card.purple { border-left-color: #6F42C1; }
.kpi-card.teal   { border-left-color: #20C997; }
.kpi-card.red    { border-left-color: #DC3545; }
.kpi-card.gold   { border-left-color: #FFC107; }
.kpi-icon  { font-size:1.5rem; margin-bottom:7px; }
.kpi-label { font-size:0.73rem; font-weight:600; color:var(--c-muted);
             text-transform:uppercase; letter-spacing:0.06em; margin-bottom:3px; }
.kpi-value { font-size:1.6rem; font-weight:700; color:var(--c-text); line-height:1.1; }
.kpi-delta { font-size:0.77rem; margin-top:5px; }
.kpi-delta.up   { color: #28A745; }
.kpi-delta.down { color: #DC3545; }
.kpi-delta.flat { color: #6C757D; }

/* ── Generic section card ───────────────────────────────────────────── */
.section-card {
    background: var(--c-card);
    border-radius: var(--radius);
    padding: 22px 24px;
    margin-bottom: 18px;
    box-shadow: var(--shadow-md);
    transition: box-shadow var(--transition);
}
.section-card:hover { box-shadow: var(--shadow-lg); }
.section-title {
    font-size:1.0rem; font-weight:700; color:var(--c-primary);
    margin-bottom:14px; padding-bottom:9px;
    border-bottom:2px solid var(--c-border);
}

/* ── Analytics answer card ──────────────────────────────────────────── */
.answer-card {
    background: var(--c-card);
    border-radius: var(--radius);
    border-left: 5px solid var(--c-accent);
    padding: 20px 24px;
    margin: 14px 0;
    box-shadow: var(--shadow-md);
}
.answer-card .ac-section { margin-bottom: 14px; }
.answer-card .ac-section:last-child { margin-bottom: 0; }
.answer-card .ac-label {
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.09em;
    text-transform: uppercase; color: var(--c-accent); margin-bottom: 4px;
}
.answer-card .ac-content { font-size: 0.97rem; color: var(--c-text); line-height: 1.55; }
.answer-card .ac-highlight {
    font-size: 1.25rem; font-weight: 700; color: var(--c-primary);
}
.answer-card.green { border-left-color: #28A745; }
.answer-card.orange{ border-left-color: #FD7E14; }
.answer-card.purple{ border-left-color: #6F42C1; }

/* ── Quality score badge ────────────────────────────────────────────── */
.quality-score {
    display:inline-flex; align-items:center; justify-content:center;
    width:88px; height:88px; border-radius:50%;
    font-size:1.4rem; font-weight:800; color:white;
    box-shadow: 0 4px 16px rgba(0,0,0,0.18);
}
.quality-score.excellent { background: linear-gradient(135deg,#28A745,#20C997); }
.quality-score.good      { background: linear-gradient(135deg,#2E86AB,#17A2B8); }
.quality-score.fair      { background: linear-gradient(135deg,#FFC107,#FD7E14); }
.quality-score.poor      { background: linear-gradient(135deg,#DC3545,#C82333); }

/* ── Insight box ────────────────────────────────────────────────────── */
.insight-box {
    background: linear-gradient(135deg,rgba(30,58,95,0.05),rgba(46,134,171,0.07));
    border: 1px solid rgba(46,134,171,0.2);
    border-radius: var(--radius-sm);
    padding: 14px 18px;
    margin: 12px 0;
    font-size: 0.9rem;
    color: var(--c-text);
    line-height: 1.5;
}
.insight-box .ib-title {
    font-size:0.72rem; font-weight:700; text-transform:uppercase;
    letter-spacing:0.07em; color:var(--c-accent); margin-bottom:6px;
}

/* ── Buttons ────────────────────────────────────────────────────────── */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    transition: all var(--transition) !important;
    font-weight: 500 !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(30,58,95,0.18) !important;
}
[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg,#1E3A5F,#2E86AB) !important;
    border: none !important;
    color: white !important;
}

/* ── Tabs ───────────────────────────────────────────────────────────── */
[data-baseweb="tab-list"] { background:transparent !important; gap:4px; }
[data-baseweb="tab"] {
    border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
    transition: background var(--transition) !important;
}

/* ── Alerts ─────────────────────────────────────────────────────────── */
[data-testid="stAlert"] { border-radius: var(--radius-sm) !important; }

/* ── DataFrames ─────────────────────────────────────────────────────── */
[data-testid="stDataFrame"] { border-radius: var(--radius-sm) !important; }

/* ── Chip buttons ───────────────────────────────────────────────────── */
.chip-btn > button {
    background: rgba(30,58,95,0.05) !important;
    border: 1px solid var(--c-border) !important;
    color: var(--c-primary) !important;
    font-size: 0.82rem !important;
    border-radius: 20px !important;
    padding: 5px 12px !important;
    transition: all var(--transition) !important;
    white-space: nowrap;
}
.chip-btn > button:hover {
    background: var(--c-accent) !important;
    color: white !important;
    border-color: var(--c-accent) !important;
    transform: translateY(-1px) !important;
}

/* ── Footer ─────────────────────────────────────────────────────────── */
.app-footer {
    text-align: center;
    padding: 18px 20px;
    margin-top: 36px;
    color: var(--c-muted);
    font-size: 0.82rem;
    border-top: 1px solid var(--c-border);
    line-height: 1.5;
}
</style>
"""


def inject_styles() -> None:
    """Inject global CSS into the Streamlit app. Call once in app.py."""
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "") -> None:
    """Render a full-width gradient page header."""
    import streamlit as st
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f'<div class="page-header"><h1>{title}</h1>{sub}</div>',
        unsafe_allow_html=True,
    )


def section_card_open(title: str) -> None:
    """Open a section card div with a title bar."""
    import streamlit as st
    st.markdown(
        f'<div class="section-card"><div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )


def section_card_close() -> None:
    import streamlit as st
    st.markdown("</div>", unsafe_allow_html=True)


def insight_box(title: str, body: str) -> None:
    """Render a highlighted insight box."""
    import streamlit as st
    st.markdown(
        f'<div class="insight-box">'
        f'  <div class="ib-title">{title}</div>'
        f'  {body}'
        f'</div>',
        unsafe_allow_html=True,
    )


def footer() -> None:
    """Render the app footer."""
    import streamlit as st
    st.markdown(
        '<div class="app-footer">'
        '© 2026 Data Insights Hub | Analytics &amp; Reporting Platform'
        '</div>',
        unsafe_allow_html=True,
    )

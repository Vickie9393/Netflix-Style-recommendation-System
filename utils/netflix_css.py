import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os

# ============================================================
#  NETFLIX MASTER THEME — inject on every page
# ============================================================

NETFLIX_RED   = "#E50914"
NETFLIX_DARK  = "#141414"

NETFLIX_CSS = """
<style>

/* ── FONTS ─────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── RESET & ROOT ───────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; }

:root {
    --red:     #E50914;
    --red-dk:  #B20710;
    --red-glow:rgba(229,9,20,.55);
    --bg:      #141414;
    --bg2:     #1c1c1c;
    --bg3:     #242424;
    --surface: rgba(255,255,255,.04);
    --border:  rgba(255,255,255,.10);
    --text:    #e5e5e5;
    --muted:   #808080;
    --white:   #ffffff;
    --radius:  14px;
    --shadow:  0 8px 32px rgba(0,0,0,.55);
}

/* ── MAIN APP BACKGROUND ────────────────────────────────────── */
.stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif !important;
}

/* ── HIDE STREAMLIT CHROME (KEEP HEADER TRANSPARENT FOR SIDEBAR TOGGLE) ── */
#MainMenu,
footer,
[data-testid="stDecoration"],
[data-testid="stStatusWidget"] { visibility: hidden !important; }

header[data-testid="stHeader"] {
    background: transparent !important;
}
header[data-testid="stHeader"] * {
    color: var(--text) !important;
}

/* ── SCROLLBAR ──────────────────────────────────────────────── */
::-webkit-scrollbar            { width: 8px; height: 8px; }
::-webkit-scrollbar-track      { background: #111; }
::-webkit-scrollbar-thumb      { background: var(--red); border-radius: 20px; }
::-webkit-scrollbar-thumb:hover{ background: var(--red-dk); }

/* ── SIDEBAR ────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0d0d 0%, #141414 100%) !important;
    border-right: 2px solid var(--red) !important;
}
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--red) !important;
    font-weight: 700;
    letter-spacing: .5px;
}

/* Sidebar navigation items */
[data-testid="stSidebarNav"] {
    padding-top: 10px !important;
}
[data-testid="stSidebarNav"] a,
[data-testid="stSidebarNavLink"] {
    border-radius: 10px !important;
    padding: 10px 14px !important;
    margin: 3px 8px !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    transition: background .2s, color .2s !important;
    text-decoration: none !important;
}
[data-testid="stSidebarNav"] a:hover,
[data-testid="stSidebarNavLink"]:hover {
    background: rgba(229,9,20,.18) !important;
    color: #ffffff !important;
}
[data-testid="stSidebarNav"] a[aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] {
    background: rgba(229,9,20,.3) !important;
    border-left: 4px solid var(--red) !important;
    color: #ffffff !important;
}

/* ── HEADINGS ───────────────────────────────────────────────── */
h1 {
    color: var(--white) !important;
    font-size: clamp(26px, 4vw, 42px) !important;
    font-weight: 800 !important;
    letter-spacing: -.5px;
    line-height: 1.1;
}
h1 span.red { color: var(--red); }
h2 { color: var(--white) !important; font-weight: 700 !important; }
h3 { color: #cccccc !important; font-weight: 600 !important; }
h4, h5, h6 { color: var(--muted) !important; font-weight: 500 !important; }

p, li, label, .stMarkdown {
    color: var(--text) !important;
    line-height: 1.7;
}

/* ── NETFLIX LOGO HEADER ────────────────────────────────────── */
.netflix-wordmark {
    font-size: 52px;
    font-weight: 900;
    color: var(--red);
    letter-spacing: -3px;
    font-family: 'Inter', sans-serif;
    text-shadow: 0 4px 24px rgba(229,9,20,.4);
    line-height: 1;
}

/* ── PAGE HERO BANNER ───────────────────────────────────────── */
.page-hero {
    background: linear-gradient(135deg, #1a0000 0%, #2a0a0a 40%, #141414 100%);
    border: 1px solid rgba(229,9,20,.2);
    border-radius: var(--radius);
    padding: 28px 32px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.page-hero::before {
    content: '';
    position: absolute;
    top: -40%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(229,9,20,.12) 0%, transparent 70%);
    pointer-events: none;
}
.page-hero h1 { margin: 0 0 6px !important; }
.page-hero p  { color: var(--muted) !important; margin: 0; font-size: 15px; }

/* ── KPI / METRIC CARDS ─────────────────────────────────────── */
div[data-testid="metric-container"] {
    background: var(--bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 20px 22px !important;
    box-shadow: var(--shadow) !important;
    transition: transform .25s, border-color .25s, box-shadow .25s !important;
    position: relative;
    overflow: hidden;
}
div[data-testid="metric-container"]::before {
    content: '';
    position: absolute;
    bottom: 0; left: 0;
    width: 100%; height: 3px;
    background: linear-gradient(90deg, var(--red), transparent);
}
div[data-testid="metric-container"]:hover {
    transform: translateY(-4px) !important;
    border-color: var(--red) !important;
    box-shadow: 0 12px 40px rgba(229,9,20,.22) !important;
}
[data-testid="stMetricLabel"]  { color: var(--muted)  !important; font-size: 13px !important; font-weight: 500 !important; }
[data-testid="stMetricValue"]  { color: var(--white)  !important; font-size: 28px !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"]  { color: #46d369 !important; }

/* ── BUTTONS ────────────────────────────────────────────────── */
.stButton > button {
    background: var(--red) !important;
    color: var(--white) !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 12px 28px !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    letter-spacing: .3px;
    cursor: pointer !important;
    transition: background .2s, transform .2s, box-shadow .2s !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: var(--red-dk) !important;
    transform: scale(1.02) !important;
    box-shadow: 0 0 20px var(--red-glow) !important;
}
.stButton > button:active { transform: scale(.98) !important; }

/* Download button */
.stDownloadButton > button {
    background: transparent !important;
    color: var(--white) !important;
    border: 2px solid var(--red) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    width: 100% !important;
    transition: background .2s, box-shadow .2s !important;
}
.stDownloadButton > button:hover {
    background: var(--red) !important;
    box-shadow: 0 0 16px var(--red-glow) !important;
}

/* ── INPUTS ─────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea textarea {
    background: var(--bg3) !important;
    color: var(--white) !important;
    border: 1px solid rgba(255,255,255,.15) !important;
    border-radius: 10px !important;
    padding: 12px 16px !important;
    font-size: 15px !important;
    transition: border-color .2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: var(--red) !important;
    box-shadow: 0 0 0 2px rgba(229,9,20,.25) !important;
    outline: none !important;
}
.stTextInput label, .stTextArea label,
.stNumberInput label, .stSelectbox label,
.stMultiSelect label, .stSlider label {
    color: var(--muted) !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    letter-spacing: .4px;
    text-transform: uppercase;
}

/* Selectbox / multiselect */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: var(--bg3) !important;
    border: 1px solid rgba(255,255,255,.15) !important;
    border-radius: 10px !important;
    color: var(--white) !important;
}
.stSelectbox > div > div:focus-within,
.stMultiSelect > div > div:focus-within {
    border-color: var(--red) !important;
}

/* Slider */
[data-testid="stSlider"] .rc-slider-track { background: var(--red) !important; }
[data-testid="stSlider"] .rc-slider-handle {
    border-color: var(--red) !important;
    background: var(--red) !important;
    box-shadow: 0 0 8px var(--red-glow) !important;
}

/* ── DATAFRAME / TABLE ──────────────────────────────────────── */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: var(--bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden !important;
}
thead tr th {
    background: rgba(229,9,20,.15) !important;
    color: var(--white) !important;
    font-weight: 700 !important;
    border-bottom: 1px solid var(--red) !important;
}
tbody tr td { color: var(--text) !important; }
tbody tr:hover td { background: rgba(229,9,20,.06) !important; }

/* ── ALERTS ──────────────────────────────────────────────────── */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    border-left-width: 4px !important;
}

/* ── DIVIDER ────────────────────────────────────────────────── */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 28px 0 !important;
}

/* ── EXPANDER ───────────────────────────────────────────────── */
details {
    background: var(--bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 6px 16px !important;
}

/* ── PLOTLY CHARTS ──────────────────────────────────────────── */
.js-plotly-plot { border-radius: var(--radius) !important; overflow: hidden; }

/* ── NETFLIX CARD (used only in raw st.markdown contexts) ─── */
.nf-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 22px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
    transition: transform .25s, border-color .25s, box-shadow .25s;
}
.nf-card::after {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: var(--red);
    border-radius: 4px 0 0 4px;
}
.nf-card:hover {
    transform: translateY(-4px);
    border-color: rgba(229,9,20,.5);
    box-shadow: 0 12px 40px rgba(0,0,0,.6);
}
.nf-card h3 { color: var(--white) !important; margin: 0 0 8px !important; font-size: 17px !important; }
.nf-card .meta { color: var(--muted) !important; font-size: 13px !important; }
.nf-card .rating {
    display: inline-block;
    background: rgba(229,9,20,.15);
    color: var(--red) !important;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 700;
    border: 1px solid rgba(229,9,20,.3);
}
.nf-card .badge {
    display: inline-block;
    background: rgba(255,255,255,.07);
    color: var(--text) !important;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 12px;
    margin-left: 6px;
}

/* ── SECTION LABEL ──────────────────────────────────────────── */
.section-label {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--red) !important;
    margin-bottom: 6px;
}

/* ── TAG / PILL ─────────────────────────────────────────────── */
.nf-tag {
    display: inline-block;
    background: rgba(229,9,20,.12);
    color: var(--red) !important;
    border: 1px solid rgba(229,9,20,.3);
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 12px;
    font-weight: 600;
    margin: 3px 3px 3px 0;
}

/* ── PROGRESS BAR ───────────────────────────────────────────── */
.stProgress > div > div {
    background: var(--red) !important;
}

/* ── TABS ───────────────────────────────────────────────────── */
[data-testid="stTabs"] button {
    color: var(--muted) !important;
    font-weight: 600 !important;
    border-bottom: 2px solid transparent !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--white) !important;
    border-bottom: 2px solid var(--red) !important;
}

/* ── CAPTION ────────────────────────────────────────────────── */
.stCaption, small { color: var(--muted) !important; font-size: 12px !important; }

/* ── FOOTER ─────────────────────────────────────────────────── */
.nf-footer {
    text-align: center;
    padding: 40px 20px 20px;
    color: var(--muted);
    font-size: 13px;
    border-top: 1px solid var(--border);
    margin-top: 40px;
}
.nf-footer .wordmark {
    font-size: 28px;
    font-weight: 900;
    color: var(--red);
    letter-spacing: -1px;
    display: block;
    margin-bottom: 6px;
}

/* ── SIDEBAR NAV ITEMS ──────────────────────────────────────── */
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: 10px !important;
    padding: 8px 14px !important;
    margin: 2px 8px !important;
    transition: background .2s !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    background: rgba(229,9,20,.15) !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background: rgba(229,9,20,.25) !important;
    border-left: 3px solid var(--red) !important;
}

/* ── GLOW STAT CARD ──────────────────────────────────────────── */
.stat-glow {
    background: linear-gradient(135deg, rgba(229,9,20,.15) 0%, rgba(28,28,28,1) 100%);
    border: 1px solid rgba(229,9,20,.3);
    border-radius: 14px;
    padding: 22px 24px;
    text-align: center;
    transition: transform .2s, box-shadow .2s;
}
.stat-glow:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 32px rgba(229,9,20,.25);
}
.stat-glow .stat-num {
    font-size: 36px; font-weight: 900; color: #fff;
    line-height: 1;
}
.stat-glow .stat-label {
    font-size: 12px; color: #808080; letter-spacing: 1px;
    text-transform: uppercase; margin-top: 4px;
}

</style>
"""


def inject_netflix_css():
    """Call this at the top of every page (after set_page_config)."""
    st.markdown(NETFLIX_CSS, unsafe_allow_html=True)


def netflix_logo_sidebar():
    """Render Netflix-style wordmark + tagline in the sidebar."""
    st.sidebar.markdown(
        """
        <div style="padding:14px 8px 4px;">
          <div style="font-size:34px;font-weight:900;color:#E50914;
                      letter-spacing:-1.5px;line-height:1;font-family:Inter,sans-serif;">
            NETFLIX
          </div>
          <div style="font-size:11px;color:#808080;letter-spacing:2px;
                      text-transform:uppercase;margin-top:2px;">
            Recommendation System
          </div>
        </div>
        <hr style="border:none;border-top:1px solid rgba(229,9,20,.3);margin:12px 0 8px;">
        """,
        unsafe_allow_html=True
    )


def page_hero(title: str, subtitle: str = ""):
    """Render a branded page hero banner."""
    subtitle_html = f'<p>{subtitle}</p>' if subtitle else ''
    st.markdown(
        f"""
        <div class="page-hero">
          <h1>{title}</h1>
          {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def nf_card(title: str, rating: float, year: int,
            genre: str, description: str, content_type: str = "", poster_url: str = ""):
    """Render a styled Netflix-style content card using st.components.v1.html so HTML always renders."""
    from utils.tmdb_poster import fetch_poster

    if not poster_url:
        poster_url = fetch_poster(title, year)

    description = str(description) if description and str(description) != 'nan' else 'No description available.'
    desc_short = description[:160] + "…" if len(description) > 160 else description
    genre_str = str(genre) if genre and str(genre) != 'nan' else 'N/A'
    clean_title = str(title).replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
    type_html = f'<span class="nfc-badge">{content_type}</span>' if content_type else ''
    # Escape description for HTML
    desc_safe = desc_short.replace('<', '&lt;').replace('>', '&gt;')
    genre_safe = genre_str.replace('<', '&lt;').replace('>', '&gt;')

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: transparent; font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif; }}
  .nfc {{
    background: #1c1c1c;
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 14px;
    overflow: hidden;
    position: relative;
    transition: transform .25s, border-color .25s, box-shadow .25s;
  }}
  .nfc::before {{
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: #E50914;
    border-radius: 4px 0 0 4px;
    z-index: 2;
  }}
  .nfc:hover {{
    transform: translateY(-3px);
    border-color: rgba(229,9,20,.5);
    box-shadow: 0 12px 36px rgba(0,0,0,.7);
  }}
  .nfc-img {{
    width: 100%; height: 260px; overflow: hidden;
    background: #1a1a1a;
    border-bottom: 1px solid rgba(229,9,20,.2);
  }}
  .nfc-img img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .nfc-body {{ padding: 14px 18px 16px 22px; }}
  .nfc-title {{ color:#fff; font-size:15px; font-weight:700; margin-bottom:8px; line-height:1.3; }}
  .nfc-meta {{ margin-bottom:7px; }}
  .nfc-rating {{
    display:inline-block; background:rgba(229,9,20,.15);
    color:#E50914; padding:2px 10px; border-radius:20px;
    font-size:12px; font-weight:700; border:1px solid rgba(229,9,20,.3);
  }}
  .nfc-badge {{
    display:inline-block; background:rgba(255,255,255,.07);
    color:#e5e5e5; padding:2px 9px; border-radius:20px;
    font-size:11px; margin-left:5px;
  }}
  .nfc-genre {{ color:#808080; font-size:12px; margin-bottom:6px; }}
  .nfc-desc {{ color:#aaa; font-size:12px; line-height:1.5; }}
</style>
</head>
<body>
  <div class="nfc">
    <div class="nfc-img">
      <img src="{poster_url}" alt="{clean_title}"
           onerror="this.onerror=null;this.parentNode.style.background='#1f0505';" />
    </div>
    <div class="nfc-body">
      <div class="nfc-title">{clean_title}</div>
      <div class="nfc-meta">
        <span class="nfc-rating">⭐ {rating}</span>
        <span class="nfc-badge">📅 {year}</span>
        {type_html}
      </div>
      <div class="nfc-genre">{genre_safe}</div>
      <div class="nfc-desc">{desc_safe}</div>
    </div>
  </div>
</body>
</html>"""

    components.html(html, height=415, scrolling=False)


def section_label(text: str):
    """Render a small Netflix-style section label."""
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def nf_footer():
    """Render site footer."""
    st.markdown(
        """
        <div class="nf-footer">
          <span class="wordmark">NETFLIX</span>
          Recommendation System &nbsp;•&nbsp;
          Built with Python &amp; Streamlit &nbsp;•&nbsp;
          &copy; 2026
        </div>
        """,
        unsafe_allow_html=True
    )

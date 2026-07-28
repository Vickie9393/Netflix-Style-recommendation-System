import streamlit as st
import sys, os

st.set_page_config(
    page_title="About · Netflix RS",
    page_icon="ℹ️",
    layout="wide",
    initial_sidebar_state="expanded"
)


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

df = load_data()
page_hero("ℹ️ About This Project", "Learn about the technology, methodology, and features of the Netflix Recommendation System.")

# Netflix wordmark
st.markdown(
    """
<div style="text-align:center;padding:40px 0 20px;">
      <div style="font-size:72px;font-weight:900;color:#E50914;letter-spacing:-4px;text-shadow:0 4px 32px rgba(229,9,20,.5);">NETFLIX</div>
      <div style="font-size:14px;color:#808080;letter-spacing:3px;text-transform:uppercase;margin-top:4px;">Recommendation System</div>
      <div style="font-size:13px;color:#555;margin-top:8px;">Powered by Machine Learning &amp; Data Analytics · Built with Python &amp; Streamlit</div>
    </div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("System Stats")
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎬 Total Titles",  f"{len(df):,}")
c2.metric("🎥 Movies",        f"{len(df[df['type']=='Movie']):,}")
c3.metric("📺 TV Shows",      f"{len(df[df['type']=='TV Show']):,}")
c4.metric("📋 Features",      f"{len(df.columns)}")
st.markdown("---")

section_label("Project Description")
st.markdown(
    """
<div class="nf-card"><h3>🎬 What is this?</h3>
      <p style="color:#aaa;font-size:15px;line-height:1.8;">
        The <strong style="color:#E50914;">Netflix Recommendation System</strong> is a full-stack
        data science application built with <strong>Python</strong> and <strong>Streamlit</strong>.
        It provides intelligent content recommendations, deep exploratory data analysis,
        advanced analytics, and a polished Netflix-inspired user interface.
      </p>
      <p style="color:#aaa;font-size:15px;line-height:1.8;margin-top:12px;">
        The system uses <strong>TF-IDF vectorization</strong> combined with
        <strong>cosine similarity</strong> on a sparse feature matrix derived from movie metadata
        (description, genres, cast, director, keywords) to surface the most similar content
        for any selected title.
      </p>
    </div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("Application Pages")
pages = [
    ("🏠","Home","Landing page with KPI metrics, trending chart, featured title, and genre breakdown."),
    ("🔍","Search","Advanced multi-filter search by title, genre, country, language, year, and rating."),
    ("🎯","Recommendation","ML-powered content-based recommendations using TF-IDF cosine similarity."),
    ("📊","EDA","Exploratory Data Analysis with distributions, scatter plots, and correlation matrix."),
    ("📈","Analysis","Advanced analytics with director/actor charts, popularity heatmaps, and insights."),
    ("⚖️","Compare","Side-by-side title comparison with radar chart, bar chart, and verdict panel."),
    ("📄","Report","Full report generation with CSV, Excel, and branded PDF export."),
    ("ℹ️","About","This page — project overview, tech stack, ML pipeline, and features."),
]
cols = st.columns(2)
for i, (icon, name, desc) in enumerate(pages):
    with cols[i % 2]:
        st.markdown(f"""
<div class="nf-card"><h3>{icon} {name}</h3><div class="meta">{desc}</div></div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("Technology Stack")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("""
<div class="nf-card"><h3>🐍 Core Python</h3>
      <div class="meta" style="line-height:2.4;">🌐 Streamlit — Web UI<br>🐼 Pandas — Data manipulation<br>🔢 NumPy — Numerical computing<br>📊 Plotly — Interactive charts<br>📄 ReportLab — PDF generation<br>📋 OpenPyXL — Excel export</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown("""
<div class="nf-card"><h3>🤖 Machine Learning</h3>
      <div class="meta" style="line-height:2.4;">🔤 TF-IDF Vectorizer<br>📐 Cosine Similarity<br>🗂 Sparse Matrix (CSR format)<br>🎯 Content-Based Filtering<br>🔍 Feature extraction from text<br>⚡ On-the-fly similarity search</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""
<div class="nf-card"><h3>📁 Data Sources</h3>
      <div class="meta" style="line-height:2.4;">🎬 Netflix Movies CSV (up to 2025)<br>📺 Netflix TV Shows CSV (up to 2025)<br>📦 Pre-built TF-IDF dictionary<br>🗜 Sparse feature vectors PKL<br>🔗 Merged + deduplicated dataset<br>📊 {len(df):,} total titles</div>
    </div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("How the Recommendation Engine Works")
st.markdown(
    """
<div class="nf-card"><h3>🔬 ML Pipeline</h3>
      <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:16px;text-align:center;">
        <div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.2);border-radius:10px;padding:14px 8px;">
          <div style="font-size:24px;">📝</div><div style="font-size:12px;color:#E50914;font-weight:700;margin-top:6px;">1. Text</div>
          <div style="font-size:11px;color:#808080;margin-top:4px;">Description + Genres + Cast + Tags</div>
        </div>
        <div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.2);border-radius:10px;padding:14px 8px;">
          <div style="font-size:24px;">🔤</div><div style="font-size:12px;color:#E50914;font-weight:700;margin-top:6px;">2. TF-IDF</div>
          <div style="font-size:11px;color:#808080;margin-top:4px;">Tokenize &amp; weight by frequency</div>
        </div>
        <div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.2);border-radius:10px;padding:14px 8px;">
          <div style="font-size:24px;">🗂</div><div style="font-size:12px;color:#E50914;font-weight:700;margin-top:6px;">3. Sparse Matrix</div>
          <div style="font-size:11px;color:#808080;margin-top:4px;">32,000 × 5,000 feature vectors</div>
        </div>
        <div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.2);border-radius:10px;padding:14px 8px;">
          <div style="font-size:24px;">📐</div><div style="font-size:12px;color:#E50914;font-weight:700;margin-top:6px;">4. Cosine Similarity</div>
          <div style="font-size:11px;color:#808080;margin-top:4px;">Compute similarity scores</div>
        </div>
        <div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.2);border-radius:10px;padding:14px 8px;">
          <div style="font-size:24px;">🎯</div><div style="font-size:12px;color:#E50914;font-weight:700;margin-top:6px;">5. Rank &amp; Return</div>
          <div style="font-size:11px;color:#808080;margin-top:4px;">Top-N most similar titles</div>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("Feature Checklist")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown("""
<div class="nf-card"><h3>✅ What's Included</h3>
      <div class="meta" style="line-height:2.4;">
        ✅ Netflix-branded dark UI<br>✅ Multi-page Streamlit app<br>✅ ML content recommendations<br>✅ Advanced search &amp; filtering<br>✅ Interactive Plotly charts<br>✅ PDF / Excel / CSV exports<br>✅ Session-based watchlist<br>✅ Side-by-side comparison<br>✅ EDA with full statistics<br>✅ Business insight panels
      </div></div>""", unsafe_allow_html=True)
with col_b:
    st.markdown("""
<div class="nf-card"><h3>🎨 UI Highlights</h3>
      <div class="meta" style="line-height:2.4;">
        🔴 Netflix red (#E50914) branding<br>🌑 Deep dark background (#141414)<br>✨ Hover animations on cards<br>📊 Red-accented metric cards<br>🔴 Netflix-style sidebar nav<br>💎 Glassmorphism-inspired cards<br>🖋 Inter font typography<br>📱 Wide responsive layout<br>🎠 Custom scrollbar styling<br>🏷️ Tag/pill &amp; badge components
      </div></div>""", unsafe_allow_html=True)
st.markdown("---")

st.markdown(
    f"""
<div style="text-align:center;padding:20px;background:rgba(229,9,20,.05);border:1px solid rgba(229,9,20,.15);border-radius:14px;margin-bottom:20px;">
      <div style="font-size:13px;color:#555;">Built with ❤️ using</div>
      <div style="font-size:15px;color:#e5e5e5;margin-top:6px;">Python · Streamlit · Pandas · Plotly · Scikit-Learn · ReportLab</div>
      <div style="font-size:12px;color:#555;margin-top:8px;">Dataset: {len(df):,} Netflix titles (Movies + TV Shows) up to 2025</div>
    </div>""", unsafe_allow_html=True)

nf_footer()

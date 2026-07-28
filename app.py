import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os

# 1. Page Configuration (MUST BE FIRST STREAMLIT COMMAND)
st.set_page_config(
    page_title="Netflix Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, nf_card, section_label, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

# Session state
if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

# Load dataset
df = load_data()

# Sidebar
netflix_logo_sidebar()

st.sidebar.markdown(
    f"""
<div style="background:rgba(229,9,20,.08);border:1px solid rgba(229,9,20,.25);
            border-radius:12px;padding:12px 14px;margin-top:12px;">
  <div style="font-size:10px;color:#808080;letter-spacing:1px;
              text-transform:uppercase;margin-bottom:6px;">Dataset Loaded</div>
  <div style="color:#e5e5e5;font-size:14px;">
    📁 <strong style="color:#fff;">{len(df):,}</strong> total titles
  </div>
  <div style="color:#e5e5e5;font-size:14px;margin-top:2px;">
    🎥 <strong style="color:#fff;">{len(df[df['type']=='Movie']):,}</strong> movies
    &nbsp;|&nbsp;
    📺 <strong style="color:#fff;">{len(df[df['type']=='TV Show']):,}</strong> shows
  </div>
</div>
""",
    unsafe_allow_html=True
)

# Header
st.markdown(
    """
<div style="display:flex;align-items:center;gap:20px;margin-bottom:4px;">
  <div class="netflix-wordmark">NETFLIX</div>
  <div>
    <div style="font-size:13px;color:#808080;letter-spacing:2px;text-transform:uppercase;">
      Recommendation System
    </div>
    <div style="font-size:11px;color:#555;margin-top:2px;">
      Powered by Machine Learning &amp; Data Analytics
    </div>
  </div>
</div>
<p style="color:#808080;font-size:15px;margin:6px 0 24px;">
  Discover movies &amp; TV shows · Get AI recommendations · Explore trends &amp; reports
</p>
""",
    unsafe_allow_html=True
)

# Platform Overview KPIs
section_label("Platform Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎬 Total Titles",  f"{len(df):,}")
c2.metric("🎥 Movies",        f"{len(df[df['type']=='Movie']):,}")
c3.metric("📺 TV Shows",      f"{len(df[df['type']=='TV Show']):,}")
c4.metric("⭐ Avg Rating",    f"{df['vote_average'].mean():.2f}")

st.markdown("---")

from utils.tmdb_poster import fetch_poster

# Featured Title
section_label("Featured Title — #1 in Popularity")
featured = df.sort_values("popularity", ascending=False).iloc[0]

left, right = st.columns([2, 1])
with left:
    feat_poster = fetch_poster(featured['title'], int(featured['release_year']))
    st.markdown(
        f"""
<div class="nf-card">
  <div style="font-size:11px;color:#E50914;letter-spacing:1.5px;
              text-transform:uppercase;font-weight:700;margin-bottom:8px;">
    🔥 #1 Most Popular
  </div>
  <div style="width:100%;height:280px;overflow:hidden;border-radius:10px;margin-bottom:14px;background:#1a1a1a;">
    <img src="{feat_poster}" alt="{featured['title']}" style="width:100%;height:100%;object-fit:cover;"
         onerror="this.onerror=null;this.src='https://placehold.co/500x750/141414/E50914?text={featured['title'][:20]}';"/>
  </div>
  <h2 style="margin:0 0 10px;font-size:26px;">{featured['title']}</h2>
  <p style="color:#aaa;font-size:14px;line-height:1.6;">{str(featured['description'])[:220]}…</p>
  <div style="margin-top:12px;">
    <span class="rating">⭐ {round(featured['vote_average'],2)}</span>
    <span class="badge">📅 {int(featured['release_year'])}</span>
    <span class="badge">{featured['type']}</span>
  </div>
  <div style="color:#808080;font-size:13px;margin-top:10px;">🎭 {featured['genres']}</div>
</div>
""",
        unsafe_allow_html=True
    )
with right:
    st.metric("🔥 Popularity",  round(featured["popularity"], 2))
    st.metric("🗳️ Vote Count",  f"{int(featured['vote_count']):,}")
    st.metric("🌍 Country",     str(featured.get("country","N/A"))[:20])

st.markdown("---")

# Trending Now
section_label("Trending Now — Top 10")
trending = df.sort_values("popularity", ascending=False).head(10)

fig = px.bar(
    trending, x="popularity", y="title",
    orientation="h",
    color="vote_average",
    color_continuous_scale=[[0, "#2a0000"], [0.5, "#E50914"], [1, "#ff6b6b"]],
    text="vote_average",
    labels={"popularity": "Popularity Score", "title": ""}
)
fig.update_traces(textfont_color="white", textposition="inside")
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="#e5e5e5", coloraxis_showscale=False,
    margin=dict(l=0, r=0, t=10, b=10), height=380,
    xaxis=dict(showgrid=False, zeroline=False),
    yaxis=dict(showgrid=False)
)
st.plotly_chart(fig, width='stretch')

st.markdown("---")

# Content Distribution
left2, right2 = st.columns(2)

with left2:
    section_label("Content Split")
    fig2 = px.pie(
        df, names="type", hole=0.6,
        color_discrete_sequence=["#E50914", "#831010"]
    )
    fig2.update_traces(textinfo="percent+label",
                       marker=dict(line=dict(color="#141414", width=3)))
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", font_color="#e5e5e5",
        legend=dict(font=dict(color="#e5e5e5")),
        margin=dict(l=0, r=0, t=10, b=10), height=320
    )
    st.plotly_chart(fig2, width='stretch')

with right2:
    section_label("Top Genres")
    genre_series = (
        df["genres"].fillna("").astype(str).str.split(",").explode().str.strip()
        .pipe(lambda s: s[s != ""]).value_counts().head(8)
    )
    genre_total = int(genre_series.sum())
    for g, cnt in genre_series.items():
        cnt = int(cnt)
        pct = cnt / genre_total if genre_total > 0 else 0
        st.markdown(
            f"""
<div style="margin-bottom:10px;">
  <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
    <span style="font-size:14px;color:#e5e5e5;">{g}</span>
    <span style="font-size:13px;color:#808080;">{cnt:,}</span>
  </div>
  <div style="height:5px;background:#2a2a2a;border-radius:5px;overflow:hidden;">
    <div style="height:100%;width:{pct*100:.0f}%;background:#E50914;border-radius:5px;"></div>
  </div>
</div>
""",
            unsafe_allow_html=True
        )

st.markdown("---")

# Top Rated Table
section_label("Top Rated Titles")
top = df.sort_values("vote_average", ascending=False).head(10)
st.dataframe(top[["title","type","vote_average","release_year","genres"]], hide_index=True, width='stretch')

st.markdown("---")

# Surprise Me
section_label("🎲 Surprise Me")
if st.button("✨ Recommend a Random Title", key="home_surprise"):
    movie = df.sample(1).iloc[0]
    rand_poster = fetch_poster(movie["title"], int(movie["release_year"]))
    nf_card(movie["title"], round(movie["vote_average"], 2),
            int(movie["release_year"]), movie["genres"],
            movie["description"], movie["type"], poster_url=rand_poster)

st.markdown("---")

# Platform Features
section_label("Platform Features")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
<div class="nf-card">
  <h3>🔍 Discovery</h3>
  <div class="meta" style="line-height:2.2;">
    ✅ Advanced Search &amp; Filters<br>
    ✅ EDA &amp; Visual Insights<br>
    ✅ Analytics Dashboard<br>
    ✅ Multi-filter Browse
  </div>
</div>
""", unsafe_allow_html=True)

with col2:
    st.markdown(
        """
<div class="nf-card">
  <h3>🎯 Intelligence</h3>
  <div class="meta" style="line-height:2.2;">
    ✅ ML Recommendations<br>
    ✅ Content-Based Filtering<br>
    ✅ Side-by-side Compare<br>
    ✅ Performance Radar
  </div>
</div>
""", unsafe_allow_html=True)

with col3:
    st.markdown(
        """
<div class="nf-card">
  <h3>📊 Export</h3>
  <div class="meta" style="line-height:2.2;">
    ✅ PDF Reports<br>
    ✅ Excel &amp; CSV Export<br>
    ✅ Plotly Interactive Charts<br>
    ✅ Responsive Netflix UI
  </div>
</div>
""", unsafe_allow_html=True)

nf_footer()
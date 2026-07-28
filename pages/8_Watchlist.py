import streamlit as st
import pandas as pd
import plotly.express as px
import os, io, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_card, nf_footer
from utils.data_loader import load_data
from utils.tmdb_poster import fetch_poster

st.set_page_config(
    page_title="Watchlist · Netflix RS",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

inject_netflix_css()

# ── Session State (must init before any access) ────────────────
if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

# Data & CSV persistence
movies = load_data()
WATCHLIST_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "watchlist.csv")

if not os.path.exists(WATCHLIST_FILE):
    pd.DataFrame(columns=["title","type","release_year","vote_average","popularity","genres","description"]).to_csv(WATCHLIST_FILE, index=False)

try:
    watchlist_df = pd.read_csv(WATCHLIST_FILE)
except Exception:
    watchlist_df = pd.DataFrame(columns=["title","type","release_year","vote_average","popularity","genres","description"])

# Sync session_state with CSV
if "watchlist" in st.session_state and st.session_state.watchlist:
    for title in st.session_state.watchlist:
        if title not in watchlist_df["title"].values:
            matches = movies[movies["title"] == title]
            if not matches.empty:
                row = matches.iloc[0][["title","type","release_year","vote_average","popularity","genres","description"]].to_frame().T
                watchlist_df = pd.concat([watchlist_df, row], ignore_index=True)
    watchlist_df.to_csv(WATCHLIST_FILE, index=False)

netflix_logo_sidebar()

# TMDB API Key optional setting in sidebar
st.sidebar.markdown("### 🔑 TMDB API Options")
tmdb_key = st.sidebar.text_input("TMDB API Key (Optional)", type="password", help="Enter your TMDB API Key to fetch live posters")

# Hero
page_hero("❤️ My Watchlist", "Save, manage, and explore your personal collection of Netflix titles.")

# Add to Watchlist
section_label("Add New Title to Watchlist")
c_add1, c_add2 = st.columns([3, 1])
with c_add1:
    selected_movie = st.selectbox("Select Movie or TV Show", sorted(movies["title"].unique().tolist()))
with c_add2:
    st.markdown("<div style='margin-top:24px;'></div>", unsafe_allow_html=True)
    if st.button("➕ Add to Watchlist", width='stretch'):
        if selected_movie not in watchlist_df["title"].values:
            matches = movies[movies["title"] == selected_movie]
            if not matches.empty:
                row = matches.iloc[0][["title","type","release_year","vote_average","popularity","genres","description"]].to_frame().T
                watchlist_df = pd.concat([watchlist_df, row], ignore_index=True)
                watchlist_df.to_csv(WATCHLIST_FILE, index=False)
                if selected_movie not in st.session_state.watchlist:
                    st.session_state.watchlist.append(selected_movie)
                st.success(f"Added '{selected_movie}' to Watchlist!")
                st.rerun()
        else:
            st.warning("⚠️ This title is already in your watchlist.")

st.markdown("---")

# Watchlist Search & Stats
section_label("Watchlist Overview")

if len(watchlist_df) == 0:
    st.info("💡 Your watchlist is currently empty. Use the select box above or add titles from Recommendations & Search pages!")
else:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 Total Saved", len(watchlist_df))
    c2.metric("⭐ Avg Rating", round(watchlist_df["vote_average"].mean(), 2) if "vote_average" in watchlist_df.columns else 0.0)
    c3.metric("🏆 Top Rated", watchlist_df.sort_values("vote_average", ascending=False).iloc[0]["title"] if len(watchlist_df) > 0 else "N/A")
    c4.metric("🎥 Movies / 📺 Shows", f"{len(watchlist_df[watchlist_df['type']=='Movie'])} / {len(watchlist_df[watchlist_df['type']=='TV Show'])}")

    st.markdown("---")

    # Search in Watchlist
    section_label(f"Saved Titles ({len(watchlist_df)})")
    search_query = st.text_input("🔍 Filter your watchlist…", placeholder="Enter movie or show title…")
    
    filtered_wl = watchlist_df.copy()
    if search_query:
        filtered_wl = filtered_wl[filtered_wl["title"].str.contains(search_query, case=False, na=False)]

    # Display as Netflix Cards Grid with TMDB Posters!
    cols = st.columns(3)
    for i, (_, row) in enumerate(filtered_wl.iterrows()):
        with cols[i % 3]:
            poster = fetch_poster(row["title"], int(row.get("release_year", 0)), tmdb_key)
            nf_card(
                title=row["title"],
                rating=round(float(row.get("vote_average", 0.0)), 2),
                year=int(row.get("release_year", 0)),
                genre=str(row.get("genres", "N/A")),
                description=str(row.get("description", "")),
                content_type=str(row.get("type", "")),
                poster_url=poster
            )
            if st.button(f"❌ Remove", key=f"rm_{i}_{row['title'][:10]}", width='stretch'):
                watchlist_df = watchlist_df[watchlist_df["title"] != row["title"]]
                watchlist_df.to_csv(WATCHLIST_FILE, index=False)
                if row["title"] in st.session_state.watchlist:
                    st.session_state.watchlist.remove(row["title"])
                st.success(f"Removed '{row['title']}'!")
                st.rerun()

    st.markdown("---")

    # Charts & Analytics for Watchlist
    l_chart, r_chart = st.columns(2)
    with l_chart:
        section_label("Watchlist Genre Breakdown")
        genres_series = (
            watchlist_df["genres"].fillna("").astype(str).str.split(",").explode().str.strip()
            .pipe(lambda s: s[s != ""]).value_counts()
        )
        if not genres_series.empty:
            fig = px.bar(x=genres_series.index.tolist(), y=genres_series.values.tolist(),
                         color=genres_series.values.tolist(),
                         color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]],
                         labels={"x":"Genre","y":"Titles"})
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#e5e5e5", coloraxis_showscale=False, height=300, margin=dict(t=10))
            st.plotly_chart(fig, width='stretch')

    with r_chart:
        section_label("Watchlist Type Breakdown")
        type_counts = watchlist_df.groupby("type").size().reset_index(name="Count")
        fig2 = px.pie(type_counts, names="type", values="Count", hole=0.55,
                      color_discrete_sequence=["#E50914", "#831010"])
        fig2.update_traces(textinfo="percent+label", marker=dict(line=dict(color="#141414", width=3)))
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e5e5e5", height=300, margin=dict(t=10))
        st.plotly_chart(fig2, width='stretch')

    st.markdown("---")

    # Watchlist Data Table & Actions
    section_label("Watchlist Data Table")
    st.dataframe(watchlist_df, hide_index=True, width='stretch')

    c_btn1, c_btn2 = st.columns(2)
    with c_btn1:
        csv_data = watchlist_df.to_csv(index=False)
        st.download_button("📥 Download Watchlist as CSV", csv_data, "watchlist.csv", "text/csv", width='stretch')
    with c_btn2:
        if st.button("🗑️ Clear Entire Watchlist", width='stretch'):
            watchlist_df = watchlist_df.iloc[0:0]
            watchlist_df.to_csv(WATCHLIST_FILE, index=False)
            st.session_state.watchlist = []
            st.success("Watchlist cleared!")
            st.rerun()

nf_footer()

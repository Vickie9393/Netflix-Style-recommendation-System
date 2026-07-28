import streamlit as st
import sys, os

st.set_page_config(
    page_title="Search · Netflix RS",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_card, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

df = load_data()
# Sidebar filters
st.sidebar.markdown("### 🔧 Search Filters")
types = st.sidebar.multiselect("Content Type", df["type"].unique().tolist(), default=df["type"].unique().tolist())
genre_list = sorted(set(g.strip() for item in df["genres"].dropna().astype(str) for g in item.split(",") if g.strip() and g.strip() not in ["Unknown",""]))
genre = st.sidebar.selectbox("Genre", ["All"] + genre_list)
country_list = sorted(set(c.strip() for item in df["country"].dropna().astype(str) for c in item.split(",") if c.strip() and c.strip() not in ["Unknown",""]))
country = st.sidebar.selectbox("Country", ["All"] + country_list[:80])
language_list = sorted(set(l.strip() for item in df["language"].dropna().astype(str) for l in item.split(",") if l.strip() and l.strip() not in ["Unknown",""]))
language = st.sidebar.selectbox("Language", ["All"] + language_list[:50])
valid_years = df[df["release_year"] > 1900]["release_year"]
year = st.sidebar.slider("Release Year", int(valid_years.min()), int(valid_years.max()), (int(valid_years.min()), int(valid_years.max())))
rating = st.sidebar.slider("Minimum Rating", 0.0, 10.0, 0.0, 0.5)

page_hero("🔍 Search Netflix Content", "Find movies and TV shows using advanced filters.")

search = st.text_input("🔍  Search by title …", placeholder="e.g. Inception, Breaking Bad …")

filtered = df.copy()
if search:
    filtered = filtered[filtered["title"].str.contains(search, case=False, na=False)]
filtered = filtered[filtered["type"].isin(types)]
if genre != "All":
    filtered = filtered[filtered["genres"].str.contains(genre, case=False, na=False)]
if country != "All":
    filtered = filtered[filtered["country"].str.contains(country, case=False, na=False)]
if language != "All":
    filtered = filtered[filtered["language"].str.contains(language, case=False, na=False)]
filtered = filtered[(filtered["release_year"] >= year[0]) & (filtered["release_year"] <= year[1]) & (filtered["vote_average"] >= rating)]

col_s, _ = st.columns([2,1])
with col_s:
    sort = st.selectbox("Sort By", ["Popularity","Rating","Release Year","Title"])
sort_map = {"Popularity":("popularity",False),"Rating":("vote_average",False),"Release Year":("release_year",False),"Title":("title",True)}
scol, sasc = sort_map[sort]
filtered = filtered.sort_values(scol, ascending=sasc)

st.markdown(
    f"""
<div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.3);
                border-radius:10px;padding:10px 18px;margin:14px 0;display:inline-block;">
      <span style="color:#E50914;font-weight:700;font-size:18px;">{len(filtered):,}</span>
      <span style="color:#808080;font-size:14px;margin-left:6px;">titles found</span>
    </div>""", unsafe_allow_html=True)

section_label("Search Results")
show_cols = [c for c in ["title","type","release_year","vote_average","genres","country"] if c in filtered.columns]
st.dataframe(filtered[show_cols], hide_index=True, width='stretch')

st.markdown("---")
from utils.tmdb_poster import fetch_poster

section_label("Quick Preview")
if len(filtered) > 0:
    movie = st.selectbox("Select Title to Preview", filtered["title"].tolist())
    data = filtered[filtered["title"] == movie].iloc[0]
    c1, c2 = st.columns(2)
    with c1:
        prev_poster = fetch_poster(data["title"], int(data["release_year"]))
        nf_card(data["title"], round(data["vote_average"],2), int(data["release_year"]),
                data["genres"], data["description"], data["type"], poster_url=prev_poster)
    with c2:
        st.metric("⭐ Rating",     round(data["vote_average"],2))
        st.metric("🔥 Popularity", round(data["popularity"],2))
        st.metric("📅 Release",    int(data["release_year"]))
        st.markdown(f"**Country:** {data.get('country','N/A')}")
        st.markdown(f"**Language:** {data.get('language','N/A')}")
        st.markdown(f"**Director:** {data.get('director','N/A')}")
else:
    st.info("🔍 No titles match your filters.")

st.markdown("---")
section_label("Export Results")
st.download_button("📥 Download Search Results as CSV", filtered.to_csv(index=False), "search_results.csv", "text/csv", width='stretch')

nf_footer()

import streamlit as st
import sys, os

st.set_page_config(
    page_title="Recommendations · Netflix RS",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd
import pickle
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_card, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

_ROOT         = os.path.join(os.path.dirname(__file__), "..")
_DICT_PATH    = os.path.join(_ROOT, "netflix_dict.pkl")
_VECTORS_PATH = os.path.join(_ROOT, "vectors_sparse.pkl")

df = load_data()

@st.cache_resource(show_spinner=False)
def load_models():
    if not os.path.exists(_DICT_PATH) or not os.path.exists(_VECTORS_PATH):
        return None, None
    with open(_DICT_PATH, "rb") as f:
        nf_dict = pickle.load(f)
    with open(_VECTORS_PATH, "rb") as f:
        vectors = pickle.load(f)
    model_df = pd.DataFrame(nf_dict)
    return model_df, vectors

model_df, vectors = load_models()

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

n_recs = st.sidebar.slider("Number of Recommendations", 5, 20, 10)

page_hero("🎯 Recommendation Engine", "Select a title and discover similar Netflix content using ML.")

if model_df is None or vectors is None:
    st.error(f"**Model files not found.** Expected `netflix_dict.pkl` and `vectors_sparse.pkl` in `{os.path.abspath(_ROOT)}`")
    st.stop()

section_label("Choose a Title")
all_titles = sorted(df["title"].unique().tolist())
movie = st.selectbox("Pick a movie or TV show", all_titles)
selected = df[df["title"] == movie].iloc[0]

section_label("Selected Title")
c1, c2, c3, c4 = st.columns(4)
c1.metric("⭐ Rating",     round(selected["vote_average"],2))
c2.metric("🔥 Popularity", round(selected["popularity"],2))
c3.metric("📅 Release",    int(selected["release_year"]))
c4.metric("🎬 Type",       selected["type"])
from utils.tmdb_poster import fetch_poster

selected_poster = fetch_poster(selected["title"], int(selected["release_year"]))
nf_card(selected["title"], round(selected["vote_average"],2), int(selected["release_year"]),
        selected["genres"], selected["description"], selected["type"], poster_url=selected_poster)
st.markdown("---")

def recommend(title: str, n: int = 10):
    matches = model_df[model_df["title"].str.lower() == title.lower()]
    if matches.empty:
        matches = model_df[model_df["title"].str.lower().str.contains(title.lower()[:10], na=False)]
    if matches.empty:
        return pd.DataFrame()
    idx = matches.index[0]
    query = vectors[idx]
    scores = cosine_similarity(query, vectors).flatten()
    scores[idx] = -1
    top_idx = np.argpartition(scores, -n)[-n:]
    top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]
    rec_titles = model_df.iloc[top_idx]["title"].tolist()
    rec = df[df["title"].isin(rec_titles)].drop_duplicates("title").copy()
    title_order = {t: i for i, t in enumerate(rec_titles)}
    rec["_order"] = rec["title"].map(title_order).fillna(999)
    return rec.sort_values("_order").drop(columns=["_order"])

if st.button("🎯  Find Similar Titles", key="rec_btn"):
    with st.spinner("Finding similar titles…"):
        rec = recommend(movie, n_recs)
    if rec.empty:
        st.warning("Could not find recommendations. Try another title.")
    else:
        st.markdown(
            f"""
<div style="background:rgba(70,211,105,.08);border:1px solid rgba(70,211,105,.3);
                        border-radius:10px;padding:12px 20px;margin:14px 0;">
              <span style="color:#46d369;font-weight:700;">✅ Top {len(rec)} Recommendations for "{movie}"</span>
            </div>""", unsafe_allow_html=True)
        cols = st.columns(2)
        for i, (_, row) in enumerate(rec.iterrows()):
            with cols[i % 2]:
                rec_poster = fetch_poster(row["title"], int(row["release_year"]))
                nf_card(row["title"], round(row["vote_average"],2), int(row["release_year"]),
                        row["genres"], row["description"], row["type"], poster_url=rec_poster)
                if st.button(f"❤️ Add to Watchlist", key=f"wl_{i}"):
                    if row["title"] not in st.session_state.watchlist:
                        st.session_state.watchlist.append(row["title"])
                        st.success(f"Added '{row['title']}' to Watchlist!")
        st.markdown("---")
        st.download_button("📥 Download Recommendations as CSV", rec.to_csv(index=False), "recommendations.csv", "text/csv", width='stretch')

st.markdown("---")
section_label("Similar Genre Titles")
first_genre = str(selected["genres"]).split(",")[0].strip()
genre_matches = df[df["genres"].str.contains(first_genre, case=False, na=False) & (df["title"] != movie)].sort_values("vote_average", ascending=False).head(10)
if not genre_matches.empty:
    st.dataframe(genre_matches[["title","vote_average","release_year","genres"]], hide_index=True, width='stretch')
st.markdown("---")

section_label("❤️ Session Watchlist")
if st.session_state.watchlist:
    tags_html = "".join(f"<span class='nf-tag'>🎬 {t}</span>" for t in st.session_state.watchlist)
    st.markdown(tags_html, unsafe_allow_html=True)
    if st.button("🗑️ Clear Watchlist"):
        st.session_state.watchlist = []
        st.rerun()
else:
    st.info("Your watchlist is empty. Add titles from the recommendations above.")

st.markdown("---")
section_label("🎲 Surprise Me")
if st.button("✨ Random Recommendation"):
    rand = df.sample(1).iloc[0]
    nf_card(rand["title"], round(rand["vote_average"],2), int(rand["release_year"]),
            rand["genres"], rand["description"], rand["type"])

nf_footer()

import streamlit as st
import pandas as pd
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MOVIES_CSV = os.path.join(_ROOT, "netflix_movies_detailed_up_to_2025.csv")
_TV_CSV     = os.path.join(_ROOT, "netflix_tv_shows_detailed_up_to_2025.csv")


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    """
    Merge movies + TV shows CSVs into a single cleaned DataFrame.
    Columns normalised so both analytics and recommendation pages work.
    """
    dfs = []
    for path in [_MOVIES_CSV, _TV_CSV]:
        if os.path.exists(path):
            dfs.append(pd.read_csv(path))

    if not dfs:
        return pd.DataFrame()

    df = pd.concat(dfs, ignore_index=True)

    # ── normalise numeric columns ────────────────────────────
    for col in ["popularity", "vote_count", "vote_average", "release_year"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # fill sensible defaults
    df["popularity"]   = df["popularity"].fillna(0.0)
    df["vote_count"]   = df["vote_count"].fillna(0).astype(int)
    df["vote_average"] = df["vote_average"].fillna(0.0)
    df["release_year"] = df["release_year"].fillna(0).astype(int)
    df["description"]  = df["description"].fillna("No description available.")
    df["genres"]       = df["genres"].fillna("Unknown")
    df["country"]      = df["country"].fillna("Unknown")
    df["language"]     = df["language"].fillna("Unknown")
    df["director"]     = df["director"].fillna("Unknown")
    df["cast"]         = df["cast"].fillna("Unknown")
    df["type"]         = df["type"].fillna("Movie")

    # deduplicate on title + type
    df = df.drop_duplicates(subset=["title", "type"]).reset_index(drop=True)

    return df

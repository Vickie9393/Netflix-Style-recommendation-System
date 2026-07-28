import streamlit as st
import sys, os

st.set_page_config(
    page_title="EDA · Netflix RS",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

df = load_data()
st.sidebar.markdown("### 📊 EDA Filters")
content_type = st.sidebar.multiselect("Content Type", df["type"].unique().tolist(), default=df["type"].unique().tolist())
filtered = df[df["type"].isin(content_type)]

def dark_fig(fig, height=380):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#e5e5e5", margin=dict(l=0,r=0,t=30,b=10), height=height,
                      xaxis=dict(showgrid=False,zeroline=False), yaxis=dict(showgrid=False),
                      legend=dict(font=dict(color="#e5e5e5")), coloraxis_showscale=False)
    return fig

page_hero("📊 Exploratory Data Analysis", "Deep dive into the structure, distributions, and trends of the Netflix dataset.")

section_label("Key Metrics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎬 Titles",          f"{len(filtered):,}")
c2.metric("⭐ Avg Rating",      f"{filtered['vote_average'].mean():.2f}")
c3.metric("🔥 Avg Popularity",  f"{filtered['popularity'].mean():.2f}")
c4.metric("📅 Year Range",      f"{int(filtered[filtered.release_year>0].release_year.min())}–{int(filtered.release_year.max())}")
st.markdown("---")

section_label("Dataset Overview")
with st.expander("📋 Show Raw Data Sample (first 20 rows)"):
    st.dataframe(filtered.head(20), hide_index=True, width='stretch')
col_info = pd.DataFrame({"Column":filtered.columns,"Non-Null Count":[filtered[c].notna().sum() for c in filtered.columns],"Dtype":[str(filtered[c].dtype) for c in filtered.columns],"Unique Values":[filtered[c].nunique() for c in filtered.columns]})
with st.expander("🗂 Column Info"):
    st.dataframe(col_info, hide_index=True, width='stretch')
st.markdown("---")

section_label("Movies vs TV Shows")
l, r = st.columns(2)
with l:
    type_counts = filtered.groupby("type").size().reset_index(name="Count")
    fig = px.pie(type_counts, names="type", values="Count", hole=0.55, color_discrete_sequence=["#E50914","#831010"])
    fig.update_traces(textinfo="percent+label", marker=dict(line=dict(color="#141414",width=3)))
    dark_fig(fig, 340); st.plotly_chart(fig, width='stretch')
with r:
    yearly = filtered[filtered.release_year > 1900].groupby("release_year").size().reset_index(name="Count")
    fig2 = px.area(yearly, x="release_year", y="Count", color_discrete_sequence=["#E50914"], labels={"release_year":"Year","Count":"Titles"})
    fig2.update_traces(line=dict(width=2.5), fillcolor="rgba(229,9,20,.15)")
    dark_fig(fig2, 340); st.plotly_chart(fig2, width='stretch')
st.markdown("---")

section_label("Genre Distribution")
genre_s = (filtered["genres"].fillna("").astype(str).str.split(",").explode().str.strip().pipe(lambda s: s[(s != "") & (s != "Unknown")]).value_counts().head(20))
if not genre_s.empty:
    fig = px.bar(x=genre_s.values, y=genre_s.index, orientation="h", color=genre_s.values, color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"x":"Titles","y":"Genre"})
    dark_fig(fig, 500); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Country Distribution")
country_s = (filtered["country"].fillna("").astype(str).str.split(",").explode().str.strip().pipe(lambda s: s[(s != "") & (s != "Unknown")]).value_counts().head(15))
if not country_s.empty:
    fig = px.pie(values=country_s.values, names=country_s.index, hole=.5, color_discrete_sequence=px.colors.sequential.Reds_r)
    fig.update_traces(textinfo="percent+label", marker=dict(line=dict(color="#141414",width=2)))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e5e5e5", margin=dict(t=10), height=420)
    st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Language Distribution")
lang_s = (filtered["language"].fillna("").astype(str).str.split(",").explode().str.strip().pipe(lambda s: s[(s != "") & (s != "Unknown")]).value_counts().head(15))
if not lang_s.empty:
    fig = px.bar(x=lang_s.index, y=lang_s.values, color=lang_s.values, color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"x":"Language","y":"Titles"})
    dark_fig(fig, 340); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Rating Distribution")
fig = px.histogram(filtered, x="vote_average", nbins=30, color="type", color_discrete_map={"Movie":"#E50914","TV Show":"#831010"}, barmode="overlay", opacity=0.75, labels={"vote_average":"Rating"})
dark_fig(fig, 340); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Popularity vs Rating Scatter")
fig = px.scatter(filtered, x="vote_average", y="popularity", color="type", color_discrete_map={"Movie":"#E50914","TV Show":"#ff9f9f"}, hover_name="title", size="vote_count", opacity=0.65, labels={"vote_average":"Rating","popularity":"Popularity"})
dark_fig(fig, 420); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Content by Decade")
df_dec = filtered[filtered.release_year > 1900].copy()
df_dec["Decade"] = (df_dec["release_year"] // 10) * 10
decade = df_dec.groupby("Decade").size().reset_index(name="Titles")
fig = px.area(decade, x="Decade", y="Titles", color_discrete_sequence=["#E50914"])
fig.update_traces(line=dict(width=2.5), fillcolor="rgba(229,9,20,.15)")
dark_fig(fig, 300); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Correlation Matrix (Numeric Features)")
numeric_cols = filtered.select_dtypes("number")
if not numeric_cols.empty:
    corr = numeric_cols.corr()
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", aspect="auto")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e5e5e5", margin=dict(t=10))
    st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Statistical Summary")
desc = filtered.describe().T.reset_index()
desc.columns = ["Feature"] + list(desc.columns[1:])
st.dataframe(desc, hide_index=True, width='stretch')
st.markdown("---")

section_label("Export")
st.download_button("📥 Download Filtered Dataset as CSV", filtered.to_csv(index=False), "eda_dataset.csv", "text/csv", width='stretch')

nf_footer()

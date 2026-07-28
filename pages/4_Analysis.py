import streamlit as st
import sys, os

st.set_page_config(
    page_title="Analysis · Netflix RS",
    page_icon="📈",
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
st.sidebar.markdown("### ⚙️ Analysis Filters")
content_type = st.sidebar.multiselect("Content Type", df["type"].unique().tolist(), default=df["type"].unique().tolist())
valid_years = df[df["release_year"] > 1900]["release_year"]
year_range = st.sidebar.slider("Release Year Range", int(valid_years.min()), int(valid_years.max()), (2000, int(valid_years.max())))
filtered = df[df["type"].isin(content_type) & (df["release_year"] >= year_range[0]) & (df["release_year"] <= year_range[1])]

def dark_fig(fig, height=380):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#e5e5e5", margin=dict(l=0,r=0,t=30,b=10), height=height,
                      xaxis=dict(showgrid=False,zeroline=False), yaxis=dict(showgrid=False),
                      legend=dict(font=dict(color="#e5e5e5")), coloraxis_showscale=False)
    return fig

page_hero("📈 Advanced Analytics", "Deep-dive into Netflix trends, cast, directors, ratings, and business insights.")

section_label("Key Metrics")
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎬 Titles in Range", f"{len(filtered):,}")
c2.metric("⭐ Avg Rating",      f"{filtered['vote_average'].mean():.2f}")
c3.metric("🔥 Avg Popularity",  f"{filtered['popularity'].mean():.2f}")
c4.metric("🗳️ Total Votes",     f"{int(filtered['vote_count'].sum()):,}")
st.markdown("---")

section_label("Top Directors by Title Count")
director_s = (filtered["director"].fillna("").astype(str).str.split(",").explode().str.strip().pipe(lambda s: s[(s != "") & (s.str.lower() != "unknown")]).value_counts().head(15))
if not director_s.empty:
    fig = px.bar(x=director_s.values, y=director_s.index, orientation="h", color=director_s.values, color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"x":"Titles","y":"Director"})
    dark_fig(fig, 450); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Top Actors by Appearances")
cast_s = (filtered["cast"].fillna("").astype(str).str.split(",").explode().str.strip().pipe(lambda s: s[(s != "") & (s.str.lower() != "unknown")]).value_counts().head(15))
if not cast_s.empty:
    fig = px.bar(x=cast_s.values, y=cast_s.index, orientation="h", color=cast_s.values, color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"x":"Appearances","y":"Actor"})
    dark_fig(fig, 450); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Most Voted Titles")
top_vote = filtered.sort_values("vote_count", ascending=False).head(10)
fig = px.bar(top_vote, x="vote_count", y="title", orientation="h", color="vote_average", color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"vote_count":"Vote Count","title":""})
dark_fig(fig, 380); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Most Popular Titles")
popular = filtered.sort_values("popularity", ascending=False).head(10)
fig = px.bar(popular, x="popularity", y="title", orientation="h", color="popularity", color_continuous_scale=[[0,"#2a0000"],[1,"#E50914"]], labels={"popularity":"Popularity","title":""})
dark_fig(fig, 380); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Rating Distribution by Type")
fig = px.box(filtered, y="vote_average", color="type", color_discrete_map={"Movie":"#E50914","TV Show":"#831010"}, labels={"vote_average":"Rating"})
dark_fig(fig, 340); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Yearly Releases by Type")
yearly = (filtered[filtered.release_year > 1900].groupby(["release_year","type"]).size().reset_index(name="Count"))
fig = px.bar(yearly, x="release_year", y="Count", color="type", color_discrete_map={"Movie":"#E50914","TV Show":"#831010"}, labels={"release_year":"Year","Count":"Titles"})
dark_fig(fig, 380); st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Rating vs Popularity — Density Heatmap")
fig = px.density_heatmap(filtered, x="vote_average", y="popularity", color_continuous_scale=[[0,"#141414"],[0.5,"#831010"],[1,"#E50914"]], nbinsx=20, nbinsy=20, labels={"vote_average":"Rating","popularity":"Popularity"})
fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e5e5e5", margin=dict(t=10), height=380)
st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Business Insights")
try:
    highest_rated = filtered.sort_values("vote_average",ascending=False).iloc[0]["title"]
    most_popular  = filtered.sort_values("popularity",ascending=False).iloc[0]["title"]
except Exception:
    highest_rated = most_popular = "N/A"

st.markdown(
    f"""
<div class="nf-card">
      <h3>📌 Key Insights ({year_range[0]}–{year_range[1]})</h3>
      <div class="meta" style="line-height:2.4;">
        📊 Total Titles in Range &nbsp;<strong style="color:#fff;">{len(filtered):,}</strong><br>
        ⭐ Average Rating &nbsp;<strong style="color:#fff;">{round(filtered.vote_average.mean(),2)}</strong><br>
        🏆 Highest Rated &nbsp;<strong style="color:#fff;">{highest_rated}</strong><br>
        🔥 Most Popular &nbsp;<strong style="color:#fff;">{most_popular}</strong><br>
        🗳️ Total Votes Cast &nbsp;<strong style="color:#fff;">{int(filtered.vote_count.sum()):,}</strong><br>
        🎬 Movies Share &nbsp;<strong style="color:#fff;">{len(filtered[filtered.type=='Movie'])/max(len(filtered),1)*100:.1f}%</strong>
      </div>
    </div>""", unsafe_allow_html=True)
st.markdown("---")

section_label("Export")
st.download_button("📥 Download Analytics Data as CSV", filtered.to_csv(index=False), "analytics_data.csv", "text/csv", width='stretch')

nf_footer()

import streamlit as st
import sys, os

st.set_page_config(
    page_title="Compare · Netflix RS",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

df = load_data()
st.sidebar.markdown("### ⚖️ Compare Settings")
filter_type = st.sidebar.selectbox("Filter by Type", ["All","Movie","TV Show"])
titles_pool = df if filter_type == "All" else df[df["type"] == filter_type]
title_list = sorted(titles_pool["title"].unique().tolist())

page_hero("⚖️ Compare Titles", "Compare two Netflix movies or TV shows side-by-side.")

section_label("Select Two Titles")
col1, col2 = st.columns(2)
with col1:
    movie1 = st.selectbox("🎬 First Title",  title_list, index=0, key="cmp1")
with col2:
    movie2 = st.selectbox("🎬 Second Title", title_list, index=min(1,len(title_list)-1), key="cmp2")

m1 = df[df["title"] == movie1].iloc[0]
m2 = df[df["title"] == movie2].iloc[0]
st.markdown("---")

section_label("Quick Comparison")
c1, c2 = st.columns(2)
with c1:
    st.markdown(
        f"""
<div class="nf-card"><h3>🎬 {movie1}</h3>
          <div class="meta" style="line-height:2.2;">
            ⭐ Rating &nbsp;<strong style="color:#fff;">{round(m1['vote_average'],2)}</strong><br>
            🔥 Popularity &nbsp;<strong style="color:#fff;">{round(m1['popularity'],2)}</strong><br>
            🗳️ Votes &nbsp;<strong style="color:#fff;">{int(m1['vote_count']):,}</strong><br>
            📅 Release &nbsp;<strong style="color:#fff;">{int(m1['release_year'])}</strong><br>
            🎭 Genre &nbsp;<span style="color:#e5e5e5;">{m1['genres']}</span>
          </div></div>""", unsafe_allow_html=True)
    st.metric("⭐ Rating",     round(m1["vote_average"],2))
    st.metric("🔥 Popularity", round(m1["popularity"],2))
with c2:
    st.markdown(
        f"""
<div class="nf-card"><h3>🎬 {movie2}</h3>
          <div class="meta" style="line-height:2.2;">
            ⭐ Rating &nbsp;<strong style="color:#fff;">{round(m2['vote_average'],2)}</strong><br>
            🔥 Popularity &nbsp;<strong style="color:#fff;">{round(m2['popularity'],2)}</strong><br>
            🗳️ Votes &nbsp;<strong style="color:#fff;">{int(m2['vote_count']):,}</strong><br>
            📅 Release &nbsp;<strong style="color:#fff;">{int(m2['release_year'])}</strong><br>
            🎭 Genre &nbsp;<span style="color:#e5e5e5;">{m2['genres']}</span>
          </div></div>""", unsafe_allow_html=True)
    st.metric("⭐ Rating",     round(m2["vote_average"],2))
    st.metric("🔥 Popularity", round(m2["popularity"],2))

st.markdown("---")
section_label("Feature Comparison Table")

def _safe(row, key):
    v = row.get(key,"N/A")
    return "N/A" if (v != v or str(v).lower() in ["nan","unknown",""]) else v

comparison = pd.DataFrame({
    "Feature":  ["Type","Genres","Language","Country","Director","Duration","Vote Count","Rating","Popularity","Release Year"],
    movie1: [_safe(m1,"type"),_safe(m1,"genres"),_safe(m1,"language"),_safe(m1,"country"),_safe(m1,"director"),_safe(m1,"duration"),f"{int(m1['vote_count']):,}",round(m1["vote_average"],2),round(m1["popularity"],2),int(m1["release_year"])],
    movie2: [_safe(m2,"type"),_safe(m2,"genres"),_safe(m2,"language"),_safe(m2,"country"),_safe(m2,"director"),_safe(m2,"duration"),f"{int(m2['vote_count']):,}",round(m2["vote_average"],2),round(m2["popularity"],2),int(m2["release_year"])]
})
st.dataframe(comparison, hide_index=True, width='stretch')
st.markdown("---")

section_label("Performance Radar Chart")
categories = ["Rating (×10)","Popularity (÷100)","Votes (÷10k)","Recency"]
max_year = max(int(m1["release_year"]), int(m2["release_year"]))
def radar_vals(m):
    return [m["vote_average"]*10, m["popularity"]/100, m["vote_count"]/10000, (int(m["release_year"])/max_year)*100 if max_year>0 else 0]
fig = go.Figure()
fig.add_trace(go.Scatterpolar(r=radar_vals(m1), theta=categories, fill="toself", name=movie1, line=dict(color="#E50914",width=2), fillcolor="rgba(229,9,20,.2)"))
fig.add_trace(go.Scatterpolar(r=radar_vals(m2), theta=categories, fill="toself", name=movie2, line=dict(color="#ff9f9f",width=2), fillcolor="rgba(255,159,159,.2)"))
fig.update_layout(polar=dict(bgcolor="#1c1c1c",angularaxis=dict(linecolor="#333",tickcolor="#808080"),radialaxis=dict(visible=True,linecolor="#333",gridcolor="#2a2a2a")),showlegend=True,paper_bgcolor="rgba(0,0,0,0)",font_color="#e5e5e5",legend=dict(font=dict(color="#e5e5e5")),height=420)
st.plotly_chart(fig, width='stretch')
st.markdown("---")

section_label("Metric Bar Comparison")
metrics_df = pd.DataFrame({"Metric":["Rating","Popularity (÷10)","Votes (÷1000)"],movie1:[round(m1["vote_average"],2),round(m1["popularity"]/10,2),round(m1["vote_count"]/1000,2)],movie2:[round(m2["vote_average"],2),round(m2["popularity"]/10,2),round(m2["vote_count"]/1000,2)]})
melted = metrics_df.melt(id_vars="Metric",var_name="Title",value_name="Value")
fig2 = px.bar(melted, x="Metric", y="Value", color="Title", barmode="group", color_discrete_map={movie1:"#E50914",movie2:"#ff9f9f"})
fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#e5e5e5",legend=dict(font=dict(color="#e5e5e5")),margin=dict(l=0,r=0,t=30,b=10),height=340,xaxis=dict(showgrid=False),yaxis=dict(showgrid=False))
st.plotly_chart(fig2, width='stretch')
st.markdown("---")

section_label("Descriptions")
l, r = st.columns(2)
with l:
    st.markdown(f"<h3>{movie1}</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:#aaa;font-size:14px;line-height:1.7;'>{m1['description']}</p>", unsafe_allow_html=True)
with r:
    st.markdown(f"<h3>{movie2}</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:#aaa;font-size:14px;line-height:1.7;'>{m2['description']}</p>", unsafe_allow_html=True)
st.markdown("---")

section_label("🏆 Verdict")
score1 = m1["vote_average"] + m1["popularity"] + (m1["vote_count"]/1000)
score2 = m2["vote_average"] + m2["popularity"] + (m2["vote_count"]/1000)
if score1 > score2: winner = movie1
elif score2 > score1: winner = movie2
else: winner = None

if winner:
    st.markdown(
        f"""
<div style="background:rgba(229,9,20,.1);border:1px solid rgba(229,9,20,.35);
                    border-radius:14px;padding:24px;text-align:center;">
          <div style="font-size:36px;margin-bottom:8px;">🏆</div>
          <div style="font-size:24px;font-weight:800;color:#fff;">{winner}</div>
          <div style="color:#808080;margin-top:8px;font-size:14px;">wins based on rating, popularity &amp; vote count</div>
          <div style="margin-top:12px;font-size:13px;color:#555;">Score: {score1:.1f} vs {score2:.1f}</div>
        </div>""", unsafe_allow_html=True)
else:
    st.info("🤝 Both titles have equal performance scores.")

st.markdown("---")
section_label("Export")
st.download_button("📥 Download Comparison as CSV", comparison.to_csv(index=False), "comparison.csv", "text/csv", width='stretch')

nf_footer()

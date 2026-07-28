import streamlit as st
import sys, os

st.set_page_config(
    page_title="Report · Netflix RS",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

import pandas as pd
import io

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.netflix_css import inject_netflix_css, netflix_logo_sidebar, page_hero, section_label, nf_footer
from utils.data_loader import load_data

inject_netflix_css()

df = load_data()
st.sidebar.markdown("### 📄 Report Options")
report_scope = st.sidebar.selectbox("Scope", ["All Titles","Movies Only","TV Shows Only"])
scope_filter = {"All Titles":df,"Movies Only":df[df["type"]=="Movie"],"TV Shows Only":df[df["type"]=="TV Show"]}
rdf = scope_filter[report_scope]

page_hero("📄 Reports & Export Center", "Generate professional reports and export Netflix analytics in multiple formats.")

section_label("Dataset Summary")
summary = pd.DataFrame({
    "Metric": ["Total Titles","Movies","TV Shows","Average Rating","Median Rating","Average Popularity","Highest Rating","Most Votes","Latest Release","Oldest Release"],
    "Value": [str(f"{len(rdf):,}"), str(f"{len(rdf[rdf['type']=='Movie']):,}"), str(f"{len(rdf[rdf['type']=='TV Show']):,}"), str(round(rdf["vote_average"].mean(),2)), str(round(rdf["vote_average"].median(),2)), str(round(rdf["popularity"].mean(),2)), str(round(rdf["vote_average"].max(),2)), f"{int(rdf['vote_count'].max()):,}", str(int(rdf[rdf.release_year>0]["release_year"].max())), str(int(rdf[rdf.release_year>0]["release_year"].min()))]
})
summary["Value"] = summary["Value"].astype(str)
st.dataframe(summary, hide_index=True, width='stretch')
st.markdown("---")

section_label("Key Performance Indicators")
c1, c2, c3, c4 = st.columns(4)
c1.metric("🎬 Total Titles",  f"{len(rdf):,}")
c2.metric("🎥 Movies",        f"{len(rdf[rdf['type']=='Movie']):,}")
c3.metric("📺 TV Shows",      f"{len(rdf[rdf['type']=='TV Show']):,}")
c4.metric("⭐ Avg Rating",    f"{rdf['vote_average'].mean():.2f}")
st.markdown("---")

section_label("Top 20 Titles by Rating")
top20 = rdf.sort_values("vote_average", ascending=False).head(20)
show_cols = [c for c in ["title","type","vote_average","popularity","vote_count","genres","release_year"] if c in top20.columns]
st.dataframe(top20[show_cols], hide_index=True, width='stretch')
st.markdown("---")

section_label("ML Model Status")
_ROOT = os.path.join(os.path.dirname(__file__), "..")
def model_status(path):
    full = os.path.join(_ROOT, path)
    if os.path.exists(full):
        sz = os.path.getsize(full)
        return "✅ Ready", f"{sz/1024/1024:.1f} MB"
    return "❌ Missing", ""
d_stat, d_size = model_status("netflix_dict.pkl")
v_stat, v_size = model_status("vectors_sparse.pkl")
models_df = pd.DataFrame({"Model File":["netflix_dict.pkl","vectors_sparse.pkl"],"Purpose":["Title index & tags dictionary","TF-IDF sparse feature matrix"],"Status":[d_stat,v_stat],"Size":[d_size,v_size]})
st.dataframe(models_df, hide_index=True, width='stretch')
st.markdown("---")

section_label("Download Reports")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
<div class="nf-card" style="text-align:center;">
      <div style="font-size:48px;margin-bottom:12px;">📄</div>
      <h3 style="text-align:center;">CSV Export</h3>
      <p class="meta" style="text-align:center;">Raw dataset as a .csv file</p>
      <p class="meta" style="text-align:center;">Compatible with Excel, Python, R</p>
    </div>""", unsafe_allow_html=True)
    st.download_button("📥 Download CSV", rdf.to_csv(index=False), "Netflix_Data.csv", "text/csv", width='stretch')

with col2:
    excel_buf = io.BytesIO()
    try:
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            rdf.to_excel(writer, sheet_name="Netflix Data", index=False)
            summary.to_excel(writer, sheet_name="Summary", index=False)
            top20[show_cols].to_excel(writer, sheet_name="Top 20", index=False)
        excel_bytes = excel_buf.getvalue(); excel_ok = True
    except Exception as e:
        excel_ok = False; excel_err = str(e)
    st.markdown("""
<div class="nf-card" style="text-align:center;">
      <div style="font-size:48px;margin-bottom:12px;">📊</div>
      <h3 style="text-align:center;">Excel Export</h3>
      <p class="meta" style="text-align:center;">Multi-sheet .xlsx file</p>
      <p class="meta" style="text-align:center;">Data + Summary + Top 20 sheets</p>
    </div>""", unsafe_allow_html=True)
    if excel_ok:
        st.download_button("📥 Download Excel", excel_bytes, "Netflix_Report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width='stretch')
    else:
        st.error(f"Excel export failed: {excel_err}")

with col3:
    def create_pdf():
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib.pagesizes import A4
        pdf = io.BytesIO()
        doc = SimpleDocTemplate(pdf, pagesize=A4, leftMargin=0.75*inch, rightMargin=0.75*inch, topMargin=0.75*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("NfTitle", parent=styles["Title"], textColor=colors.HexColor("#E50914"), fontSize=22, spaceAfter=12)
        h2_style = ParagraphStyle("NfH2", parent=styles["Heading2"], textColor=colors.HexColor("#333333"), fontSize=14, spaceAfter=8, spaceBefore=16)
        elements = [Paragraph("NETFLIX Recommendation System", title_style), Paragraph(f"Report Scope: {report_scope}", styles["Normal"]), Spacer(1,12)]
        elements.append(Paragraph("Dataset Summary", h2_style))
        tdata = [summary.columns.tolist()] + [[str(v) for v in row] for row in summary.values.tolist()]
        tbl = Table(tdata, colWidths=[3.5*inch, 3*inch])
        tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E50914")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),10),("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#cccccc")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f5f5f5")]),("ALIGN",(0,0),(-1,-1),"LEFT"),("LEFTPADDING",(0,0),(-1,-1),8)]))
        elements.append(tbl); elements.append(Spacer(1,16))
        elements.append(Paragraph("Top 20 Titles by Rating", h2_style))
        cols_pdf = [c for c in ["title","type","vote_average","release_year"] if c in top20.columns]
        top_data = [cols_pdf] + [[str(v) for v in row] for row in top20[cols_pdf].head(20).values.tolist()]
        tbl2 = Table(top_data, colWidths=[3.0*inch,1.2*inch,1.2*inch,1.1*inch])
        tbl2.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E50914")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),9),("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#cccccc")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f5f5f5")]),("LEFTPADDING",(0,0),(-1,-1),6)]))
        elements.append(tbl2); elements.append(Spacer(1,20))
        elements.append(Paragraph("(c) 2026 Netflix Recommendation System. Built with Python & Streamlit.", styles["Normal"]))
        doc.build(elements); pdf.seek(0); return pdf
    try:
        pdf_data = create_pdf(); pdf_ok = True
    except Exception as e:
        pdf_ok = False; pdf_err = str(e)
    st.markdown("""
<div class="nf-card" style="text-align:center;">
      <div style="font-size:48px;margin-bottom:12px;">📑</div>
      <h3 style="text-align:center;">PDF Report</h3>
      <p class="meta" style="text-align:center;">Formatted PDF with tables</p>
      <p class="meta" style="text-align:center;">Summary + Top 20 + Branding</p>
    </div>""", unsafe_allow_html=True)
    if pdf_ok:
        st.download_button("📥 Download PDF", pdf_data, "Netflix_Report.pdf", "application/pdf", width='stretch')
    else:
        st.error(f"PDF export failed: {pdf_err}")

st.markdown("---")
section_label("Project Overview")
st.markdown(
    """
<div class="nf-card"><h3>🎬 Netflix Recommendation System</h3>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;margin-top:14px;">
        <div><div class="section-label">Technology Stack</div><div class="meta" style="line-height:2.2;">🐍 Python 3.x<br>🌐 Streamlit<br>🐼 Pandas / NumPy<br>📊 Plotly<br>🤖 Scikit-Learn<br>📄 ReportLab</div></div>
        <div><div class="section-label">Machine Learning</div><div class="meta" style="line-height:2.2;">🔤 TF-IDF Vectorizer<br>📐 Cosine Similarity<br>🗂 Sparse Matrix (CSR)<br>🎯 Content-Based Filtering</div></div>
        <div><div class="section-label">Pages & Features</div><div class="meta" style="line-height:2.2;">✅ Home Dashboard<br>✅ Advanced Search<br>✅ ML Recommendations<br>✅ EDA & Analysis<br>✅ Compare Titles<br>✅ PDF/CSV/Excel Export</div></div>
      </div></div>""", unsafe_allow_html=True)
st.markdown("---")
section_label("Dataset Preview (Top 20)")
st.dataframe(rdf.head(20), hide_index=True, width='stretch')
st.markdown("""
<div style="background:rgba(70,211,105,.08);border:1px solid rgba(70,211,105,.3);border-radius:12px;padding:14px 20px;text-align:center;margin-top:20px;">
  <span style="color:#46d369;font-weight:700;font-size:16px;">✅ Report Generated Successfully</span>
</div>""", unsafe_allow_html=True)

nf_footer()

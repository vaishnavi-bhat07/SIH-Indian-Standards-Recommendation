import io
import os
import sqlite3
import subprocess
import sys
import time
from typing import List

import chromadb
from chromadb.utils import embedding_functions
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import pandas as pd
from pydantic import BaseModel
import pypdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
import requests

# ==========================================
# 1. DATABASE & DATA INITIALIZATION
# ==========================================
DB_PATH = "standards.db"
CSV_PATH = os.path.join("data", "standards.csv")
CHROMA_PATH = "./chroma_db"

def init_system_data():
    """Auto-creates sample dataset and indexes SQL & Vector DB if not present."""
    os.makedirs("data", exist_ok=True)
    
    if not os.path.exists(CSV_PATH):
        sample_data = [
            {
                "IS Number": "IS 10322 (Part 5/Sec 3)",
                "Title": "Luminaires - Particular Requirements - Luminaires for Road and Street Lighting",
                "Description": "Specifies requirements for road and street lighting luminaires using electric light sources.",
                "Scope": "Covers street lighting luminaires operating on supply voltages up to 1000V AC. Mandates mechanical strength, water protection, and thermal safety.",
                "Category": "Electrical",
                "Keywords": "LED, street light, lighting, outdoor, lamp, luminaire, pole light, 230V, road lighting",
                "Status": "Active",
                "Year": 2026,
                "Related Standards": "IS 16102 (Part 1); IS 12063",
                "References": "BIS CRS Order; MeitY Guidelines"
            },
            {
                "IS Number": "IS 12063",
                "Title": "Classification of Degrees of Protection Provided by Enclosures of Electrical Equipment (IP Code)",
                "Description": "Defines protection levels provided by equipment enclosures against dust, foreign objects, and water ingress.",
                "Scope": "Applies to all electrical equipment enclosures. Classifies protection levels such as IP65, IP66, and IP67 for indoor and outdoor environments.",
                "Category": "Electrical",
                "Keywords": "IP65, IP66, IP67, ingress protection, weatherproof, waterproof, dustproof, enclosure rating",
                "Status": "Active",
                "Year": 1987,
                "Related Standards": "IS 10322 (Part 5/Sec 3); IS 13252 (Part 1)",
                "References": "IEC 60529; BIS Bureau Guidelines"
            },
            {
                "IS Number": "IS 2925",
                "Title": "Specification for Industrial Safety Helmets",
                "Description": "Defines shock absorption, penetration resistance, and flame resistance requirements for industrial hard hats.",
                "Scope": "Applies to protective helmets worn by workers in construction sites, industrial plants, and underground mines.",
                "Category": "Safety",
                "Keywords": "safety helmet, hard hat, head protection, industrial PPE, construction safety",
                "Status": "Active",
                "Year": 1984,
                "Related Standards": "IS 5983; IS 10001",
                "References": "DGMS Standards; OSHA Guidelines"
            }
        ]
        df = pd.DataFrame(sample_data)
        df.to_csv(CSV_PATH, index=False)

    df_clean = pd.read_csv(CSV_PATH)
    
    # Populate SQLite Database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bis_standards (
            is_number TEXT PRIMARY KEY, title TEXT, description TEXT, scope TEXT,
            category TEXT, keywords TEXT, status TEXT, year INTEGER,
            related_standards TEXT, references_doc TEXT
        )
    """)
    for _, row in df_clean.iterrows():
        cursor.execute("""
            INSERT OR REPLACE INTO bis_standards VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, tuple(row))
    conn.commit()
    conn.close()

    # Populate Chroma Vector Store
    chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = chroma_client.get_or_create_collection(name="bis_standards", embedding_function=ef)
    
    if collection.count() == 0:
        documents, metadatas, ids = [], [], []
        for idx, row in df_clean.iterrows():
            documents.append(f"IS Code: {row['IS Number']}\nTitle: {row['Title']}\nScope: {row['Scope']}\nKeywords: {row['Keywords']}")
            metadatas.append({"is_number": str(row['IS Number']), "category": str(row['Category'])})
            ids.append(f"doc_{idx}")
        collection.add(documents=documents, metadatas=metadatas, ids=ids)

# Run Data Init
init_system_data()

# ==========================================
# 2. FASTAPI BACKEND & REPORTLAB PDF GENERATOR
# ==========================================
app = FastAPI(title="BIS Recommendation API")
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = chroma_client.get_or_create_collection(name="bis_standards", embedding_function=ef)

class ProcurementRequest(BaseModel):
    query: str
    top_k: int = 3

def get_sql_metadata(is_number: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT title, scope, category, related_standards, references_doc FROM bis_standards WHERE is_number = ?", (is_number,))
    row = cursor.fetchone()
    conn.close()
    return {"title": row[0], "scope": row[1], "category": row[2], "related_standards": row[3], "references": row[4]} if row else None

def get_recommendations(query: str, top_k: int):
    results = collection.query(query_texts=[query], n_results=top_k)
    recs = []
    if results["ids"] and len(results["ids"][0]) > 0:
        for idx, meta in enumerate(results["metadatas"][0]):
            is_num = meta["is_number"]
            dist = results["distances"][0][idx]
            conf = max(0.0, round((1.0 - (dist / 2.0)) * 100, 2))
            sql_data = get_sql_metadata(is_num)
            if sql_data:
                recs.append({
                    "is_number": is_num,
                    "title": sql_data["title"],
                    "category": sql_data["category"],
                    "confidence_score": f"{conf}%",
                    "reasoning": sql_data["scope"],
                    "related_standards": sql_data["related_standards"],
                    "mandatory_references": sql_data["references"]
                })
    return recs

@app.post("/recommend")
def recommend_endpoint(payload: ProcurementRequest):
    return {"recommendations": get_recommendations(payload.query, payload.top_k)}

@app.post("/generate-pdf")
def pdf_endpoint(payload: ProcurementRequest):
    recs = get_recommendations(payload.query, payload.top_k)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story, styles = [], getSampleStyleSheet()

    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontSize=16, textColor=colors.HexColor('#1E3A8A'))
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=8, leading=11)
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=9, textColor=colors.white)

    story.append(Paragraph("BIS Standard Compliance Certificate", title_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1E3A8A'), spaceAfter=10))
    story.append(Paragraph(f"<b>Specification Query:</b> <i>\"{payload.query}\"</i>", styles['Normal']))
    story.append(Spacer(1, 12))

    table_data = [[
        Paragraph("<b>IS Standard Code</b>", header_style),
        Paragraph("<b>Title & Category</b>", header_style),
        Paragraph("<b>Confidence</b>", header_style),
        Paragraph("<b>Applicable Scope</b>", header_style)
    ]]

    for r in recs:
        table_data.append([
            Paragraph(f"<b>{r['is_number']}</b>", body_style),
            Paragraph(f"{r['title']}<br/><b>Category:</b> {r['category']}", body_style),
            Paragraph(f"<font color='#059669'><b>{r['confidence_score']}</b></font>", body_style),
            Paragraph(r['reasoning'], body_style)
        ])

    table = Table(table_data, colWidths=[110, 150, 65, 195])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D1D5DB')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))

    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=bis_certificate.pdf"})

# ==========================================
# 3. STREAMLIT FRONTEND UI & RUNNER
# ==========================================
def run_streamlit():
    import streamlit as st
    st.set_page_config(page_title="BIS Standard Recommendation Engine", layout="wide")
    st.title("📋 AI BIS Standard Recommendation Engine (SIH PS 26108)")

    top_k = st.sidebar.slider("Top Recommendations (K)", 1, 5, 3)
    tab1, tab2 = st.tabs(["✍️ Manual Input", "📄 Tender PDF Upload"])
    query_text = ""

    with tab1:
        txt = st.text_area("Enter Procurement Requirement:", height=120)
        if txt: query_text = txt

    with tab2:
        pdf_file = st.file_uploader("Upload Tender PDF", type=["pdf"])
        if pdf_file:
            reader = pypdf.PdfReader(pdf_file)
            query_text = "".join([page.extract_text() for page in reader.pages if page.extract_text()])

    if st.button("🔍 Analyze & Recommend Standards", type="primary"):
        if not query_text.strip():
            st.warning("Please enter a specification query or upload a PDF.")
        else:
            payload = {"query": query_text, "top_k": top_k}
            res = requests.post("http://127.0.0.1:8000/recommend", json=payload)
            
            if res.status_code == 200:
                recs = res.json().get("recommendations", [])
                st.subheader(f"Matched Standards ({len(recs)})")
                
                for r in recs:
                    with st.expander(f"📌 {r['is_number']}: {r['title']} — Match: {r['confidence_score']}", expanded=True):
                        st.write(f"**Scope / Justification:** {r['reasoning']}")
                        st.write(f"**Mandatory References:** {r['mandatory_references']}")
                
                col1, col2 = st.columns(2)
                with col1:
                    df_exp = pd.DataFrame(recs)[["is_number", "title", "category", "confidence_score", "reasoning"]]
                    st.download_button("Download CSV Report", df_exp.to_csv(index=False).encode('utf-8'), "bis_report.csv", "text/csv")
                
                with col2:
                    pdf_res = requests.post("http://127.0.0.1:8000/generate-pdf", json=payload)
                    if pdf_res.status_code == 200:
                        st.download_button("📄 Download PDF Certificate", pdf_res.content, "bis_certificate.pdf", "application/pdf")

# Execution Entry Point
if __name__ == "__main__":
    if "RUN_STREAMLIT" in os.environ:
        run_streamlit()
    else:
        # Launch Uvicorn FastAPI in background, then open Streamlit
        import uvicorn
        import threading
        
        def start_fastapi():
            uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")
        
        t = threading.Thread(target=start_fastapi, daemon=True)
        t.start()
        time.sleep(2) # Allow FastAPI to start
        
        # Launch Streamlit process directly inside VSCode
        env = os.environ.copy()
        env["RUN_STREAMLIT"] = "1"
        subprocess.run([sys.executable, "-m", "streamlit", "run", __file__], env=env)
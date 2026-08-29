"""
Indian Standards Recommendation Engine - Complete API
Integrates database, embeddings, and recommendation logic
"""

import os
import sqlite3
import chromadb
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from chromadb.utils import embedding_functions

# Initialize FastAPI app
app = FastAPI(
    title="BIS Recommendation Engine API",
    description="AI-powered Indian Standards recommendation system",
    version="2.0.0"
)

# File paths
DB_PATH = "standards.db"
CHROMA_DB_PATH = "./chroma_db"

# Initialize ChromaDB
try:
    chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    collection = chroma_client.get_or_create_collection(
        name="bis_standards",
        embedding_function=sentence_transformer_ef
    )
    print("✅ ChromaDB initialized successfully")
except Exception as e:
    print(f"⚠️  ChromaDB initialization warning: {e}")

# Request/Response Models
class ProcurementRequest(BaseModel):
    query: str
    top_k: int = 3

class RecommendationResponse(BaseModel):
    procurement_query: str
    total_results: int
    recommendations: list

# Helper Functions
def get_sql_metadata(is_number: str):
    """Retrieve metadata from SQLite"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT title, description, scope, category, keywords, status, year, 
                   related_standards, references_doc 
            FROM bis_standards WHERE is_number = ?
        """, (is_number,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "title": row[0],
                "description": row[1],
                "scope": row[2],
                "category": row[3],
                "keywords": row[4],
                "status": row[5],
                "year": row[6],
                "related_standards": row[7],
                "references": row[8]
            }
        return None
    except Exception as e:
        print(f"Database error: {e}")
        return None

def fetch_recommendations(query: str, top_k: int):
    """Search vector database and fetch results"""
    try:
        results = collection.query(query_texts=[query], n_results=top_k)
        recommendations = []
        
        if results["ids"] and len(results["ids"][0]) > 0:
            distances = results["distances"][0]
            metadatas = results["metadatas"][0]
            
            for idx, meta in enumerate(metadatas):
                is_num = meta["is_number"]
                distance = distances[idx]
                # Confidence score: 0-100%
                confidence = max(0.0, round((1.0 - (distance / 2.0)) * 100, 2))
                
                # Get full metadata from SQLite
                sql_data = get_sql_metadata(is_num)
                
                if sql_data:
                    recommendations.append({
                        "is_number": is_num,
                        "title": sql_data["title"],
                        "category": sql_data["category"],
                        "confidence_score": f"{confidence}%",
                        "description": sql_data["description"],
                        "scope": sql_data["scope"],
                        "keywords": sql_data["keywords"],
                        "status": sql_data["status"],
                        "year": sql_data["year"],
                        "related_standards": sql_data["related_standards"],
                        "references": sql_data["references"]
                    })
        
        return recommendations
    except Exception as e:
        print(f"Search error: {e}")
        return []

# API Endpoints

@app.get("/")
async def root():
    """API Documentation"""
    return {
        "title": "BIS Recommendation Engine API",
        "version": "2.0.0",
        "endpoints": {
            "recommend": "POST /recommend - Get standard recommendations",
            "health": "GET /health - Check API status",
            "search": "POST /search - Search by IS number",
            "category": "GET /category/{category} - Browse by category",
            "docs": "GET /docs - Interactive API documentation"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM bis_standards")
        count = cursor.fetchone()[0]
        conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "standards_loaded": count,
            "vector_db": "active"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }, 500

@app.post("/recommend")
async def recommend_standards(payload: ProcurementRequest):
    """Main recommendation endpoint"""
    if not payload.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Procurement query cannot be empty."
        )
    
    recommendations = fetch_recommendations(payload.query, payload.top_k)
    
    return {
        "procurement_query": payload.query,
        "total_results": len(recommendations),
        "recommendations": recommendations
    }

@app.post("/search")
async def search_by_is_number(is_number: str):
    """Search by IS number"""
    if not is_number.strip():
        raise HTTPException(status_code=400, detail="IS number required")
    
    sql_data = get_sql_metadata(is_number)
    
    if not sql_data:
        raise HTTPException(
            status_code=404,
            detail=f"Standard {is_number} not found"
        )
    
    return {
        "is_number": is_number,
        "data": sql_data
    }

@app.get("/category/{category}")
async def get_by_category(category: str):
    """Get all standards in a category"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT is_number, title, description, keywords
            FROM bis_standards 
            WHERE category = ?
            ORDER BY is_number
        """, (category.title(),))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No standards found in category '{category}'"
            )
        
        standards = [
            {
                "is_number": r[0],
                "title": r[1],
                "description": r[2],
                "keywords": r[3]
            }
            for r in results
        ]
        
        return {
            "category": category.title(),
            "total_standards": len(standards),
            "standards": standards
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/categories")
async def get_all_categories():
    """Get all available categories"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT category, COUNT(*) as count
            FROM bis_standards 
            GROUP BY category
            ORDER BY count DESC
        """)
        
        results = cursor.fetchall()
        conn.close()
        
        categories = {
            r[0]: r[1]
            for r in results
        }
        
        return {
            "total_categories": len(categories),
            "categories": categories
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_statistics():
    """Get dataset statistics"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Total standards
        cursor.execute("SELECT COUNT(*) FROM bis_standards")
        total = cursor.fetchone()[0]
        
        # By category
        cursor.execute("""
            SELECT category, COUNT(*) 
            FROM bis_standards 
            GROUP BY category
        """)
        by_category = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By status
        cursor.execute("""
            SELECT status, COUNT(*) 
            FROM bis_standards 
            GROUP BY status
        """)
        by_status = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "total_standards": total,
            "by_category": by_category,
            "by_status": by_status
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Run with: uvicorn api_complete.py:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

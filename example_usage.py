"""
Example: Using Indian Standards Dataset Programmatically
Shows how to use the system without needing to run the API server
"""

import sqlite3
import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions

# Paths
DB_PATH = "standards.db"
CHROMA_DB_PATH = "./chroma_db"

class StandardsRecommender:
    """Programmatic interface to recommendations"""
    
    def __init__(self):
        """Initialize the recommender"""
        # Connect to database
        self.db_path = DB_PATH
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.chroma_client.get_or_create_collection(
            name="bis_standards",
            embedding_function=sentence_transformer_ef
        )
    
    def get_metadata(self, is_number: str):
        """Get standard metadata by IS number"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT title, description, scope, category, keywords, 
                   status, year, related_standards, references_doc 
            FROM bis_standards WHERE is_number = ?
        """, (is_number,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "is_number": is_number,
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
    
    def recommend(self, query: str, top_k: int = 3):
        """Get recommendations for a query"""
        results = self.collection.query(query_texts=[query], n_results=top_k)
        recommendations = []
        
        if results["ids"] and len(results["ids"][0]) > 0:
            for idx, (is_num, distance, meta) in enumerate(
                zip(results["ids"][0], results["distances"][0], results["metadatas"][0])
            ):
                confidence = max(0.0, round((1.0 - (distance / 2.0)) * 100, 2))
                metadata = self.get_metadata(is_num)
                
                if metadata:
                    metadata["confidence_score"] = confidence
                    recommendations.append(metadata)
        
        return recommendations
    
    def search_by_is_number(self, is_number: str):
        """Search for a specific standard"""
        return self.get_metadata(is_number)
    
    def get_category(self, category: str):
        """Get all standards in a category"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT is_number, title, description, keywords, category
            FROM bis_standards 
            WHERE category = ?
            ORDER BY is_number
        """, (category,))
        
        results = cursor.fetchall()
        conn.close()
        
        standards = [
            {
                "is_number": r[0],
                "title": r[1],
                "description": r[2],
                "keywords": r[3],
                "category": r[4]
            }
            for r in results
        ]
        
        return standards
    
    def get_all_categories(self):
        """Get all categories and counts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT category, COUNT(*) as count
            FROM bis_standards 
            GROUP BY category
            ORDER BY count DESC
        """)
        
        results = cursor.fetchall()
        conn.close()
        
        return {r[0]: r[1] for r in results}
    
    def get_statistics(self):
        """Get dataset statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total
        cursor.execute("SELECT COUNT(*) FROM bis_standards")
        total = cursor.fetchone()[0]
        
        # By category
        cursor.execute("""
            SELECT category, COUNT(*) 
            FROM bis_standards 
            GROUP BY category
        """)
        by_category = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "total_standards": total,
            "by_category": by_category
        }


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

if __name__ == "__main__":
    
    # Initialize
    print("📊 Initializing Standards Recommender...\n")
    recommender = StandardsRecommender()
    
    # ========================================================================
    # Example 1: Get Recommendations
    # ========================================================================
    print("="*70)
    print("Example 1: Get Recommendations for a Procurement Query")
    print("="*70)
    
    query = "concrete construction standards for buildings"
    print(f"\n🔍 Query: '{query}'")
    print(f"📊 Getting top 3 recommendations...\n")
    
    recommendations = recommender.recommend(query, top_k=3)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec['is_number']}: {rec['title']}")
        print(f"   Category: {rec['category']}")
        print(f"   Confidence: {rec['confidence_score']:.1f}%")
        print(f"   Scope: {rec['scope'][:80]}...")
        print(f"   Related: {rec['related_standards']}")
        print()
    
    # ========================================================================
    # Example 2: Search by IS Number
    # ========================================================================
    print("="*70)
    print("Example 2: Search for Specific Standard")
    print("="*70)
    
    is_num = "IS 456-2000"
    print(f"\n🔎 Searching for: {is_num}\n")
    
    result = recommender.search_by_is_number(is_num)
    
    if result:
        print(f"✅ Found: {result['title']}")
        print(f"   Category: {result['category']}")
        print(f"   Year: {result['year']}")
        print(f"   Status: {result['status']}")
        print(f"   Description: {result['description']}")
        print(f"   Scope: {result['scope']}")
        print(f"   Keywords: {result['keywords']}")
        print(f"   Related Standards: {result['related_standards']}")
        print(f"   References: {result['references']}")
    else:
        print(f"❌ Standard not found")
    
    print()
    
    # ========================================================================
    # Example 3: Browse by Category
    # ========================================================================
    print("="*70)
    print("Example 3: Browse Standards by Category")
    print("="*70)
    
    category = "Electrical"
    print(f"\n📂 Category: {category}\n")
    
    standards = recommender.get_category(category)
    
    print(f"Total: {len(standards)} standards\n")
    
    for i, std in enumerate(standards[:3], 1):  # Show first 3
        print(f"{i}. {std['is_number']}: {std['title']}")
        print(f"   Keywords: {std['keywords']}\n")
    
    print(f"... and {len(standards) - 3} more\n")
    
    # ========================================================================
    # Example 4: Get All Categories
    # ========================================================================
    print("="*70)
    print("Example 4: Get All Available Categories")
    print("="*70)
    
    print("\n📚 All Categories:\n")
    
    categories = recommender.get_all_categories()
    total = sum(categories.values())
    
    for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total) * 100
        print(f"   {category}: {count} standards ({percentage:.1f}%)")
    
    print()
    
    # ========================================================================
    # Example 5: Get Statistics
    # ========================================================================
    print("="*70)
    print("Example 5: Get Dataset Statistics")
    print("="*70)
    
    stats = recommender.get_statistics()
    
    print(f"\n📊 Statistics:\n")
    print(f"Total Standards: {stats['total_standards']}")
    print(f"\nBy Category:")
    
    for category, count in sorted(stats['by_category'].items(), key=lambda x: x[1], reverse=True):
        print(f"   {category}: {count}")
    
    print()
    
    # ========================================================================
    # Example 6: Multiple Queries
    # ========================================================================
    print("="*70)
    print("Example 6: Multiple Queries - Different Domains")
    print("="*70)
    
    test_queries = [
        "electrical wiring installation safety",
        "steel structure design",
        "worker protective equipment",
        "fire resistant building materials"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        recs = recommender.recommend(query, top_k=1)
        if recs:
            top = recs[0]
            print(f"   ✅ {top['is_number']}: {top['title'][:50]}... ({top['confidence_score']:.0f}%)")
    
    print("\n")
    
    # ========================================================================
    # Example 7: Using in Your Code
    # ========================================================================
    print("="*70)
    print("Example 7: Integration Pattern")
    print("="*70)
    
    print("""
# In your backend code:

from recommender import StandardsRecommender

recommender = StandardsRecommender()

# Get recommendations
results = recommender.recommend("procurement requirement", top_k=5)

# Return to frontend
for result in results:
    print(f"{result['is_number']}: {result['title']} ({result['confidence_score']}%)")

# Or search specific standard
standard = recommender.search_by_is_number("IS 456-2000")
print(standard['title'], standard['scope'])
""")
    
    print("\n✅ Done! All examples completed successfully.\n")

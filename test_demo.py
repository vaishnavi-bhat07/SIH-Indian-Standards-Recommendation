"""
Indian Standards Dataset - Demo & Testing Script
Tests all functionality and shows example outputs
"""

import sqlite3
import chromadb
from pathlib import Path
from chromadb.utils import embedding_functions

DB_PATH = "standards.db"
CHROMA_DB_PATH = "./chroma_db"

def test_database():
    """Test database connection and data"""
    print("\n" + "="*60)
    print("🧪 TEST 1: Database Connection")
    print("="*60)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"✅ Tables: {[t[0] for t in tables]}")
        
        # Count records
        cursor.execute("SELECT COUNT(*) FROM bis_standards")
        count = cursor.fetchone()[0]
        print(f"✅ Total standards: {count}")
        
        # Show categories
        cursor.execute("""
            SELECT category, COUNT(*) as count 
            FROM bis_standards 
            GROUP BY category
            ORDER BY count DESC
        """)
        print("\n📊 Standards by Category:")
        for cat, cnt in cursor.fetchall():
            print(f"   {cat}: {cnt}")
        
        # Show sample records
        print("\n📋 Sample Records:")
        cursor.execute("""
            SELECT is_number, title, category 
            FROM bis_standards 
            LIMIT 5
        """)
        for is_num, title, cat in cursor.fetchall():
            print(f"   {is_num}: {title[:50]}... ({cat})")
        
        conn.close()
        print("\n✅ Database test PASSED\n")
        return True
    
    except Exception as e:
        print(f"\n❌ Database test FAILED: {e}\n")
        return False

def test_embeddings():
    """Test ChromaDB and embeddings"""
    print("="*60)
    print("🧪 TEST 2: Vector Database & Embeddings")
    print("="*60)
    
    try:
        # Initialize ChromaDB
        print("📊 Initializing ChromaDB...")
        chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        
        sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        collection = chroma_client.get_or_create_collection(
            name="bis_standards",
            embedding_function=sentence_transformer_ef
        )
        print("✅ ChromaDB collection ready")
        
        # Count embeddings
        count = collection.count()
        print(f"✅ Total embeddings: {count}")
        
        print("\n✅ ChromaDB test PASSED\n")
        return True
    
    except Exception as e:
        print(f"\n❌ ChromaDB test FAILED: {e}\n")
        return False

def test_recommendations():
    """Test recommendation functionality"""
    print("="*60)
    print("🧪 TEST 3: Recommendation Search")
    print("="*60)
    
    try:
        # Initialize
        chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        collection = chroma_client.get_or_create_collection(
            name="bis_standards",
            embedding_function=sentence_transformer_ef
        )
        
        # Test queries
        test_queries = [
            "concrete construction standards",
            "electrical wiring safety",
            "steel structure design",
            "fire safety building",
            "worker safety equipment"
        ]
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        for query in test_queries:
            print(f"\n🔍 Query: '{query}'")
            
            # Search embeddings
            results = collection.query(query_texts=[query], n_results=3)
            
            if results["ids"] and len(results["ids"][0]) > 0:
                print("   Top Results:")
                for i, (is_num, distance, meta) in enumerate(
                    zip(results["ids"][0], results["distances"][0], results["metadatas"][0]), 1
                ):
                    confidence = max(0.0, round((1.0 - (distance / 2.0)) * 100, 2))
                    
                    # Get full info
                    cursor.execute("""
                        SELECT title, scope 
                        FROM bis_standards 
                        WHERE is_number = ?
                    """, (is_num,))
                    row = cursor.fetchone()
                    if row:
                        title, scope = row
                        print(f"   {i}. {is_num}: {title[:50]}...")
                        print(f"      Confidence: {confidence}%")
                        print(f"      Scope: {scope[:60]}...")
        
        conn.close()
        print("\n✅ Recommendation test PASSED\n")
        return True
    
    except Exception as e:
        print(f"\n❌ Recommendation test FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        return False

def test_direct_search():
    """Test direct IS number search"""
    print("="*60)
    print("🧪 TEST 4: Direct IS Number Search")
    print("="*60)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        test_standards = ["IS 456-2000", "IS 2148-2006", "IS 800-2007", "IS 1893-2016"]
        
        for is_num in test_standards:
            cursor.execute("""
                SELECT title, description, scope, category, year, status
                FROM bis_standards 
                WHERE is_number = ?
            """, (is_num,))
            
            row = cursor.fetchone()
            if row:
                title, desc, scope, cat, year, status = row
                print(f"\n📌 {is_num}")
                print(f"   Title: {title}")
                print(f"   Category: {cat}")
                print(f"   Year: {year}")
                print(f"   Status: {status}")
                print(f"   Scope: {scope[:80]}...")
        
        conn.close()
        print("\n✅ Direct search test PASSED\n")
        return True
    
    except Exception as e:
        print(f"\n❌ Direct search test FAILED: {e}\n")
        return False

def test_category_browse():
    """Test category browsing"""
    print("="*60)
    print("🧪 TEST 5: Category Browsing")
    print("="*60)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get all categories
        cursor.execute("""
            SELECT DISTINCT category 
            FROM bis_standards 
            ORDER BY category
        """)
        
        categories = [row[0] for row in cursor.fetchall()]
        print(f"\n✅ Found {len(categories)} categories:")
        print(f"   {', '.join(categories)}\n")
        
        # Show first 2 from each category
        for category in categories[:2]:
            print(f"📂 {category}:")
            cursor.execute("""
                SELECT is_number, title 
                FROM bis_standards 
                WHERE category = ?
                LIMIT 3
            """, (category,))
            
            for is_num, title in cursor.fetchall():
                print(f"   {is_num}: {title[:50]}...")
            print()
        
        conn.close()
        print("✅ Category browsing test PASSED\n")
        return True
    
    except Exception as e:
        print(f"\n❌ Category browsing test FAILED: {e}\n")
        return False

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  Indian Standards Recommendation Engine - Test Suite  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    results = {
        "Database": test_database(),
        "Embeddings": test_embeddings(),
        "Recommendations": test_recommendations(),
        "Direct Search": test_direct_search(),
        "Category Browse": test_category_browse()
    }
    
    print("="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    total_passed = sum(1 for v in results.values() if v)
    print(f"\nTotal: {total_passed}/{len(results)} tests passed")
    
    if total_passed == len(results):
        print("\n🎉 ALL TESTS PASSED - System is ready to use!\n")
    else:
        print("\n⚠️  Some tests failed - check setup\n")

if __name__ == "__main__":
    main()

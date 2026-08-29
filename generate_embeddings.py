"""
Indian Standards Dataset - Embedding Generation Script
Generates embeddings for all standards and stores in ChromaDB
"""

import sqlite3
import chromadb
from chromadb.utils import embedding_functions
from pathlib import Path

# Paths
db_file = Path(__file__).parent / "standards.db"
chroma_db_path = Path(__file__).parent / "chroma_db"

def generate_embeddings():
    """Generate embeddings for all standards"""
    
    if not db_file.exists():
        print(f"❌ Error: {db_file} not found. Run setup_database.py first.")
        return False
    
    try:
        print("🚀 Starting embedding generation...")
        
        # Initialize ChromaDB
        print("📊 Initializing ChromaDB...")
        chroma_client = chromadb.PersistentClient(path=str(chroma_db_path))
        
        # Initialize embedding function
        sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Get or create collection
        collection = chroma_client.get_or_create_collection(
            name="bis_standards",
            embedding_function=sentence_transformer_ef
        )
        print(f"✅ Collection initialized")
        
        # Connect to database
        conn = sqlite3.connect(str(db_file))
        cursor = conn.cursor()
        
        # Get all standards
        cursor.execute("""
            SELECT is_number, title, description, scope, keywords, category 
            FROM bis_standards
        """)
        standards = cursor.fetchall()
        
        print(f"📈 Found {len(standards)} standards to embed")
        
        # Embed each standard
        for i, (is_num, title, desc, scope, keywords, category) in enumerate(standards, 1):
            # Combine text for embedding (description + scope + keywords)
            embedding_text = f"{desc} {scope} {keywords}".strip()
            
            # Add to collection
            collection.add(
                ids=[is_num],
                documents=[embedding_text],
                metadatas=[{
                    "is_number": is_num,
                    "title": title,
                    "category": category
                }]
            )
            
            if i % 10 == 0:
                print(f"   ✅ Embedded {i}/{len(standards)} standards")
        
        print(f"✅ All {len(standards)} standards embedded successfully!")
        
        # Test the embedding
        print("\n🧪 Testing embedding search...")
        test_query = "concrete construction standards"
        results = collection.query(query_texts=[test_query], n_results=3)
        
        if results["ids"] and len(results["ids"][0]) > 0:
            print(f"✅ Search test successful! Found {len(results['ids'][0])} results for '{test_query}'")
            print("\n📋 Top Results:")
            for j, (id_val, meta) in enumerate(zip(results["ids"][0], results["metadatas"][0]), 1):
                print(f"   {j}. {id_val}: {meta['title'][:60]}...")
        
        conn.close()
        print("\n✅ Embedding generation complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    generate_embeddings()

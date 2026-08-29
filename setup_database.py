"""
Indian Standards Dataset - Database Setup Script
Loads CSV into SQLite and prepares data for AI embedding
"""

import pandas as pd
import sqlite3
import os
from pathlib import Path

# Get the data file path
data_file = Path(__file__).parent / "data" / "standards.csv"
db_file = Path(__file__).parent / "standards.db"

def setup_database():
    """Load CSV into SQLite database"""
    
    if not data_file.exists():
        print(f"❌ Error: {data_file} not found")
        return False
    
    try:
        # Read CSV
        print("📖 Reading CSV dataset...")
        df = pd.read_csv(data_file)
        print(f"✅ Loaded {len(df)} standards from CSV")
        
        # Create database connection
        print(f"💾 Creating database at {db_file}...")
        conn = sqlite3.connect(str(db_file))
        cursor = conn.cursor()
        
        # Drop existing table (for clean setup)
        cursor.execute("DROP TABLE IF EXISTS bis_standards")
        
        # Create table with proper schema
        cursor.execute("""
            CREATE TABLE bis_standards (
                is_number TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                scope TEXT,
                category TEXT,
                keywords TEXT,
                status TEXT,
                year INTEGER,
                related_standards TEXT,
                references_doc TEXT
            )
        """)
        
        # Insert data
        df.to_sql('bis_standards', conn, if_exists='append', index=False)
        
        conn.commit()
        
        # Verify
        cursor.execute("SELECT COUNT(*) FROM bis_standards")
        count = cursor.fetchone()[0]
        print(f"✅ Database created with {count} standards")
        
        # Show sample
        cursor.execute("SELECT is_number, title, category FROM bis_standards LIMIT 5")
        print("\n📋 Sample Records:")
        for row in cursor.fetchall():
            print(f"   {row[0]}: {row[1][:50]}... ({row[2]})")
        
        conn.close()
        print("\n✅ Database setup complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    setup_database()

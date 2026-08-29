# Indian Standards Recommendation Engine - Complete Setup Guide

**Status:** ✅ Production Ready  
**Last Updated:** 2026-08-29  
**Dataset:** 48 Verified BIS Standards

---

## 🚀 Quick Start (5 Minutes)

### Option 1: Automated Setup (Easiest)
```powershell
# Double-click: setup.bat
# OR run in PowerShell:
.\setup.bat
```

### Option 2: Manual Setup
```powershell
# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Setup database
python setup_database.py

# Step 3: Generate embeddings
python generate_embeddings.py

# Step 4: Run tests (optional)
python test_demo.py

# Step 5: Start API server
python -m uvicorn api_complete.py:app --reload --port 8000
```

---

## 📂 Project Structure

```
SIH-Indian-Standards-Recommendation/
├── data/
│   ├── standards.csv                    # 48 verified standards
│   ├── DATASET_DOCUMENTATION.md         # Complete guide
│   ├── VALIDATION_REPORT.md             # Quality report
│   └── QUICK_REFERENCE.md               # Quick lookup
│
├── setup_database.py                    # Load CSV into SQLite
├── generate_embeddings.py               # Create embeddings
├── api_complete.py                      # FastAPI server
├── test_demo.py                         # Test suite
│
├── setup.bat                            # Automated setup (Windows)
├── requirements.txt                     # Python dependencies
├── SETUP_AND_RUN.py                     # Setup guide (this format)
│
├── hack.py                              # Original API (reference)
├── standards.db                         # SQLite database (created)
└── chroma_db/                           # ChromaDB vectors (created)
```

---

## ⚙️ Detailed Setup Steps

### Step 1: Install Python Dependencies

**Using requirements.txt (Recommended):**
```powershell
pip install -r requirements.txt
```

**Or individually:**
```powershell
pip install pandas chromadb sentence-transformers fastapi uvicorn
```

**Output should show:**
```
Successfully installed pandas-2.0.3
Successfully installed chromadb-0.4.24
Successfully installed sentence-transformers-2.2.2
Successfully installed fastapi-0.104.1
Successfully installed uvicorn-0.24.0
```

---

### Step 2: Setup Database

**Run the setup script:**
```powershell
python setup_database.py
```

**Expected Output:**
```
📖 Reading CSV dataset...
✅ Loaded 48 standards from CSV
💾 Creating database at standards.db...
✅ Database created with 48 standards

📋 Sample Records:
   IS 456-2000: Code of practice for plain and reinforced concrete... (Construction)
   IS 875-1987: Code of practice for design loads (other than earthquake)... (Construction)
   IS 1904-1986: Code of practice for design, execution and supervision... (Construction)
   IS 1893-2016: Criteria for Earthquake Resistant Design of Structures... (Construction)
   IS 2148-2006: Code of practice for electrical wiring and appliances... (Electrical)

✅ Database setup complete!
```

**Files Created:**
- `standards.db` - SQLite database with 48 standards

---

### Step 3: Generate Embeddings

**Run the embedding script:**
```powershell
python generate_embeddings.py
```

**Expected Output:**
```
🚀 Starting embedding generation...
📊 Initializing ChromaDB...
✅ Collection initialized
📈 Found 48 standards to embed
   ✅ Embedded 10/48 standards
   ✅ Embedded 20/48 standards
   ✅ Embedded 30/48 standards
   ✅ Embedded 40/48 standards
✅ All 48 standards embedded successfully!

🧪 Testing embedding search...
✅ Search test successful! Found 3 results for 'concrete construction standards'

📋 Top Results:
   1. IS 456-2000: Code of practice for plain and reinforced concrete...
   2. IS 3370-2009: Specification for code of practice for concrete for dams...
   3. IS 875-1987: Code of practice for design loads (other than earthquake)...

✅ Embedding generation complete!
```

**Files Created:**
- `chroma_db/` - Vector database with embeddings

---

### Step 4: Verify Setup (Optional)

**Run the test suite:**
```powershell
python test_demo.py
```

**Expected Output:**
```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║  Indian Standards Recommendation Engine - Test Suite  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

============================================================
🧪 TEST 1: Database Connection
============================================================
✅ Tables: ['bis_standards']
✅ Total standards: 48

📊 Standards by Category:
   Construction: 13
   Materials: 11
   Electrical: 10
   Mechanical: 8
   Safety: 6
   Electronics: 5

📋 Sample Records:
   IS 456-2000: Code of practice for plain and reinforced concrete... (Construction)
   IS 875-1987: Code of practice for design loads... (Construction)
   ...

✅ Database test PASSED

============================================================
🧪 TEST 2: Vector Database & Embeddings
============================================================
📊 Initializing ChromaDB...
✅ ChromaDB collection ready
✅ Total embeddings: 48

✅ ChromaDB test PASSED

============================================================
🧪 TEST 3: Recommendation Search
============================================================

🔍 Query: 'concrete construction standards'
   Top Results:
   1. IS 456-2000: Code of practice for plain and reinforced concrete...
      Confidence: 92.5%
      Scope: Design and construction of buildings, bridges...

🔍 Query: 'electrical wiring safety'
   Top Results:
   1. IS 2148-2006: Code of practice for electrical wiring and appliances...
      Confidence: 88.3%
      ...

... (more queries) ...

✅ Recommendation test PASSED

========================================================
📊 TEST SUMMARY
========================================================
Database: ✅ PASSED
Embeddings: ✅ PASSED
Recommendations: ✅ PASSED
Direct Search: ✅ PASSED
Category Browse: ✅ PASSED

Total: 5/5 tests passed

🎉 ALL TESTS PASSED - System is ready to use!
```

---

### Step 5: Start the API Server

**Terminal 1 - Start Server:**
```powershell
python -m uvicorn api_complete.py:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**API is now running at:** `http://localhost:8000`

---

## 🔌 Testing the API

### Option A: Interactive Documentation (Browser)

1. **Open:** `http://localhost:8000/docs`
2. **See:** All endpoints with descriptions
3. **Test:** Click "Try it out" on any endpoint
4. **Execute:** View live responses

### Option B: Command Line (PowerShell)

**Terminal 2 - Run these tests:**

#### Test 1: Health Check
```powershell
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "standards_loaded": 48,
  "vector_db": "active"
}
```

#### Test 2: Get Recommendations (Main Feature)
```powershell
curl -X POST "http://localhost:8000/recommend" `
  -H "Content-Type: application/json" `
  -d '{"query": "concrete construction standards", "top_k": 3}'
```

**Response:**
```json
{
  "procurement_query": "concrete construction standards",
  "total_results": 3,
  "recommendations": [
    {
      "is_number": "IS 456-2000",
      "title": "Code of practice for plain and reinforced concrete",
      "category": "Construction",
      "confidence_score": "92.5%",
      "description": "Provides requirements for design, execution and supervision...",
      "scope": "Design and construction of buildings, bridges...",
      "keywords": "concrete, reinforcement, design, construction...",
      "status": "Active",
      "year": 2000,
      "related_standards": "IS 875, IS 1904, IS 2062, IS 3370...",
      "references": "SP 23, IS 10262"
    },
    {
      "is_number": "IS 3370-2009",
      "title": "Specification for code of practice for concrete for dams...",
      ...
    },
    ...
  ]
}
```

#### Test 3: Search by IS Number
```powershell
curl -X GET "http://localhost:8000/search?is_number=IS%20456-2000"
```

**Response:**
```json
{
  "is_number": "IS 456-2000",
  "data": {
    "title": "Code of practice for plain and reinforced concrete",
    "description": "Provides requirements for design...",
    "scope": "Design and construction of buildings, bridges...",
    "category": "Construction",
    "keywords": "concrete, reinforcement, design, construction...",
    "status": "Active",
    "year": 2000,
    "related_standards": "IS 875, IS 1904, IS 2062, IS 3370...",
    "references": "SP 23, IS 10262"
  }
}
```

#### Test 4: Get All Categories
```powershell
curl -X GET "http://localhost:8000/categories"
```

**Response:**
```json
{
  "total_categories": 6,
  "categories": {
    "Construction": 13,
    "Materials": 11,
    "Electrical": 10,
    "Mechanical": 8,
    "Safety": 6,
    "Electronics": 5
  }
}
```

#### Test 5: Browse Category
```powershell
curl -X GET "http://localhost:8000/category/Construction"
```

**Response:**
```json
{
  "category": "Construction",
  "total_standards": 13,
  "standards": [
    {
      "is_number": "IS 456-2000",
      "title": "Code of practice for plain and reinforced concrete",
      "description": "Provides requirements for design...",
      "keywords": "concrete, reinforcement, design..."
    },
    ...
  ]
}
```

#### Test 6: Get Statistics
```powershell
curl -X GET "http://localhost:8000/stats"
```

**Response:**
```json
{
  "total_standards": 48,
  "by_category": {
    "Construction": 13,
    "Materials": 11,
    "Electrical": 10,
    "Mechanical": 8,
    "Safety": 6,
    "Electronics": 5
  },
  "by_status": {
    "Active": 48
  }
}
```

---

## 🎯 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | API documentation |
| GET | `/health` | Health check |
| POST | `/recommend` | Get standard recommendations (Main feature) |
| GET | `/search` | Search by IS number |
| GET | `/categories` | Get all available categories |
| GET | `/category/{category}` | Browse standards by category |
| GET | `/stats` | Get dataset statistics |
| GET | `/docs` | Interactive Swagger documentation |
| GET | `/redoc` | ReDoc documentation |

---

## 🧪 Example Use Cases

### Use Case 1: Find Standards for Concrete Construction
```powershell
curl -X POST "http://localhost:8000/recommend" `
  -H "Content-Type: application/json" `
  -d '{"query": "concrete construction materials", "top_k": 5}'
```

### Use Case 2: Get All Safety Standards
```powershell
curl -X GET "http://localhost:8000/category/Safety"
```

### Use Case 3: Look Up Specific Standard
```powershell
curl -X GET "http://localhost:8000/search?is_number=IS%20800-2007"
```

### Use Case 4: Find Electrical Standards
```powershell
curl -X POST "http://localhost:8000/recommend" `
  -H "Content-Type: application/json" `
  -d '{"query": "electrical installation wiring", "top_k": 3}'
```

---

## 📊 Dataset Summary

- **Total Standards:** 48
- **Categories:** 6 (Construction, Electrical, Mechanical, Materials, Electronics, Safety)
- **Database:** SQLite (`standards.db`)
- **Embeddings:** ChromaDB (`chroma_db/`)
- **Vector Model:** Sentence Transformers (all-MiniLM-L6-v2)

---

## 🐛 Troubleshooting

### Issue: "standards.db not found"
```powershell
# Solution: Run database setup
python setup_database.py
```

### Issue: "ChromaDB collection not found"
```powershell
# Solution: Generate embeddings
python generate_embeddings.py
```

### Issue: "Port 8000 already in use"
```powershell
# Solution: Use different port
python -m uvicorn api_complete.py:app --reload --port 8001
```

### Issue: Slow embedding generation
```
# First run downloads the model (~100MB)
# This is normal, happens only once
# Subsequent runs use cached model
```

### Issue: Import errors
```powershell
# Solution: Reinstall dependencies
pip install --upgrade -r requirements.txt
```

---

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Database created: `python setup_database.py`
- [ ] Embeddings generated: `python generate_embeddings.py`
- [ ] Tests passed: `python test_demo.py`
- [ ] API started: `python -m uvicorn api_complete.py:app --reload`
- [ ] Health check works: `curl http://localhost:8000/health`
- [ ] Recommendation works: `curl -X POST http://localhost:8000/recommend ...`

---

## 📚 Documentation Files

- `SETUP_AND_RUN.py` - Detailed setup guide with examples
- `DATASET_DOCUMENTATION.md` - Complete dataset guide
- `VALIDATION_REPORT.md` - Data quality report
- `QUICK_REFERENCE.md` - Quick lookup guide
- `DATA_DELIVERY_SUMMARY.md` - Project summary

---

## 🎉 Success!

When you see:
- ✅ Database test PASSED
- ✅ Embeddings test PASSED
- ✅ Recommendation test PASSED
- ✅ Health check returns status: "healthy"
- ✅ Recommendation endpoint returns results

**Your system is ready for production!**

---

## 📞 Next Steps

1. **Frontend Integration:** Connect to `/recommend` endpoint
2. **Mobile App:** Use REST API to get recommendations
3. **Database Scaling:** Migrate to production database
4. **Model Enhancement:** Add more standards or categories
5. **Analytics:** Track recommendation accuracy and usage

---

**Made with ❤️ for Smart India Hackathon 2026**  
**Project:** SIH 26108 - BIS Indian Standards Recommendation Engine

"""
Quick Setup & Run Guide for Indian Standards Recommendation Engine
All-in-one commands to get everything working
"""

# ============================================================================
# STEP 1: Install Required Dependencies
# ============================================================================
# Run in PowerShell:

pip install pandas sqlite3 chromadb sentence-transformers fastapi uvicorn


# ============================================================================
# STEP 2: Setup Database
# ============================================================================
# Run in PowerShell from project root:

python setup_database.py

# Expected Output:
# ✅ Loaded 48 standards from CSV
# ✅ Database created with 48 standards
# ✅ Database setup complete!


# ============================================================================
# STEP 3: Generate Embeddings
# ============================================================================
# Run in PowerShell:

python generate_embeddings.py

# Expected Output:
# ✅ Collection initialized
# ✅ All 48 standards embedded successfully!
# ✅ Embedding generation complete!


# ============================================================================
# STEP 4: Run Tests (Optional - Verify Everything Works)
# ============================================================================
# Run in PowerShell:

python test_demo.py

# Expected Output:
# 🧪 TEST 1: Database Connection - ✅ PASSED
# 🧪 TEST 2: Vector Database & Embeddings - ✅ PASSED
# 🧪 TEST 3: Recommendation Search - ✅ PASSED
# 🧪 TEST 4: Direct IS Number Search - ✅ PASSED
# 🧪 TEST 5: Category Browsing - ✅ PASSED
# 🎉 ALL TESTS PASSED


# ============================================================================
# STEP 5: Start the API Server
# ============================================================================
# Terminal 1 - Run in PowerShell:

python -m uvicorn api_complete.py:app --reload --port 8000

# Expected Output:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete


# ============================================================================
# STEP 6: Test the API
# ============================================================================
# Terminal 2 - Run these PowerShell commands:

# Test 1: Health Check
curl -X GET "http://localhost:8000/health"

# Test 2: Get Recommendation (Main Feature)
curl -X POST "http://localhost:8000/recommend" `
  -H "Content-Type: application/json" `
  -d '{"query": "concrete construction standards", "top_k": 3}'

# Test 3: Search by IS Number
curl -X GET "http://localhost:8000/search?is_number=IS%20456-2000"

# Test 4: Get All Categories
curl -X GET "http://localhost:8000/categories"

# Test 5: Get Standards in a Category
curl -X GET "http://localhost:8000/category/Construction"

# Test 6: Get Statistics
curl -X GET "http://localhost:8000/stats"


# ============================================================================
# STEP 7: Access Interactive API Documentation
# ============================================================================
# Open in browser:
# http://localhost:8000/docs
# 
# Or using ReDoc:
# http://localhost:8000/redoc
#
# Here you can:
# - See all endpoints
# - View request/response models
# - Test endpoints directly


# ============================================================================
# COMPLETE AUTOMATION SCRIPT (Run Everything at Once)
# ============================================================================
# Create a file: run_all.ps1
# Copy content below and run: .\run_all.ps1

<#
$ErrorActionPreference = "Stop"

Write-Host "🚀 Starting Indian Standards Setup..." -ForegroundColor Green
Write-Host ""

# Step 1: Install dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
pip install pandas sqlite3 chromadb sentence-transformers fastapi uvicorn

# Step 2: Setup database
Write-Host "`n💾 Setting up database..." -ForegroundColor Yellow
python setup_database.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Database setup failed" -ForegroundColor Red
    exit 1
}

# Step 3: Generate embeddings
Write-Host "`n📊 Generating embeddings..." -ForegroundColor Yellow
python generate_embeddings.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Embedding generation failed" -ForegroundColor Red
    exit 1
}

# Step 4: Run tests
Write-Host "`n🧪 Running tests..." -ForegroundColor Yellow
python test_demo.py

Write-Host "`n✅ Setup complete!" -ForegroundColor Green
Write-Host "`nTo start the API server, run:" -ForegroundColor Cyan
Write-Host "python -m uvicorn api_complete.py:app --reload --port 8000" -ForegroundColor Cyan
#>


# ============================================================================
# API ENDPOINT EXAMPLES & EXPECTED OUTPUTS
# ============================================================================

# 1. Health Check
# GET /health
# Response:
# {
#   "status": "healthy",
#   "database": "connected",
#   "standards_loaded": 48,
#   "vector_db": "active"
# }


# 2. Main Recommendation Endpoint
# POST /recommend
# Body: {"query": "concrete construction", "top_k": 3}
# Response:
# {
#   "procurement_query": "concrete construction",
#   "total_results": 3,
#   "recommendations": [
#     {
#       "is_number": "IS 456-2000",
#       "title": "Code of practice for plain and reinforced concrete",
#       "category": "Construction",
#       "confidence_score": "92.5%",
#       "description": "Provides requirements for design...",
#       "scope": "Design and construction of buildings...",
#       "status": "Active",
#       "year": 2000,
#       "related_standards": "IS 875, IS 1904, IS 2062...",
#       "references": "SP 23, IS 10262"
#     },
#     ...
#   ]
# }


# 3. Search by IS Number
# GET /search?is_number=IS%20456-2000
# Response:
# {
#   "is_number": "IS 456-2000",
#   "data": {
#     "title": "Code of practice for plain and reinforced concrete",
#     "description": "...",
#     "scope": "...",
#     "category": "Construction",
#     "keywords": "concrete, reinforcement, design...",
#     "status": "Active",
#     "year": 2000,
#     "related_standards": "...",
#     "references": "..."
#   }
# }


# 4. Get All Categories
# GET /categories
# Response:
# {
#   "total_categories": 6,
#   "categories": {
#     "Construction": 13,
#     "Materials": 11,
#     "Electrical": 10,
#     "Mechanical": 8,
#     "Safety": 6,
#     "Electronics": 5
#   }
# }


# 5. Browse Category
# GET /category/Construction
# Response:
# {
#   "category": "Construction",
#   "total_standards": 13,
#   "standards": [
#     {
#       "is_number": "IS 456-2000",
#       "title": "Code of practice for plain and reinforced concrete",
#       "description": "...",
#       "keywords": "..."
#     },
#     ...
#   ]
# }


# 6. Get Statistics
# GET /stats
# Response:
# {
#   "total_standards": 48,
#   "by_category": {
#     "Construction": 13,
#     "Materials": 11,
#     "Electrical": 10,
#     "Mechanical": 8,
#     "Safety": 6,
#     "Electronics": 5
#   },
#   "by_status": {
#     "Active": 48
#   }
# }


# ============================================================================
# TROUBLESHOOTING
# ============================================================================

# Issue: "standards.db not found"
# Solution: Run setup_database.py first

# Issue: "ChromaDB collection not found"
# Solution: Run generate_embeddings.py after setup_database.py

# Issue: "Model not found" (sentence-transformers)
# Solution: Wait for first run - downloads model automatically (~50MB)

# Issue: Port 8000 already in use
# Solution: Use different port: --port 8001

# Issue: Dependencies not found
# Solution: pip install -r requirements.txt
# (Create requirements.txt with all packages listed above)


# ============================================================================
# FILES CREATED
# ============================================================================

# setup_database.py         - Load CSV into SQLite
# generate_embeddings.py    - Create embeddings in ChromaDB
# api_complete.py          - FastAPI server with all endpoints
# test_demo.py             - Test suite to verify setup
# run_all.ps1              - Automated setup script (Windows)


# ============================================================================
# QUICK CHECKLIST
# ============================================================================

# ✅ Install dependencies
# ✅ Run setup_database.py
# ✅ Run generate_embeddings.py
# ✅ Run test_demo.py (should show all ✅ PASSED)
# ✅ Start API server
# ✅ Test endpoints with curl or browser
# ✅ Access /docs for interactive API documentation


# ============================================================================
# YOU'RE READY TO GO!
# ============================================================================
# The system is now fully set up and ready to:
# - Recommend standards based on procurement queries
# - Search standards by IS number
# - Browse standards by category
# - Provide detailed metadata for each standard
# - Scale to production use

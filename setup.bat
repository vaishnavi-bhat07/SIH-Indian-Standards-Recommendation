@echo off
REM ============================================================================
REM Indian Standards Recommendation Engine - Automated Setup
REM Run this batch file to set everything up automatically
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║                                                                ║
echo ║  Indian Standards Recommendation Engine - Automated Setup      ║
echo ║                                                                ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python and try again
    pause
    exit /b 1
)

echo ✅ Python found

REM Step 1: Install dependencies
echo.
echo ════════════════════════════════════════════════════════════════
echo Step 1/5: Installing dependencies...
echo ════════════════════════════════════════════════════════════════
pip install pandas chromadb sentence-transformers fastapi uvicorn

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo ✅ Dependencies installed

REM Step 2: Setup database
echo.
echo ════════════════════════════════════════════════════════════════
echo Step 2/5: Setting up database...
echo ════════════════════════════════════════════════════════════════
python setup_database.py

if errorlevel 1 (
    echo ❌ Database setup failed
    pause
    exit /b 1
)
echo ✅ Database setup complete

REM Step 3: Generate embeddings
echo.
echo ════════════════════════════════════════════════════════════════
echo Step 3/5: Generating embeddings...
echo ════════════════════════════════════════════════════════════════
python generate_embeddings.py

if errorlevel 1 (
    echo ❌ Embedding generation failed
    pause
    exit /b 1
)
echo ✅ Embeddings generated

REM Step 4: Run tests
echo.
echo ════════════════════════════════════════════════════════════════
echo Step 4/5: Running tests...
echo ════════════════════════════════════════════════════════════════
python test_demo.py

if errorlevel 1 (
    echo ❌ Tests failed
    pause
    exit /b 1
)
echo ✅ All tests passed

REM Step 5: Ready
echo.
echo ════════════════════════════════════════════════════════════════
echo Step 5/5: Setup Complete!
echo ════════════════════════════════════════════════════════════════
echo.
echo 🎉 Everything is ready to use!
echo.
echo To start the API server, run:
echo   python -m uvicorn api_complete.py:app --reload --port 8000
echo.
echo Then access:
echo   - API Documentation: http://localhost:8000/docs
echo   - Test Endpoint: http://localhost:8000/health
echo.
echo ════════════════════════════════════════════════════════════════
echo.

pause

@echo off
title VeriTrade Setup
echo.
echo  ========================================
echo   VeriTrade - Customs Intelligence Platform
echo   "Verify Every Trade. Trust Every Decision."
echo  ========================================
echo.

echo [1/4] Setting up Backend...
cd backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q
if not exist ml_models\isolation_forest.joblib (
    echo Training ML models...
    python train_models.py
)
echo Backend ready!
cd ..

echo.
echo [2/4] Generating documents...
cd documents
python generate_docs.py
cd ..

echo.
echo [3/4] Setting up Frontend...
cd frontend
call npm install
cd ..

echo.
echo [4/4] Launching VeriTrade...
echo.
echo  Backend:   http://localhost:8000
echo  API Docs:  http://localhost:8000/docs
echo  Frontend:  http://localhost:5173
echo  Login:     OFF-2024-IND-047 / demo1234
echo.

start "VeriTrade Backend" cmd /k "cd backend && call venv\Scripts\activate && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3
start "VeriTrade Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo VeriTrade is running! Open http://localhost:5173 in your browser.
pause

#!/bin/bash
echo "╔══════════════════════════════════════════════════════╗"
echo "║      TradeMark Shield v2.0 — Setup & Launch          ║"  
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# Backend
echo "▶ Setting up backend..."
cd "$(dirname "$0")/backend"
pip install -r requirements.txt -q
echo "▶ Training ML models (1200 samples, 3 models)..."
python train_models.py
echo ""
echo "▶ Starting FastAPI backend on http://localhost:8000 ..."
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
sleep 3

# Frontend
echo "▶ Setting up frontend..."
cd "$(dirname "$0")/frontend"
npm install -q
echo ""
echo "▶ Starting React frontend on http://localhost:5173 ..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║  ✅ TradeMark Shield v2.0 is running!                ║"
echo "║                                                        ║"
echo "║  Frontend:  http://localhost:5173                      ║"
echo "║  Backend:   http://localhost:8000                      ║"
echo "║  API Docs:  http://localhost:8000/docs                 ║"
echo "║                                                        ║"
echo "║  Demo Login:                                           ║"
echo "║  Badge ID:  OFF-2024-IND-047                           ║"
echo "║  Password:  demo1234                                   ║"
echo "╚══════════════════════════════════════════════════════╝"
wait

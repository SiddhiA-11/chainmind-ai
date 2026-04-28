#!/bin/bash
# VeriTrade — Backend Startup Script
set -e

echo "🛡️  VeriTrade Backend Startup"
echo "================================"

cd "$(dirname "$0")"

# Train ML models if not present
if [ ! -f "ml_models/isolation_forest.joblib" ]; then
    echo "🤖 Training ML models..."
    python train_models.py
fi

# Create data directory
mkdir -p data uploads

echo "🚀 Starting FastAPI server on http://localhost:8000"
echo "📖 API Docs: http://localhost:8000/docs"
echo ""
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

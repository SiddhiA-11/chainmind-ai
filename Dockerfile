# Stage 1: Build the React Frontend
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Build the Python Backend
FROM python:3.11-slim
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend code
COPY backend/ ./backend/

# Copy the built frontend into backend/static
COPY --from=frontend-builder /app/frontend/dist ./backend/static

# Train models on first build (optional if models already exist, but running it to be safe based on original Dockerfile)
WORKDIR /app/backend
RUN python train_models.py

# Create necessary directories
RUN mkdir -p data uploads

# Start Uvicorn, respecting the PORT environment variable for Cloud Run
CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}

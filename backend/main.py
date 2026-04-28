"""ChainMind AI — Agentic Smart Supply Chain Resilience Platform"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routers import auth, agent, shipments, actions, analytics
import os

app = FastAPI(
    title="ChainMind AI API", 
    version="1.0.0", 
    description="Agentic supply chain disruption prediction and route optimization platform"
)

app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"]
)

# Mount uploads dir for shipments
uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(uploads_dir, exist_ok=True)
try:
    app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
except: pass

app.include_router(auth.router,       prefix="/auth",       tags=["Auth"])
app.include_router(agent.router,      prefix="/agent",      tags=["Agent"])
app.include_router(shipments.router,  prefix="/shipments",  tags=["Shipments"])
app.include_router(actions.router,    prefix="/actions",    tags=["Actions"])
app.include_router(analytics.router,  prefix="/analytics",  tags=["Analytics"])

from fastapi.responses import FileResponse

@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}

# SPA Catch-all (Must be at the end)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    assets_dir = os.path.join(static_dir, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    
    @app.get("/{full_path:path}")
    async def catch_all(full_path: str):
        file_path = os.path.join(static_dir, full_path)
        if os.path.isfile(file_path) and not full_path.startswith("api/"):
            return FileResponse(file_path)
        return FileResponse(os.path.join(static_dir, "index.html"))

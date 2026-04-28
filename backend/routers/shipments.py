from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List, Optional
from pydantic import BaseModel
import os, time, hashlib, uuid

router = APIRouter()
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

class ShipmentCreate(BaseModel):
    origin: str
    destination: str
    carrier: str
    mode: str
    priority: str
    deadline: Optional[str] = None
    cargo_type: Optional[str] = "General"

SHIPMENTS_DB = []

@router.post("/intake")
def create_shipment(shipment: ShipmentCreate):
    new_shipment = shipment.dict()
    new_shipment["shipment_id"] = f"SH-{int(time.time())}-{uuid.uuid4().hex[:4].upper()}"
    new_shipment["status"] = "Pending"
    SHIPMENTS_DB.append(new_shipment)
    return {"success": True, "shipment": new_shipment}

@router.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    contents = await file.read()
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files are supported")
    return {"success": True, "message": "Bulk manifest uploaded successfully", "rows_processed": len(contents.split(b'\n'))}

@router.get("/list")
def list_shipments():
    return {"shipments": SHIPMENTS_DB}

@router.get("/health")
def health():
    return {"status": "ok", "upload_dir": UPLOAD_DIR}

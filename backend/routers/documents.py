"""TradeMark Shield — Documents Router v2"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List
import os, time, hashlib

router = APIRouter()
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

SAMPLE_DOCS = [
    {"filename": "commercial_invoice_FORGED.pdf", "doc_type": "Commercial Invoice", "scenario": "forged_footwear"},
    {"filename": "packing_list_FORGED.pdf",       "doc_type": "Packing List",       "scenario": "forged_footwear"},
    {"filename": "bill_of_lading_FORGED.pdf",     "doc_type": "Bill of Lading",     "scenario": "forged_footwear"},
    {"filename": "certificate_of_origin_FORGED.pdf","doc_type":"Certificate of Origin","scenario":"forged_footwear"},
    {"filename": "commercial_invoice_LEGIT.pdf",  "doc_type": "Commercial Invoice", "scenario": "legitimate_electronics"},
    {"filename": "packing_list_LEGIT.pdf",        "doc_type": "Packing List",       "scenario": "legitimate_electronics"},
    {"filename": "bill_of_lading_LEGIT.pdf",      "doc_type": "Bill of Lading",     "scenario": "legitimate_electronics"},
    {"filename": "certificate_of_origin_LEGIT.pdf","doc_type":"Certificate of Origin","scenario":"legitimate_electronics"},
]

@router.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...), case_id: str = Form(""), category: str = Form("")):
    saved = []
    for f in files:
        contents = await f.read()
        if len(contents) > 50 * 1024 * 1024:
            raise HTTPException(400, f"{f.filename} exceeds 50MB")
        fhash = hashlib.sha256(contents[:4096]).hexdigest()[:16]
        ext = f.filename.rsplit(".", 1)[-1] if "." in f.filename else "pdf"
        fname = f"{case_id}_{fhash}.{ext}"
        fpath = os.path.join(UPLOAD_DIR, fname)
        with open(fpath, "wb") as fp: fp.write(contents)
        saved.append({"original": f.filename, "saved": fname, "size": len(contents), "hash": fhash})
    return {"success": True, "uploaded": len(saved), "files": saved}

@router.get("/sample-list")
def sample_list():
    return {"samples": SAMPLE_DOCS}

@router.get("/health")
def health():
    return {"status": "ok", "upload_dir": UPLOAD_DIR}

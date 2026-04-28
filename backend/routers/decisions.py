"""TradeMark Shield — Decisions Router v2"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import json, os, time

router = APIRouter()
DECISIONS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "decisions.json")

def load():
    if not os.path.exists(DECISIONS_FILE): return {"decisions": []}
    with open(DECISIONS_FILE) as f: return json.load(f)

def save(d):
    os.makedirs(os.path.dirname(DECISIONS_FILE), exist_ok=True)
    with open(DECISIONS_FILE, "w") as f: json.dump(d, f, indent=2)

class DecisionReq(BaseModel):
    case_id: str; action: str; remarks: str = ""; officer_badge: str = ""
    officer_name: str = ""; trust_score: int = 0; risk_level: str = "MEDIUM"

@router.post("/submit")
def submit_decision(r: DecisionReq):
    db = load()
    entry = {
        "case_id": r.case_id, "action": r.action, "remarks": r.remarks,
        "officer_badge": r.officer_badge, "officer_name": r.officer_name,
        "trust_score": r.trust_score, "risk_level": r.risk_level,
        "decided_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp": int(time.time()),
    }
    db["decisions"].append(entry)
    save(db)
    return {"success": True, "decision": entry}

@router.get("/history")
def get_history():
    db = load()
    return {"decisions": sorted(db["decisions"], key=lambda x: x.get("timestamp", 0), reverse=True)}

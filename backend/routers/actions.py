from fastapi import APIRouter
from pydantic import BaseModel
import time

router = APIRouter()

class ActionRequest(BaseModel):
    shipment_id: str
    action: str  # reroute, hold, expedite, switch_carrier, escalate
    reason: str

ACTIONS_DB = []

@router.post("/execute")
def execute_action(req: ActionRequest):
    action_record = {
        "shipment_id": req.shipment_id,
        "action": req.action,
        "reason": req.reason,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "approved"
    }
    ACTIONS_DB.append(action_record)
    return {"success": True, "action_record": action_record}

@router.get("/history/{shipment_id}")
def get_action_history(shipment_id: str):
    history = [a for a in ACTIONS_DB if a["shipment_id"] == shipment_id]
    return {"shipment_id": shipment_id, "history": history}

@router.get("/all")
def get_all_actions():
    return {"actions": ACTIONS_DB}

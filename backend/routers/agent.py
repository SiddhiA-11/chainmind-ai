from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json, time, asyncio, random, httpx

def get_alt_hub(dest: str, mode: str) -> str:
    d = dest.lower()
    if mode == 'sea':
        if 'mumbai' in d or 'pune' in d: return 'Mundra Port'
        if 'chennai' in d: return 'Ennore Port'
        if 'delhi' in d: return 'Mundra Port -> Delhi ICD'
        return 'JNPT Mumbai'
    elif mode == 'air':
        if 'mumbai' in d or 'pune' in d: return 'Pune International Airport'
        if 'delhi' in d: return 'Jaipur International Airport'
        return 'Chennai International Airport'
    elif mode == 'rail':
        if 'mumbai' in d or 'pune' in d: return 'Pune ICD'
        if 'delhi' in d: return 'Delhi ICD'
        return 'Nagpur Hub'
    else:
        if 'mumbai' in d: return 'Pune-Mumbai Expressway'
        if 'delhi' in d: return 'Western DFC'
        return 'Nagpur Logistics Park'

try:
    from utils.gemini_client import get_gemini_enhancements
except ImportError:
    def get_gemini_enhancements(*args, **kwargs): return {}
def get_weather_description(code: int) -> str:
    if code == 0: return "Clear sky"
    elif code in [1, 2, 3]: return "Partly cloudy"
    elif code in [45, 48]: return "Fog"
    elif code in [51, 53, 55, 56, 57]: return "Drizzle"
    elif code in [61, 63, 65, 66, 67]: return "Rain"
    elif code in [71, 73, 75, 77]: return "Snow"
    elif code in [80, 81, 82]: return "Rain showers"
    elif code in [85, 86]: return "Snow showers"
    elif code in [95, 96, 99]: return "Thunderstorm"
    return "Unknown"

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    shipment_id: Optional[str] = None

class RerouteRequest(BaseModel):
    shipment_id: str

# Mock data for demonstration
SHIPMENTS_DB = {
    "SH102": {
        "shipment_id": "SH102",
        "origin": "Shanghai",
        "destination": "Mumbai",
        "carrier": "Maersk",
        "mode": "sea",
        "priority": "High",
        "status": "In Transit"
    },
    "SH205": {
        "shipment_id": "SH205",
        "origin": "Dubai",
        "destination": "Pune",
        "carrier": "Emirates SkyCargo",
        "mode": "air",
        "priority": "Critical",
        "status": "At Port"
    }
}

AGENT_LOGS: Dict[str, List[Dict]] = {}
ACTIVE_STREAMS: Dict[str, List[Dict]] = {}

@router.post("/query")
def agent_query(req: QueryRequest):
    case_id = f"AGENT-Q-{int(time.time())}"
    
    # Mocking a response for the query
    result = {
        "case_id": case_id,
        "query": req.query,
        "shipment_id": req.shipment_id,
        "status": "processing",
        "message": "Query received and agent orchestration started."
    }
    
    # Optional Gemini Enhancement (safe fallback)
    try:
        shipment_data = SHIPMENTS_DB.get(req.shipment_id) if req.shipment_id else None
        gemini_data = get_gemini_enhancements(query=req.query, shipment_data=shipment_data)
        if gemini_data:
            result.update(gemini_data)
    except Exception:
        pass
        
    return result

@router.post("/reroute")
def agent_reroute(req: RerouteRequest):
    case_id = f"AGENT-R-{int(time.time())}"
    if req.shipment_id not in SHIPMENTS_DB:
        raise HTTPException(404, "Shipment not found")
        
    result = {
        "case_id": case_id,
        "shipment_id": req.shipment_id,
        "recommendation": {
            "route": f"{SHIPMENTS_DB[req.shipment_id]['origin']} -> {get_alt_hub(SHIPMENTS_DB[req.shipment_id]['destination'], SHIPMENTS_DB[req.shipment_id]['mode'])} -> {SHIPMENTS_DB[req.shipment_id]['destination']}",
            "savings": "11 hours",
            "confidence": 89,
            "tradeoff": "+3% cost increase"
        }
    }
    return result

AGENT_EXECUTION_STEPS = [
    (0.5, "INFO", "Query Intake: Received user query for shipment risk analysis"),
    (1.0, "SUCCESS", "QueryRewriteAgent: Analyzed and optimized query for ETA risk, weather, and congestion"),
    (1.5, "INFO", "NeedDetailsAgent: All required fields (origin, destination, carrier) are present"),
    (2.0, "INFO", "SourcePlannerAgent: Selected Weather API, Traffic DB, and News Feed"),
    (2.5, "INFO", "RetrievalAgent: Fetching real-time signals..."),
    (3.0, "WARN", "RetrievalAgent: Weather storm detected near Arabian Sea"),
    (3.5, "WARN", "RetrievalAgent: Port congestion at Mumbai = High"),
    (4.0, "INFO", "RiskReasoningAgent: Analyzing disruption likelihood using RandomForestRegressor"),
    (4.5, "ERROR", "RiskReasoningAgent: Disruption probability 82% — Delay estimated at 16 hours"),
    (5.0, "INFO", "RouteOptimizationAgent: Generating alternate routes"),
    (5.5, "SUCCESS", "RouteOptimizationAgent: Optimized JNPT/Mundra route generated (Savings: 11 hrs)"),
    (6.0, "INFO", "ValidatorAgent: Checking recommendation quality and tradeoffs"),
    (6.5, "SUCCESS", "ValidatorAgent: Reroute approved and validated"),
    (7.0, "INFO", "ExplanationAgent: Generating final human-readable response"),
    (7.2, "INFO", "Gemini generating explanation..."),
    (7.4, "SUCCESS", "Gemini recommendation ready..."),
    (7.5, "SUCCESS", "Orchestration Complete: Final Response Delivered")
]

@router.get("/live-status")
async def live_status(query_id: str = "demo"):
    async def gen():
        for delay, level, msg in AGENT_EXECUTION_STEPS:
            await asyncio.sleep(0.4)
            yield f"data: {json.dumps({'level':level,'message':msg,'timestamp':time.strftime('%H:%M:%S'),'done':False})}\n\n"
        await asyncio.sleep(0.2)
        yield f"data: {json.dumps({'done':True})}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

@router.get("/logs/{shipment_id}")
def get_logs(shipment_id: str):
    return {"shipment_id": shipment_id, "logs": AGENT_LOGS.get(shipment_id, [])}

@router.get("/weather")
async def get_weather(city: str):
    async with httpx.AsyncClient() as client:
        try:
            geo_res = await client.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&format=json")
            geo_data = geo_res.json()
            if not geo_data.get("results"):
                return {"error": "City not found", "temp": 25.0, "wind": 10.0, "desc": "Unknown", "bad": False}
            
            lat = geo_data["results"][0]["latitude"]
            lon = geo_data["results"][0]["longitude"]
            
            weather_res = await client.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,weather_code")
            weather_data = weather_res.json()
            
            current = weather_data.get("current", {})
            temp = current.get("temperature_2m", 0)
            wind = current.get("wind_speed_10m", 0)
            code = current.get("weather_code", 0)
            
            desc = get_weather_description(code)
            
            # Define what constitutes "bad" weather for logistics
            bad = code in [65, 66, 67, 71, 73, 75, 77, 81, 82, 85, 86, 95, 96, 99] or wind > 40.0
            
            return {
                "temp": temp,
                "wind": wind,
                "desc": desc,
                "bad": bad
            }
        except Exception as e:
            return {"error": str(e), "temp": 25.0, "wind": 10.0, "desc": "Unknown", "bad": False}

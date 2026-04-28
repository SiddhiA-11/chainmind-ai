from fastapi import APIRouter
import random
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/summary")
def summary():
    return {
        "total_shipments": 2450,
        "delays_prevented": 312,
        "on_time_pct": 94.2,
        "active_alerts": 18,
        "avg_route_savings_hrs": 14.5,
        "high_risk_routes": 5,
        "total_savings_usd": 1250000
    }

@router.get("/charts/delay-trends")
def delay_trends():
    base = datetime.now() - timedelta(days=30)
    data = []
    t = 80
    for i in range(30):
        d = base + timedelta(days=i)
        t += random.randint(-5, 8)
        data.append({
            "date": d.strftime("%b %d"),
            "total_shipments": t,
            "delayed": int(t * random.uniform(0.05, 0.15)),
            "prevented": int(t * random.uniform(0.1, 0.2))
        })
    return data

@router.get("/charts/risk-factors")
def risk_factors():
    return [
        {"name": "Weather/Storms", "value": 45, "color": "#3B82F6"},
        {"name": "Port Congestion", "value": 30, "color": "#F59E0B"},
        {"name": "Customs Delay", "value": 15, "color": "#EF4444"},
        {"name": "Carrier Reliability", "value": 10, "color": "#8B5CF6"}
    ]

@router.get("/insights/risky-routes")
def risky_routes():
    return [
        {"route": "Shanghai → Los Angeles", "risk_score": 85, "main_factor": "Port Congestion"},
        {"route": "Rotterdam → New York", "risk_score": 72, "main_factor": "Weather"},
        {"route": "Shenzhen → Mumbai", "risk_score": 68, "main_factor": "Customs Queue"},
        {"route": "Dubai → London", "risk_score": 54, "main_factor": "Fuel Volatility"}
    ]

@router.get("/insights/top-carriers")
def top_carriers():
    return [
        {"name": "Maersk", "reliability": 96, "avg_delay_hrs": 2.1},
        {"name": "MSC", "reliability": 92, "avg_delay_hrs": 4.5},
        {"name": "CMA CGM", "reliability": 89, "avg_delay_hrs": 6.2},
        {"name": "Hapag-Lloyd", "reliability": 85, "avg_delay_hrs": 8.0}
    ]

@router.get("/heatmap/disruptions")
def disruptions_heatmap():
    return [
        {"location": "Los Angeles Port", "lat": 33.74, "lng": -118.26, "risk": 88, "type": "Congestion"},
        {"location": "Suez Canal", "lat": 30.58, "lng": 32.34, "risk": 75, "type": "Traffic"},
        {"location": "Shanghai Port", "lat": 31.23, "lng": 121.47, "risk": 60, "type": "Weather"},
        {"location": "Mumbai Port", "lat": 18.94, "lng": 72.83, "risk": 82, "type": "Customs"}
    ]

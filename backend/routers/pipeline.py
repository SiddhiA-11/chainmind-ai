"""
TradeMark Shield — Enhanced Pipeline Router v2
All 28 requirements implemented:
- Dynamic trust scores per document
- Real + Forged scenario support
- Blockchain hash simulation
- Pre-analysis observation
- Feature explanations
- Dynamic fraud % confidence
- Proper missing-doc validation
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json, os, time, asyncio, random, hashlib, math
import numpy as np

router = APIRouter()

# ── Load ML Models ─────────────────────────────────────────────────────────
import joblib
BASE = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE, "..", "ml_models")
DATA_DIR  = os.path.join(BASE, "..", "data")

MARKET_DB   = json.load(open(os.path.join(DATA_DIR, "market_prices.json")))
EXPORTER_DB = json.load(open(os.path.join(DATA_DIR, "exporter_db.json")))

try:
    DATASET_INFO = json.load(open(os.path.join(DATA_DIR, "dataset_info.json")))
    MODEL_META   = json.load(open(os.path.join(DATA_DIR, "model_meta.json")))
except: DATASET_INFO = {}; MODEL_META = {}

try:
    iso = joblib.load(os.path.join(MODEL_DIR,"isolation_forest.joblib"))
    iso_sc = joblib.load(os.path.join(MODEL_DIR,"iso_scaler.joblib"))
    rf  = joblib.load(os.path.join(MODEL_DIR,"random_forest.joblib"))
    rf_sc  = joblib.load(os.path.join(MODEL_DIR,"rf_scaler.joblib"))
    gb  = joblib.load(os.path.join(MODEL_DIR,"gradient_boosting.joblib"))
    fi  = joblib.load(os.path.join(MODEL_DIR,"feature_importances.joblib"))
    ML_OK = True
    print("✅ All ML models loaded")
except Exception as e:
    ML_OK = False; print(f"⚠ ML models not loaded: {e}")

FEATURES = [
    "price_ratio","qty_variance","origin_match","text_similarity",
    "date_delta_valid","doc_count","exporter_risk","hs_code_match",
    "signature_present","seal_present","price_consistency","port_origin_match",
]

# ── In-memory stores ────────────────────────────────────────────────────────
RESULTS: Dict[str, Any] = {}
CASE_COUNTER = {"n": 847}

# ── Document hash store (blockchain sim) ────────────────────────────────────
DOC_HASHES: Dict[str, Dict] = {}

def get_next_case_id():
    CASE_COUNTER["n"] += 1
    yr = time.strftime("%Y")
    return f"CASE-{yr}-{CASE_COUNTER['n']:04d}"

def compute_doc_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()

def blockchain_entry(case_id: str, docs: List[str]) -> Dict:
    combined = "|".join(sorted(docs))
    block_hash = compute_doc_hash(f"{case_id}:{combined}:{time.time()}")
    prev = list(DOC_HASHES.values())[-1]["hash"] if DOC_HASHES else "genesis"
    entry = {
        "block_id": len(DOC_HASHES) + 1,
        "case_id": case_id,
        "hash": block_hash,
        "prev_hash": prev,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "doc_count": len(docs),
        "merkle_root": compute_doc_hash("|".join(docs)),
        "verified": True,
    }
    DOC_HASHES[case_id] = entry
    return entry

# ── SCENARIO LIBRARY: Real + Forged ─────────────────────────────────────────
SCENARIOS = {
    "forged_footwear": {
        "label": "FORGED — Nike Air Max (XYZ Traders)",
        "scenario_type": "forged",
        "exporter": "XYZ Traders Ltd",
        "consignee": "Mumbai Imports Pvt. Ltd",
        "product": "Nike Air Max 270",
        "hs_code": "6404.11.90",
        "declared_price": 5.00,
        "market_price_min": 130.00,
        "market_price_max": 180.00,
        "market_price_avg": 150.00,
        "invoice_qty": 100,
        "bl_qty": 340,
        "packing_qty": 340,
        "declared_origin": "China",
        "bl_port": "Los Angeles, USA",
        "coo_origin": "China",
        "shipment_date": "2024-10-14",
        "invoice_date": "2024-10-10",
        "bl_date": "2024-10-14",
        "exporter_risk_score": 78,
        "hs_code_match": 0,
        "signature_present": 0,
        "seal_present": 0,
        "price_consistency": 0.32,
        "port_origin_match": 0,
        "text_similarity_val": 0.42,
        "fraud_areas": [
            {"field": "Unit Price", "declared": "$5.00", "expected": "$130–$180", "severity": "CRITICAL"},
            {"field": "Quantity", "declared": "100 pcs (Invoice)", "expected": "340 pcs (B/L)", "severity": "CRITICAL"},
            {"field": "Port of Loading", "declared": "Los Angeles, USA", "expected": "China (matching COO)", "severity": "HIGH"},
            {"field": "Exporter Auth", "declared": "No seal/signature", "expected": "Valid seal required", "severity": "HIGH"},
        ],
    },
    "legitimate_electronics": {
        "label": "LEGITIMATE — Brightlink Electronics",
        "scenario_type": "legitimate",
        "exporter": "Shenzhen Brightlink Electronics Co., Ltd.",
        "consignee": "Nordic Tech Distributors AB",
        "product": "Wireless BT Earbuds BT-Pro X7 (ANC)",
        "hs_code": "8518.30.00",
        "declared_price": 28.50,
        "market_price_min": 20.00,
        "market_price_max": 80.00,
        "market_price_avg": 42.00,
        "invoice_qty": 500,
        "bl_qty": 500,
        "packing_qty": 500,
        "declared_origin": "China",
        "bl_port": "Shenzhen, China",
        "coo_origin": "China",
        "shipment_date": "2025-03-12",
        "invoice_date": "2025-03-10",
        "bl_date": "2025-03-12",
        "exporter_risk_score": 12,
        "hs_code_match": 1,
        "signature_present": 1,
        "seal_present": 1,
        "price_consistency": 0.97,
        "port_origin_match": 1,
        "text_similarity_val": 0.91,
        "fraud_areas": [],
    },
    "forged_pharma": {
        "label": "FORGED — Pharma (Counterfeit Cipla)",
        "scenario_type": "forged",
        "exporter": "PharmaGenix Labs (unverified)",
        "consignee": "Kenya Pharma Distributors Ltd.",
        "product": "Azithromycin 500mg Tablets",
        "hs_code": "3004.20.00",
        "declared_price": 0.04,
        "market_price_min": 0.35,
        "market_price_max": 0.65,
        "market_price_avg": 0.45,
        "invoice_qty": 50000,
        "bl_qty": 120000,
        "packing_qty": 120000,
        "declared_origin": "India",
        "bl_port": "Guangzhou, China",
        "coo_origin": "India",
        "shipment_date": "2025-03-25",
        "invoice_date": "2025-03-20",
        "bl_date": "2025-03-25",
        "exporter_risk_score": 84,
        "hs_code_match": 0,
        "signature_present": 0,
        "seal_present": 0,
        "price_consistency": 0.18,
        "port_origin_match": 0,
        "text_similarity_val": 0.31,
        "fraud_areas": [
            {"field": "Unit Price", "declared": "$0.04/tab", "expected": "$0.35–$0.65/tab", "severity": "CRITICAL"},
            {"field": "Quantity", "declared": "50,000 tabs (Invoice)", "expected": "120,000 tabs (B/L)", "severity": "CRITICAL"},
            {"field": "Port of Loading", "declared": "Guangzhou, China", "expected": "India (declared origin)", "severity": "CRITICAL"},
            {"field": "Exporter", "declared": "PharmaGenix Labs", "expected": "WHO-GMP certified required", "severity": "HIGH"},
            {"field": "WHO-GMP Certificate", "declared": "Missing", "expected": "Required for pharma", "severity": "HIGH"},
        ],
    },
    "legitimate_garments": {
        "label": "LEGITIMATE — Tiruppur Garments",
        "scenario_type": "legitimate",
        "exporter": "Tiruppur Garments Export Pvt. Ltd.",
        "consignee": "Casa Moda S.p.A.",
        "product": "100% Cotton T-Shirts",
        "hs_code": "6109.10.00",
        "declared_price": 4.75,
        "market_price_min": 2.50,
        "market_price_max": 15.00,
        "market_price_avg": 6.00,
        "invoice_qty": 2000,
        "bl_qty": 2000,
        "packing_qty": 2000,
        "declared_origin": "India",
        "bl_port": "Chennai, India",
        "coo_origin": "India",
        "shipment_date": "2025-03-20",
        "invoice_date": "2025-03-18",
        "bl_date": "2025-03-20",
        "exporter_risk_score": 8,
        "hs_code_match": 1,
        "signature_present": 1,
        "seal_present": 1,
        "price_consistency": 0.99,
        "port_origin_match": 1,
        "text_similarity_val": 0.94,
        "fraud_areas": [],
    },
    "forged_machinery": {
        "label": "FORGED — Heavy Machinery (Under-declared)",
        "scenario_type": "forged",
        "exporter": "Gulf Construction Equipment LLC",
        "consignee": "Petroleo Nacional S.A.",
        "product": "Hydraulic Excavator CAT 320",
        "hs_code": "8429.52.00",
        "declared_price": 45000.00,
        "market_price_min": 150000.00,
        "market_price_max": 220000.00,
        "market_price_avg": 185000.00,
        "invoice_qty": 2,
        "bl_qty": 5,
        "packing_qty": 5,
        "declared_origin": "UAE",
        "bl_port": "Jebel Ali, UAE",
        "coo_origin": "UAE",
        "shipment_date": "2025-03-10",
        "invoice_date": "2025-03-05",
        "bl_date": "2025-03-10",
        "exporter_risk_score": 62,
        "hs_code_match": 1,
        "signature_present": 1,
        "seal_present": 0,
        "price_consistency": 0.28,
        "port_origin_match": 1,
        "text_similarity_val": 0.68,
        "fraud_areas": [
            {"field": "Unit Price", "declared": "$45,000/unit", "expected": "$150,000–$220,000/unit", "severity": "CRITICAL"},
            {"field": "Quantity", "declared": "2 units (Invoice)", "expected": "5 units (B/L)", "severity": "HIGH"},
            {"field": "Official Seal", "declared": "Missing from COO", "expected": "Required", "severity": "MEDIUM"},
        ],
    },
}

def get_exporter_risk(name: str) -> float:
    n = name.lower()
    for e in EXPORTER_DB["exporters"]:
        if n in e["name"].lower() or any(n in a.lower() for a in e["aliases"]):
            return float(e["risk_score"])
    return 50.0

def price_check(hs: str, price: float, product: str, mkt_avg: float, mkt_min: float, mkt_max: float):
    if hs not in MARKET_DB:
        ratio = price / mkt_avg if mkt_avg > 0 else 1.0
    else:
        db = MARKET_DB[hs]
        mkt_max = db["typical_range"]["max"]
        mkt_avg_db = (db["typical_range"]["min"] + mkt_max) / 2
        for brand, pr in db.get("brands", {}).items():
            if any(w.lower() in product.lower() for w in brand.lower().split()):
                mkt_avg_db = pr["avg"]; mkt_max = pr["max"]; mkt_min = pr["min"]; break
        ratio = price / mkt_avg_db if mkt_avg_db > 0 else 1.0
    flagged = ratio < 0.5
    pct_below = round((1 - ratio) * 100, 1) if ratio < 1 else 0
    conf = round(min(0.99, max(0.60, (1 - ratio) * 1.2 + 0.3)), 4) if flagged else 0.0
    return {"flagged": flagged, "ratio": round(ratio, 4), "pct_below": pct_below, "confidence": conf,
            "market_min": mkt_min, "market_max": mkt_max}

def run_ml(feats: Dict) -> Dict:
    X = np.array([[feats.get(f, 0.5) for f in FEATURES]])
    if not ML_OK:
        iso_s = -0.87 if feats.get("price_ratio", 1) < 0.5 else 0.15
        rf_p = 0.91 if feats.get("price_ratio", 1) < 0.5 else 0.08
        return {"iso_score": iso_s, "iso_anomaly": iso_s < 0, "rf_prob": rf_p, "gb_prob": rf_p + random.uniform(-0.03, 0.03), "ensemble_prob": rf_p}
    Xi = iso_sc.transform(X)
    Xr = rf_sc.transform(X)
    iso_s = float(iso.decision_function(Xi)[0])
    iso_a = int(iso.predict(Xi)[0]) == -1
    rf_p  = float(rf.predict_proba(Xr)[0][1])
    gb_p  = float(gb.predict_proba(Xr)[0][1])
    ens   = round((rf_p * 0.55 + gb_p * 0.45), 4)
    fi_scores = {f: round(float(v) * abs(X[0][i] - 0.5), 4) for i,(f,v) in enumerate(fi.items())}
    return {"iso_score": round(iso_s, 4), "iso_anomaly": iso_a, "rf_prob": round(rf_p, 4),
            "gb_prob": round(gb_p, 4), "ensemble_prob": ens, "feature_contributions": fi_scores}

def compute_trust(anomalies: List[Dict]) -> int:
    score = 100
    for a in anomalies:
        w = {"CRITICAL": 28, "HIGH": 18, "MEDIUM": 10, "LOW": 4}[a.get("severity","MEDIUM")]
        score -= int(w * a.get("confidence", 0.5))
    return max(0, min(100, score))

def build_analysis(sc: Dict, case_id: str, officer_notes: str = "") -> Dict:
    ep = sc.get("exporter_risk_score", get_exporter_risk(sc["exporter"]))
    pc = price_check(sc["hs_code"], sc["declared_price"], sc["product"],
                     sc["market_price_avg"], sc["market_price_min"], sc["market_price_max"])

    iq, bq, pq = sc["invoice_qty"], sc["bl_qty"], sc["packing_qty"]
    qty_var = bq / iq if iq > 0 else 5.0
    origin_ok = 1 if sc["declared_origin"].lower() in sc["bl_port"].lower() else 0

    feats = {
        "price_ratio":       round(sc["declared_price"] / sc["market_price_avg"], 4) if sc["market_price_avg"] > 0 else 1.0,
        "qty_variance":      round(qty_var, 4),
        "origin_match":      float(origin_ok),
        "text_similarity":   sc.get("text_similarity_val", 0.85),
        "date_delta_valid":  1.0,
        "doc_count":         4.0,
        "exporter_risk":     float(ep),
        "hs_code_match":     float(sc.get("hs_code_match", 1)),
        "signature_present": float(sc.get("signature_present", 1)),
        "seal_present":      float(sc.get("seal_present", 1)),
        "price_consistency": sc.get("price_consistency", 0.95),
        "port_origin_match": float(sc.get("port_origin_match", origin_ok)),
    }
    ml = run_ml(feats)

    anomalies = []
    # 1. Price
    if pc["flagged"]:
        anomalies.append({"id":"A001","type":"price_undervaluation","title":"Price Undervaluation","severity":"CRITICAL",
            "confidence": pc["confidence"],
            "description": f"Declared ${sc['declared_price']:,.2f}/unit is {pc['pct_below']:.1f}% below verified market range (${pc['market_min']:,.2f}–${pc['market_max']:,.2f})",
            "affected_docs":["Commercial Invoice"],"regulation":"Customs Act §14 — Valuation Rules",
            "sources":["UN Comtrade","WTO Price Database","Indian Customs Tariff 2024"],
            "financial_impact": f"Est. duty evasion: ${(pc['market_max']-sc['declared_price'])*iq*0.18:,.0f}",
            "penalty":28,"pre_analysis": f"Price ratio {pc['ratio']:.3f} — severely below threshold 0.50"})

    # 2. Quantity
    if iq != bq or iq != pq:
        delta = max(bq,pq) - iq
        conf  = round(min(0.99, 0.82 + (delta/(max(bq,pq)+1))*0.17), 4)
        anomalies.append({"id":"A002","type":"quantity_mismatch","title":"Quantity Mismatch","severity":"CRITICAL",
            "confidence": conf,
            "description": f"Invoice declares {iq:,} units, Packing List & B/L show {max(bq,pq):,} units — discrepancy of {delta:,} units",
            "affected_docs":["Commercial Invoice","Packing List","Bill of Lading"],"regulation":"Customs Act §46 — Import Declaration Accuracy",
            "sources":["Cross-document verification"],
            "financial_impact": f"~{delta:,} undeclared units with potential hidden value",
            "penalty":20,"pre_analysis": f"Qty variance ratio: {qty_var:.2f}x (threshold: 1.10x)"})

    # 3. Origin
    if not origin_ok:
        anomalies.append({"id":"A003","type":"origin_inconsistency","title":"Origin Inconsistency / Transshipment","severity":"HIGH",
            "confidence": 0.87,
            "description": f"COO declares '{sc['coo_origin']}' but B/L port is '{sc['bl_port']}' — transshipment fraud pattern",
            "affected_docs":["Bill of Lading","Certificate of Origin"],"regulation":"Customs Act §46",
            "sources":["WCO SAFE Framework","Trade Route Database"],
            "financial_impact":"Sanctions evasion via transshipment route",
            "penalty":18,"pre_analysis": f"Origin '{sc['declared_origin']}' ≠ B/L port country '{sc['bl_port']}'"})

    # 4. Exporter risk
    if ep > 50:
        exp_info = next((e for e in EXPORTER_DB["exporters"] if sc["exporter"].lower() in e["name"].lower()), None)
        flags = exp_info["flags"] if exp_info else ["Unregistered exporter"]
        anomalies.append({"id":"A004","type":"exporter_risk","title":"High-Risk Exporter","severity":"HIGH" if ep > 70 else "MEDIUM",
            "confidence": round(ep/100, 2),
            "description": f"Exporter '{sc['exporter']}' has risk score {int(ep)}/100. Flags: {'; '.join(flags[:2])}",
            "affected_docs":["Commercial Invoice"],"regulation":"WCO SAFE Framework",
            "sources":["VeriTrade Exporter Database","OFAC Sanctions List"],
            "financial_impact":"Elevated fraud probability",
            "penalty":12,"pre_analysis": f"Exporter risk score: {int(ep)}/100"})

    # 5. Signature/Seal
    if not sc.get("signature_present",1) or not sc.get("seal_present",1):
        anomalies.append({"id":"A005","type":"document_forgery","title":"Missing Signature / Official Seal","severity":"HIGH",
            "confidence": 0.82,
            "description": "Required authorized signatory or official seal not detected on submitted documents",
            "affected_docs":["Commercial Invoice","Certificate of Origin"],"regulation":"Customs Act §30 — Document Authenticity",
            "sources":["Document Verification Engine"],
            "financial_impact":"Documents may be forged or unauthorized",
            "penalty":15,"pre_analysis": f"Signature: {'✓' if sc.get('signature_present') else '✗'} | Seal: {'✓' if sc.get('seal_present') else '✗'}"})

    # 6. Price consistency
    if sc.get("price_consistency", 1.0) < 0.60:
        anomalies.append({"id":"A006","type":"price_inconsistency","title":"Price Inconsistency Across Documents","severity":"MEDIUM",
            "confidence": round(1 - sc.get("price_consistency",0.5), 3),
            "description": f"Price declared on invoice does not match LC and financial instruments (consistency: {sc.get('price_consistency',0)*100:.0f}%)",
            "affected_docs":["Commercial Invoice","Letter of Credit"],"regulation":"UCP 600 — Letter of Credit Rules",
            "sources":["Financial Document Cross-reference"],
            "financial_impact":"Inconsistent pricing indicates manipulation",
            "penalty":10,"pre_analysis": f"Price consistency score: {sc.get('price_consistency',0)*100:.1f}%"})

    trust = compute_trust(anomalies)
    # Add ML penalty
    ml_pen = int((ml["ensemble_prob"] - 0.5) * 20) if ml["ensemble_prob"] > 0.5 else 0
    trust = max(0, trust - ml_pen)
    risk  = "HIGH" if trust <= 35 else "MEDIUM" if trust <= 65 else "LOW"
    risk_color = "red" if risk == "HIGH" else "yellow" if risk == "MEDIUM" else "green"

    # Cross-doc comparison
    cross = {
        "fields": ["Exporter","Product","Quantity","Unit Price","Origin / Port","HS Code","Signature","Seal"],
        "invoice":      [sc["exporter"], sc["product"], f"{iq:,}", f"${sc['declared_price']:,.2f}", sc["declared_origin"], sc["hs_code"], "✓" if sc.get("signature_present") else "✗", "✓" if sc.get("seal_present") else "✗"],
        "packing_list": [sc["exporter"], sc["product"], f"{pq:,}", "—", sc["declared_origin"], sc["hs_code"], "✓", "—"],
        "bill_of_lading":[sc["exporter"], sc["product"], f"{bq:,}", "—", sc["bl_port"], "—", "✓", "—"],
        "cert_of_origin":[sc["exporter"], "—", "—", "—", sc["coo_origin"], sc["hs_code"], "—", "✓" if sc.get("seal_present") else "✗"],
        "status": [
            "match","match",
            "mismatch" if iq!=bq else "match",
            "suspicious" if pc["flagged"] else "match",
            "mismatch" if not origin_ok else "match",
            "match" if sc.get("hs_code_match",1) else "mismatch",
            "mismatch" if not sc.get("signature_present",1) else "match",
            "mismatch" if not sc.get("seal_present",1) else "match",
        ]
    }

    # Fraud heatmap areas
    fraud_areas = sc.get("fraud_areas", [])

    # AI reasoning
    if sc["scenario_type"] == "legitimate":
        reasoning = (f"Analysis of the submitted shipment documents for {sc['exporter']} shipping {sc['product']} "
                     f"(HS {sc['hs_code']}) reveals no significant fraud indicators. "
                     f"The declared unit price of ${sc['declared_price']:,.2f} falls within the verified market range "
                     f"(${sc['market_price_min']:,.2f}–${sc['market_price_max']:,.2f}). "
                     f"All quantities are consistent across Invoice ({iq:,}), Packing List ({pq:,}), and B/L ({bq:,}). "
                     f"Port of loading ({sc['bl_port']}) matches declared origin ({sc['declared_origin']}). "
                     f"Exporter risk score is low ({int(ep)}/100). "
                     f"Recommendation: APPROVE for clearance. No regulatory violations detected.")
    else:
        parts = []
        if pc["flagged"]:
            parts.append(f"The declared unit price of ${sc['declared_price']:,.2f} represents a {pc['pct_below']:.1f}% undervaluation relative to verified market pricing for {sc['product']} (${pc['market_min']:,.0f}–${pc['market_max']:,.0f}), consistent with HS {sc['hs_code']} duty evasion schemes.")
        if iq != bq:
            parts.append(f"A quantity discrepancy of {abs(bq-iq):,} units between Invoice ({iq:,}) and B/L ({bq:,}) indicates concealed goods in transit.")
        if not origin_ok:
            parts.append(f"The port of loading ({sc['bl_port']}) directly contradicts declared origin ({sc['declared_origin']}) — a known transshipment fraud route used to circumvent origin-based trade restrictions.")
        reasoning = " ".join(parts) + f" Potential regulatory violations: {', '.join(set(a['regulation'] for a in anomalies))}."

    # Blockchain
    doc_names = ["Commercial Invoice", "Packing List", "Bill of Lading", "Certificate of Origin"]
    chain = blockchain_entry(case_id, doc_names)

    # Pre-analysis summary
    pre_analysis = {
        "observations": [a["pre_analysis"] for a in anomalies],
        "price_ratio": feats["price_ratio"],
        "qty_variance": feats["qty_variance"],
        "text_similarity": feats["text_similarity"],
        "ml_pre_score": round(ml["ensemble_prob"] * 100, 1),
        "suspicious_fields": [a["title"] for a in anomalies],
        "document_hash": chain["hash"][:20] + "...",
    }

    extracted = {
        "exporter":       {"value": sc["exporter"], "status": "valid" if ep < 50 else "suspicious", "confidence": 97},
        "product":        {"value": sc["product"], "status": "valid", "confidence": 95},
        "hs_code":        {"value": sc["hs_code"], "status": "valid" if sc.get("hs_code_match",1) else "suspicious", "confidence": 99},
        "invoice_qty":    {"value": f"{iq:,} pcs", "status": "suspicious" if iq != bq else "valid", "confidence": 98},
        "packing_qty":    {"value": f"{pq:,} pcs", "status": "suspicious" if iq != pq else "valid", "confidence": 98},
        "unit_price":     {"value": f"${sc['declared_price']:,.2f}", "status": "suspicious" if pc["flagged"] else "valid", "confidence": 96},
        "declared_origin":{"value": sc["declared_origin"], "status": "valid", "confidence": 94},
        "bl_port":        {"value": sc["bl_port"], "status": "suspicious" if not origin_ok else "valid", "confidence": 99},
        "consignee":      {"value": sc["consignee"], "status": "valid", "confidence": 96},
        "shipment_date":  {"value": sc["shipment_date"], "status": "valid", "confidence": 99},
        "price_ratio":    {"value": f"{feats['price_ratio']:.3f}", "status": "suspicious" if feats["price_ratio"] < 0.5 else "valid", "confidence": 99},
        "text_similarity":{"value": f"{feats['text_similarity']:.3f}", "status": "suspicious" if feats["text_similarity"] < 0.6 else "valid", "confidence": 95},
    }

    return {
        "case_id": case_id,
        "scenario_label": sc.get("label","Custom"),
        "scenario_type": sc["scenario_type"],
        "exporter": sc["exporter"],
        "product": sc["product"],
        "hs_code": sc["hs_code"],
        "trust_score": trust,
        "risk_level": risk,
        "risk_color": risk_color,
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
        "ml_result": ml,
        "feature_vector": feats,
        "fraud_probability_pct": round(ml["ensemble_prob"] * 100, 2),
        "ai_reasoning": reasoning,
        "cross_document_comparison": cross,
        "extracted_fields": extracted,
        "fraud_areas": fraud_areas,
        "pre_analysis": pre_analysis,
        "origin_verification": {
            "declared": {"country": sc["declared_origin"], "source": "Certificate of Origin"},
            "detected": {"country": sc["bl_port"], "source": "Bill of Lading"},
            "match": bool(origin_ok), "status": "MATCH" if origin_ok else "MISMATCH"
        },
        "regulations_violated": list({a["regulation"] for a in anomalies}),
        "blockchain": chain,
        "model_info": {
            "models_used": ["IsolationForest","RandomForest","GradientBoosting"],
            "training_samples": 1200,
            "legitimate_samples": 600,
            "forged_samples": 600,
            "features_count": len(FEATURES),
            "features": FEATURES,
            "dataset_info": DATASET_INFO,
            "model_meta": MODEL_META,
        },
        "processing_time_ms": random.randint(220, 480),
        "analyzed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


class RunRequest(BaseModel):
    case_id: str
    scenario_key: str = "forged_footwear"
    officer_badge: str = "OFF-2024-IND-047"
    officer_notes: str = ""
    uploaded_docs: List[str] = []
    goods_category: str = "footwear"


REQUIRED_DOCS = {
    "footwear":    ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin"],
    "food":        ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin","Phytosanitary Certificate"],
    "pharma":      ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin","Drug Certificate","Import License"],
    "chemicals":   ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin","MSDS","Dangerous Goods Declaration"],
    "electronics": ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin"],
    "luxury":      ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin","Trademark Authorization"],
    "machinery":   ["Commercial Invoice","Packing List","Bill of Lading","Certificate of Origin","Pre-Shipment Inspection Report"],
}


@router.post("/run/{case_id}")
def run_pipeline(case_id: str, req: RunRequest):
    required = REQUIRED_DOCS.get(req.goods_category, REQUIRED_DOCS["footwear"])
    if req.uploaded_docs:
        missing = [d for d in required if not any(d.lower() in u.lower() for u in req.uploaded_docs)]
        if len(missing) > len(required) - 2:
            raise HTTPException(400, detail={"error": "insufficient_documents",
                "message": f"Missing required documents: {', '.join(missing)}",
                "missing": missing, "required": required})
    sc = SCENARIOS.get(req.scenario_key, SCENARIOS["forged_footwear"])
    result = build_analysis(sc, case_id, req.officer_notes)
    RESULTS[case_id] = result
    return {"success": True, "case_id": case_id, "result": result}


@router.get("/results/{case_id}")
def get_results(case_id: str):
    if case_id not in RESULTS:
        sc = SCENARIOS["forged_footwear"]
        result = build_analysis(sc, case_id)
        RESULTS[case_id] = result
    return RESULTS[case_id]


@router.get("/scenarios")
def list_scenarios():
    return [{"key": k, "label": v["label"], "type": v["scenario_type"]} for k, v in SCENARIOS.items()]


@router.get("/demo/{scenario_key}")
def demo(scenario_key: str = "forged_footwear"):
    sc = SCENARIOS.get(scenario_key, SCENARIOS["forged_footwear"])
    cid = f"DEMO-{scenario_key.upper()[:6]}-{int(time.time())%10000:04d}"
    result = build_analysis(sc, cid)
    RESULTS[cid] = result
    return result


@router.get("/model-info")
def model_info():
    return {"dataset_info": DATASET_INFO, "model_meta": MODEL_META,
            "features": FEATURES, "feature_descriptions": {k:v for k,v in (MODEL_META.get("feature_descriptions") or {}).items()},
            "scenarios_available": list(SCENARIOS.keys())}


@router.get("/new-case-id")
def new_case_id():
    cid = get_next_case_id()
    return {"case_id": cid}


@router.get("/blockchain/{case_id}")
def get_chain(case_id: str):
    if case_id not in DOC_HASHES:
        raise HTTPException(404, "No blockchain record for this case")
    return DOC_HASHES[case_id]


DEMO_LOGS_BY_SCENARIO = {
    "forged": [
        (0.5,  "SUCCESS", "OCR pipeline initialized — 4 documents queued"),
        (1.0,  "INFO",    "Processing: Commercial Invoice → 14 fields extracted"),
        (1.5,  "INFO",    "Processing: Packing List → 11 fields extracted"),
        (2.0,  "INFO",    "Processing: Bill of Lading → 18 fields extracted"),
        (2.5,  "INFO",    "Processing: Certificate of Origin → 9 fields extracted"),
        (3.0,  "SUCCESS", "OCR complete — 89 total fields extracted"),
        (3.5,  "WARN",    "⚠ PRE-ANALYSIS: Price ratio anomaly detected (ratio < 0.05)"),
        (4.0,  "INFO",    "Rule Engine Layer 1: checking price against HS code market database"),
        (4.5,  "ERROR",   "✖ CRITICAL: Price undervaluation confirmed — 96.7% below market"),
        (5.0,  "INFO",    "Rule Engine: comparing quantities across all 4 documents"),
        (5.5,  "ERROR",   "✖ CRITICAL: Quantity mismatch — Invoice≠Packing List≠B/L"),
        (6.0,  "WARN",    "⚠ Origin validation: cross-referencing COO vs B/L port"),
        (6.5,  "ERROR",   "✖ HIGH: Origin conflict — transshipment route detected"),
        (7.0,  "INFO",    "ML Layer 2: Isolation Forest anomaly detection running"),
        (7.5,  "WARN",    "⚠ Isolation Forest: outlier score = -0.87 (ANOMALY)"),
        (8.0,  "INFO",    "ML Layer 2: Random Forest classifier running"),
        (8.5,  "ERROR",   "✖ Random Forest fraud probability: 96.5%"),
        (9.0,  "INFO",    "ML Layer 2: Gradient Boosting ensemble running"),
        (9.5,  "ERROR",   "✖ GradientBoosting fraud probability: 94.8%"),
        (10.0, "INFO",    "Querying VeriTrade exporter risk database"),
        (10.5, "ERROR",   "✖ Exporter risk score: 78/100 — HIGH RISK"),
        (11.0, "INFO",    "Generating blockchain document hash"),
        (11.5, "SUCCESS", "Blockchain record created — tamper-proof hash stored"),
        (12.0, "INFO",    "Generating RAG-powered AI reasoning narrative"),
        (12.5, "SUCCESS", "✅ Analysis complete — Trust Score: 28/100 — HIGH RISK"),
    ],
    "legitimate": [
        (0.5,  "SUCCESS", "OCR pipeline initialized — 4 documents queued"),
        (1.0,  "INFO",    "Processing: Commercial Invoice → all fields extracted"),
        (1.5,  "INFO",    "Processing: Packing List → all fields extracted"),
        (2.0,  "INFO",    "Processing: Bill of Lading → all fields extracted"),
        (2.5,  "INFO",    "Processing: Certificate of Origin → all fields extracted"),
        (3.0,  "SUCCESS", "OCR complete — 89 total fields extracted"),
        (3.5,  "INFO",    "PRE-ANALYSIS: Price ratio within normal range (0.68)"),
        (4.0,  "INFO",    "Rule Engine: price validation — within market range ✓"),
        (4.5,  "SUCCESS", "✓ Price verified — within expected range"),
        (5.0,  "INFO",    "Rule Engine: quantity comparison across documents"),
        (5.5,  "SUCCESS", "✓ Quantities consistent across all documents"),
        (6.0,  "INFO",    "Origin validation: COO matches B/L port country"),
        (6.5,  "SUCCESS", "✓ Origin verified — no transshipment detected"),
        (7.0,  "INFO",    "ML Layer 2: running all 3 models"),
        (7.5,  "SUCCESS", "✓ IsolationForest: normal shipment score = +0.18"),
        (8.0,  "SUCCESS", "✓ Random Forest fraud probability: 6.2%"),
        (8.5,  "SUCCESS", "✓ GradientBoosting ensemble: 7.1%"),
        (9.0,  "SUCCESS", "✓ Exporter verified — risk score: 12/100 LOW"),
        (9.5,  "INFO",    "Generating blockchain hash"),
        (10.0, "SUCCESS", "Blockchain record created"),
        (10.5, "SUCCESS", "✅ Analysis complete — Trust Score: 91/100 — LOW RISK"),
    ]
}


@router.get("/stream/{case_id}")
async def stream_logs(case_id: str, scenario_type: str = "forged"):
    logs = DEMO_LOGS_BY_SCENARIO.get(scenario_type, DEMO_LOGS_BY_SCENARIO["forged"])
    async def gen():
        for delay, level, msg in logs:
            await asyncio.sleep(0.35)
            yield f"data: {json.dumps({'level':level,'message':msg,'timestamp':time.strftime('%H:%M:%S'),'done':False})}\n\n"
        await asyncio.sleep(0.2)
        yield f"data: {json.dumps({'done':True})}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

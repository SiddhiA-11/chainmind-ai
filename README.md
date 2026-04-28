# ChainMind AI

## Agentic Smart Supply Chain Resilience Platform

ChainMind AI is an AI-powered logistics intelligence platform that predicts supply chain disruptions before they happen and recommends optimized reroutes using real-time signals, machine learning, live weather data, map intelligence, and Gemini-powered reasoning.

Built for the next generation of smart logistics operations.

---

# Core Vision

Traditional supply chains react after delays occur.

ChainMind AI transforms operations into:

✅ Predictive disruption detection
✅ Real-time rerouting decisions
✅ AI-generated recommendations
✅ Global shipment visibility
✅ Multi-modal transport optimization

---

# Why ChainMind AI Stands Out

Unlike static dashboards or rule-based tools, ChainMind AI uses:

* **Google Gemini AI**
* **Live Weather APIs**
* **Map / Geolocation Intelligence**
* **Real Port / Airport / Rail Hub Locations**
* **Machine Learning Risk Engines**
* **Agentic AI Workflow**

This makes the platform capable of intelligent decision-making, not just reporting.

---

# AI Tools & APIs Used

## Google Gemini API

Used for real-time AI reasoning and operational intelligence.

Gemini powers:

### Query Rewrite Agent

Converts vague prompts into structured logistics analysis requests.

Example:

Input:

```text id="clx0q1"
Will shipment SH102 be delayed?
```

Output:

```text id="9n8bpf"
Analyze ETA risk for SH102 using weather, congestion, route complexity, and carrier reliability.
```

---

### Risk Explanation Agent

Turns raw risk scores into professional business insights.

Example:

```text id="2w8mx0"
Shipment risk elevated due to severe winds near Mumbai and destination congestion.
```

---

### Recommendation Agent

Generates human-like actionable suggestions:

* reroute cargo
* expedite customs
* switch carrier
* hold shipment temporarily

---

## Open-Meteo API (Live Weather Intelligence)

100% free live weather source with no API key required.

Used for:

* destination weather
* wind speed
* temperature
* storm risk
* severe weather disruption detection

Examples:

* Mumbai thunderstorms
* Shanghai wind alerts
* Dubai heat risk

---

## Maps / Location Intelligence

Used for real-world routing recommendations.

The platform uses real logistics hubs instead of generic phrases like “alternate port”.

Examples:

### Real Ports

* JNPT Mumbai
* Chennai Port
* Mundra Port
* Kandla Port
* Singapore Port
* Jebel Ali Port
* Rotterdam Port
* Shanghai Port

### Real Airports

* Mumbai BOM
* Delhi DEL
* Bangalore BLR
* Frankfurt FRA
* Dubai DXB
* Singapore SIN
* Shanghai PVG

### Rail / Inland Hubs

* Pune ICD
* Delhi ICD Tughlakabad
* Nagpur Freight Hub
* Dadri Terminal

---

# Real-Time Interport Routing Intelligence

ChainMind AI recommends actual transport reroutes between real hubs.

## Example 1

Original:

Shanghai → Mumbai (Sea)

AI Recommendation:

Shanghai Port → Chennai Port → Rail to Pune ICD

Savings:

11 hours

---

## Example 2

Original:

Dubai → Mumbai

AI Recommendation:

Jebel Ali Port → Mundra Port → Truck Mumbai

Savings:

8 hours

---

## Example 3

Original:

Frankfurt → Mumbai Air Cargo

AI Recommendation:

Frankfurt FRA → Delhi DEL → Express Rail Mumbai

Savings:

6 hours

---

# Agentic AI Workflow

ChainMind AI follows a multi-agent architecture:

## Step 1 — Query Intake

Receive shipment request.

## Step 2 — Query Rewrite Agent

Gemini optimizes the task.

## Step 3 — Source Retrieval

Fetches:

* weather
* route intelligence
* location hubs
* internal metrics

## Step 4 — Risk Reasoning Agent

Uses ML + Gemini to estimate disruption probability.

## Step 5 — Route Optimization Agent

Selects real alternate ports / airports / inland hubs.

## Step 6 — Validator Agent

Checks feasibility.

## Step 7 — Final Decision Output

User receives best operational recommendation.

---

# Machine Learning Layer

Used models:

* Random Forest
* Gradient Boosting
* Isolation Forest

Predicts:

* delay probability
* disruption severity
* route anomalies
* ETA deviation
* shipment risk score

---

# Tech Stack

## Frontend

* React
* TypeScript
* Tailwind CSS
* Vite
* Recharts
* Framer Motion

## Backend

* Python
* FastAPI
* Uvicorn
* SSE Streaming

## AI Layer

* Google Gemini API
* ML Models
* Agentic Workflow Engine

---

# Core Features

## Shipment Intake

Users enter:

* origin
* destination
* mode
* carrier
* priority
* cargo type

---

## Live Pipeline View

Real-time animated workflow:

```text id="yr7ql1"
Receiving Query...
Gemini Rewriting Query...
Fetching Weather...
Checking Route Hubs...
Analyzing Risk...
Generating Reroute...
Validator Approved...
Completed.
```

---

## Dashboard

Shows:

* Active Shipments
* Delays Prevented
* High Risk Routes
* On-Time %
* Global Risk Zones

---

## Analytics

Charts include:

* delay trends
* risky corridors
* best carriers
* congestion hotspots
* time saved by rerouting

---

# Example Final Output

```text id="x3tk5l"
Shipment SH102 risk score: 84/100

Delay Probability: 78%

Reason:
Thunderstorm near Mumbai + severe port congestion.

Recommended Route:
Shanghai Port → Chennai Port → Rail to Mumbai ICD

Estimated Savings:
11 Hours

Confidence:
91%
```

---

# Why Judges Will Notice This Project

Most demos simulate intelligence.

ChainMind AI combines:

✅ Real APIs
✅ Real logistics hubs
✅ Live weather
✅ Gemini reasoning
✅ Machine learning
✅ Operational decisions

That creates enterprise-grade realism.

---

# Run Locally

## Backend

```bash id="1f7dwh"
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Runs at:

```text id="jow7te"
http://localhost:8000
```

---

## Frontend

```bash id="m3uk7e"
cd frontend
npm install
npm run dev
```

Runs at:

```text id="57jgfe"
http://localhost:5173
```

---

# Recommended Python Version

```text id="fyds6g"
Python 3.10.9
```

---

# Future Upgrades

* Google Maps live traffic API
* Port congestion feeds
* Customs delay APIs
* Carrier tracking integrations
* Vertex AI vector search
* Autonomous dispatch mode

---

# Final Statement

ChainMind AI shifts logistics from reactive firefighting to predictive autonomous resilience.

Powered by **Gemini AI**, **real-time APIs**, and **real-world routing intelligence**.

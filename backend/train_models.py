"""
ChainMind AI — ML Model Trainer
- Synthetic logistics dataset
- Models: RandomForestRegressor (Delay Hours), GradientBoostingClassifier (Disruption Risk), IsolationForest (Anomalies)
"""
import json, os, numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
import joblib

MODEL_DIR = os.path.join(os.path.dirname(__file__), "ml_models")
DATA_DIR  = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
np.random.seed(42)

FEATURES = [
    "weather_score", "port_congestion", "traffic_index", "fuel_volatility",
    "carrier_reliability", "historical_delay_rate", "customs_queue_time",
    "route_complexity", "political_risk", "warehouse_capacity"
]

def gen_normal_shipments(n=1000):
    rows=[]
    for _ in range(n):
        rows.append({
            "weather_score": float(np.clip(np.random.normal(10, 5), 0, 30)),
            "port_congestion": float(np.clip(np.random.normal(20, 10), 0, 50)),
            "traffic_index": float(np.clip(np.random.normal(30, 15), 0, 60)),
            "fuel_volatility": float(np.clip(np.random.normal(5, 2), 0, 15)),
            "carrier_reliability": float(np.clip(np.random.normal(90, 5), 70, 100)),
            "historical_delay_rate": float(np.clip(np.random.normal(5, 3), 0, 15)),
            "customs_queue_time": float(np.clip(np.random.normal(12, 6), 2, 24)),
            "route_complexity": float(np.clip(np.random.normal(30, 10), 10, 50)),
            "political_risk": float(np.clip(np.random.normal(10, 5), 0, 30)),
            "warehouse_capacity": float(np.clip(np.random.normal(80, 10), 50, 100)),
            "disruption_label": 0,
            "delay_hours": float(np.clip(np.random.normal(2, 2), 0, 12))
        })
    return rows

def gen_disrupted_shipments(n=500):
    rows=[]
    for _ in range(n):
        rows.append({
            "weather_score": float(np.clip(np.random.normal(75, 15), 50, 100)),
            "port_congestion": float(np.clip(np.random.normal(85, 10), 60, 100)),
            "traffic_index": float(np.clip(np.random.normal(80, 15), 50, 100)),
            "fuel_volatility": float(np.clip(np.random.normal(25, 10), 15, 50)),
            "carrier_reliability": float(np.clip(np.random.normal(60, 15), 30, 80)),
            "historical_delay_rate": float(np.clip(np.random.normal(25, 10), 15, 50)),
            "customs_queue_time": float(np.clip(np.random.normal(48, 12), 24, 96)),
            "route_complexity": float(np.clip(np.random.normal(70, 15), 50, 100)),
            "political_risk": float(np.clip(np.random.normal(50, 20), 20, 90)),
            "warehouse_capacity": float(np.clip(np.random.normal(30, 15), 0, 50)),
            "disruption_label": 1,
            "delay_hours": float(np.clip(np.random.normal(48, 24), 24, 168))
        })
    return rows

if __name__=="__main__":
    print("ChainMind AI — ML Trainer")
    print("="*50)
    df = pd.DataFrame(gen_normal_shipments(1000)+gen_disrupted_shipments(500)).sample(frac=1,random_state=42).reset_index(drop=True)
    df.to_csv(os.path.join(DATA_DIR,"logistics_dataset.csv"),index=False)
    
    X = df[FEATURES].values
    y_class = df["disruption_label"].values
    y_reg = df["delay_hours"].values
    
    # IsolationForest for anomalies
    sc_iso = StandardScaler()
    X_iso = sc_iso.fit_transform(X)
    iso = IsolationForest(n_estimators=300, contamination=0.3, random_state=42)
    iso.fit(X_iso)
    joblib.dump(iso, os.path.join(MODEL_DIR,"isolation_forest.joblib"))
    joblib.dump(sc_iso, os.path.join(MODEL_DIR,"iso_scaler.joblib"))
    print(f"IsolationForest: anomaly_rate={(iso.predict(X_iso)==-1).mean():.1%}")

    # Train/Test Split
    Xtr, Xte, ytr_c, yte_c, ytr_r, yte_r = train_test_split(X, y_class, y_reg, test_size=0.2, random_state=42, stratify=y_class)
    sc = StandardScaler()
    Xtr_s = sc.fit_transform(Xtr)
    Xte_s = sc.transform(Xte)
    joblib.dump(sc, os.path.join(MODEL_DIR,"scaler.joblib"))

    # GradientBoosting for disruption classification
    gb = GradientBoostingClassifier(n_estimators=200, learning_rate=0.08, max_depth=5, random_state=42)
    gb.fit(Xtr_s, ytr_c)
    auc_gb = roc_auc_score(yte_c, gb.predict_proba(Xte_s)[:,1])
    print(f"GradientBoosting Classification AUC={auc_gb:.4f}")
    joblib.dump(gb, os.path.join(MODEL_DIR,"gradient_boosting.joblib"))

    # RandomForest for delay regression
    rf = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42)
    rf.fit(Xtr_s, ytr_r)
    mse = mean_squared_error(yte_r, rf.predict(Xte_s))
    print(f"RandomForest Regression RMSE={np.sqrt(mse):.2f} hours")
    joblib.dump(rf, os.path.join(MODEL_DIR,"random_forest.joblib"))

    print("="*50)
    print("All models trained and saved successfully!")

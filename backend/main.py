from pathlib import Path
import sqlite3
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from db import init_db, get_conn
from ml_engine import predict_delay, train_model
from optimizer import optimize_actions

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "shipments.csv"

app = FastAPI(
    title="SupplyPrescript API",
    description="Closed-loop prescriptive analytics prototype",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictionRequest(BaseModel):
    supplier_reliability: float = Field(..., ge=0, le=1)
    route_risk: float = Field(..., ge=0, le=1)
    weather_risk: float = Field(..., ge=0, le=1)
    inventory_days: float = Field(..., ge=0)
    order_value: float = Field(..., ge=0)
    distance_km: float = Field(..., ge=0)
    capacity_utilization: float = Field(..., ge=0, le=1)
    historical_delay_days: float = Field(..., ge=0)

class DecisionRequest(BaseModel):
    shipment_id: str
    action: str
    predicted_delay_days: float
    predicted_cost: float

class EvaluationRequest(BaseModel):
    decision_id: int
    actual_cost: float
    actual_delay_days: float

class RetrainRequest(BaseModel):
    threshold: float = 2.0

@app.on_event("startup")
def startup():
    init_db()

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "SupplyPrescript"}

@app.get("/api/shipments")
def shipments():
    if not DATA_PATH.exists():
        raise HTTPException(404, "Dataset missing. Run scripts/generate_data.py")
    df = pd.read_csv(DATA_PATH)
    return df.to_dict(orient="records")

@app.post("/api/predict")
def predict(req: PredictionRequest):
    record = req.model_dump()
    try:
        return predict_delay(record)
    except FileNotFoundError as e:
        raise HTTPException(500, str(e))

@app.post("/api/optimize")
def optimize(req: PredictionRequest):
    prediction = predict(req)
    result = optimize_actions(
        prediction["predicted_delay_days"],
        req.order_value,
        budget=20000,
        capacity_units=1000 * (1 - req.capacity_utilization + 0.5),
    )
    return {**prediction, **result}

@app.post("/api/decision")
def create_decision(req: DecisionRequest):
    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO decisions
        (shipment_id, action, predicted_delay_days, predicted_cost)
        VALUES (?, ?, ?, ?)""",
        (req.shipment_id, req.action, req.predicted_delay_days, req.predicted_cost),
    )
    conn.commit()
    decision_id = cur.lastrowid
    conn.close()
    return {"success": True, "decision_id": decision_id}

@app.post("/api/evaluate")
def evaluate(req: EvaluationRequest):
    conn = get_conn()
    row = conn.execute("SELECT * FROM decisions WHERE id = ?", (req.decision_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(404, "Decision not found")

    predicted = float(row["predicted_cost"] or 0)
    roi = 0.0 if req.actual_cost == 0 else round((req.actual_cost - predicted) / req.actual_cost * 100, 2)
    outcome = "positive" if req.actual_cost <= predicted else "negative"

    conn.execute(
        """UPDATE decisions
        SET actual_cost=?, actual_delay_days=?, outcome=?, evaluated_at=CURRENT_TIMESTAMP
        WHERE id=?""",
        (req.actual_cost, req.actual_delay_days, outcome, req.decision_id),
    )
    conn.commit()
    conn.close()
    return {"success": True, "outcome": outcome, "decision_roi_percent": roi}

@app.get("/api/decisions")
def decisions():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM decisions ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/api/roi")
def roi():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM decisions WHERE actual_cost IS NOT NULL"
    ).fetchall()
    conn.close()
    if not rows:
        return {"evaluated_decisions": 0, "positive_rate": 0, "avg_cost_error": 0}
    errors = [abs(float(r["actual_cost"]) - float(r["predicted_cost"])) for r in rows]
    positives = [1 for r in rows if r["outcome"] == "positive"]
    return {
        "evaluated_decisions": len(rows),
        "positive_rate": round(sum(positives) / len(rows) * 100, 2),
        "avg_cost_error": round(sum(errors) / len(errors), 2),
    }

@app.post("/api/retrain-check")
def retrain_check(req: RetrainRequest):
    if not DATA_PATH.exists():
        raise HTTPException(404, "Dataset missing")
    df = pd.read_csv(DATA_PATH)
    model = train_model(df)
    predictions = model.predict(df[[
        "supplier_reliability","route_risk","weather_risk","inventory_days",
        "order_value","distance_km","capacity_utilization","historical_delay_days"
    ]])
    mae = float((abs(predictions - df["actual_delay_days"])).mean())
    triggered = mae > req.threshold

    conn = get_conn()
    conn.execute(
        "INSERT INTO retraining_events (mae, threshold, triggered) VALUES (?, ?, ?)",
        (mae, req.threshold, int(triggered)),
    )
    conn.commit()
    conn.close()

    return {
        "mae": round(mae, 3),
        "threshold": req.threshold,
        "retraining_triggered": bool(triggered),
        "message": "Model retraining completed and monitored." if triggered else "Model error is within threshold.",
    }

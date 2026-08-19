from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from xgboost import XGBRegressor

FEATURES = [
    "supplier_reliability",
    "route_risk",
    "weather_risk",
    "inventory_days",
    "order_value",
    "distance_km",
    "capacity_utilization",
    "historical_delay_days",
]

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "xgb_delay_model.joblib"

def train_model(df: pd.DataFrame):
    X = df[FEATURES]
    y = df["actual_delay_days"]
    model = XGBRegressor(
        n_estimators=180,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="reg:squarederror",
        random_state=42,
    )
    model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run scripts/generate_data.py first.")
    return joblib.load(MODEL_PATH)

def predict_delay(record: dict):
    model = load_model()
    X = pd.DataFrame([record])[FEATURES]
    delay = float(model.predict(X)[0])
    delay = max(0.0, delay)
    disruption_probability = float(
        np.clip(0.25 + 0.055 * delay + 0.25 * record["route_risk"] + 0.15 * record["weather_risk"], 0, 0.99)
    )
    return {
        "predicted_delay_days": round(delay, 2),
        "disruption_probability": round(disruption_probability, 3),
    }

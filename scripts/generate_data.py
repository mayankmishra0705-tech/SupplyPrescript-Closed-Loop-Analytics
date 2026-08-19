from pathlib import Path
import numpy as np
import pandas as pd
import sys

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "shipments.csv"

rng = np.random.default_rng(42)
n = 500

supplier = rng.uniform(0.65, 0.99, n)
route = rng.uniform(0.05, 0.95, n)
weather = rng.uniform(0.02, 0.90, n)
inventory = rng.uniform(2, 25, n)
order_value = rng.uniform(5000, 30000, n)
distance = rng.uniform(100, 4000, n)
capacity = rng.uniform(0.30, 0.98, n)
hist = rng.uniform(0, 8, n)

delay = (
    1.2
    + 5.0 * route
    + 3.2 * weather
    + 3.8 * (1 - supplier)
    + 0.12 * hist
    + 0.0012 * distance
    + 2.0 * capacity
    - 0.08 * inventory
    + rng.normal(0, 0.9, n)
)
delay = np.clip(delay, 0.2, None)

df = pd.DataFrame({
    "shipment_id": [f"SHP-{1000+i}" for i in range(n)],
    "supplier_reliability": supplier.round(3),
    "route_risk": route.round(3),
    "weather_risk": weather.round(3),
    "inventory_days": inventory.round(2),
    "order_value": order_value.round(2),
    "distance_km": distance.round(1),
    "capacity_utilization": capacity.round(3),
    "historical_delay_days": hist.round(2),
    "actual_delay_days": delay.round(2),
})

DATA.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(DATA, index=False)

# Import backend modules after generating the dataset.
sys.path.insert(0, str(ROOT / "backend"))
from ml_engine import train_model
from db import init_db
train_model(df)
init_db()

print(f"Created {DATA}")
print("Created models/xgb_delay_model.joblib")
print("Initialized data/supplyprescript.db")

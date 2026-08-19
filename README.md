# SupplyPrescript — Closed-Loop Prescriptive Analytics

A complete internship-ready prototype for **Project 3: "SupplyPrescript": Closed-Loop Prescriptive Analytics**.

## What it demonstrates

- Predictive analytics with XGBoost for supply-chain disruption probability and delay duration.
- Prescriptive optimization with SciPy linear programming.
- Three recommended actions:
  1. Pay for air freight.
  2. Buy from a secondary supplier at a premium.
  3. Delay the product.
- Constraint-aware recommendations using budget, capacity and time.
- FastAPI backend for predictions, optimization and write-back.
- React operational dashboard.
- SQLite operational database for decision write-back and feedback.
- Closed-loop evaluation: compare predicted cost with actual historical outcome.
- Feedback / Decision ROI tracking.
- Continuous-learning endpoint that flags retraining when prediction error becomes large.

## Architecture

React UI → FastAPI → XGBoost predictor + SciPy optimizer → SQLite operational DB → evaluation/feedback → retraining flag

## Quick start

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python ../scripts/generate_data.py
uvicorn main:app --reload --port 8000
```

### 2. Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

### Demo flow

1. Select an example shipment.
2. Click **Predict & Prescribe**.
3. Review the three alternatives and trade-offs.
4. Click **Execute Decision**.
5. The decision is written to SQLite.
6. Use **Feedback / Evaluate** to enter the actual outcome.
7. The dashboard updates the decision ROI and learning signal.

## Example API

- `GET /api/health`
- `GET /api/shipments`
- `POST /api/predict`
- `POST /api/optimize`
- `POST /api/decision`
- `POST /api/evaluate`
- `GET /api/roi`
- `GET /api/decisions`
- `POST /api/retrain-check`

## Important

This is a prototype using synthetic/mock supply-chain data. It is intended for an internship demonstration and should not be used for real logistics decisions without validated business data, security controls and domain review.

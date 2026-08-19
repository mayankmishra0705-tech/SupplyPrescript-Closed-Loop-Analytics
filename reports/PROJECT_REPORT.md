# SupplyPrescript: Closed-Loop Prescriptive Analytics

## 1. Executive Summary
SupplyPrescript is an operational analytics prototype that moves beyond prediction into action. The system predicts the probability and duration of a supply-chain disruption, generates mathematically feasible response alternatives, allows an analyst to execute a recommendation, writes the decision back to an operational database, and later evaluates the actual outcome.

## 2. Problem Statement
Predictive analytics can tell a logistics manager that a shipment may be delayed, but it does not automatically determine the best action. SupplyPrescript addresses this gap through a closed-loop workflow.

## 3. Use Case
For an expected 14-day disruption, the engine considers:
- A: Pay for air freight.
- B: Buy from a secondary supplier at a 10% premium.
- C: Delay the product.

The optimizer evaluates these alternatives against business constraints such as budget and capacity.

## 4. System Architecture
React operational dashboard → FastAPI services → XGBoost predictive model → SciPy optimization → SQLite write-back → feedback/evaluation → retraining monitoring.

## 5. Predictive Model
XGBoost regression estimates delay duration using supplier reliability, route risk, weather risk, inventory, order value, distance, capacity utilization and historical delay.

A disruption probability score is also derived from the predicted delay and risk features for dashboard communication.

## 6. Prescriptive Optimization
SciPy's linear programming solver evaluates the three action variables. The model enforces an exactly-one-action constraint and budget/capacity feasibility. The dashboard exposes cost-versus-speed trade-offs rather than hiding the optimization logic.

## 7. Operational Write-Back
When a user executes a recommendation, the API inserts the selected action and prediction into the SQLite operational database. This prevents the system from being a passive read-only dashboard.

## 8. Closed-Loop Evaluation
After the shipment outcome is known, the user enters actual cost and delay. The system calculates outcome status and a decision ROI-style signal, allowing the organization to compare the decision's predicted cost against actual cost.

## 9. Continuous Learning
A retraining-check endpoint trains the XGBoost model on the latest available dataset and calculates mean absolute error. If the error exceeds a configurable threshold, the system flags the learning loop for attention.

## 10. Governance and Observability
The prototype stores decision history and retraining events. In a production implementation, this would be extended with authentication, role-based access, audit logs, data contracts, monitoring, lineage, secrets management and automated tests.

## 11. Results / Demonstration
The application demonstrates:
1. A shipment-risk input form.
2. XGBoost prediction.
3. Three prescriptive alternatives.
4. Constraint-aware recommendation.
5. Execute Decision write-back.
6. Decision ROI/feedback.
7. Model retraining monitoring.

## 12. Limitations
The dataset is synthetic. Cost assumptions are illustrative. A production system would require validated logistics data, historical decision labels, real carrier/supplier constraints, authentication and stronger governance.

## 13. Future Scope
- Apache Iceberg/Delta Lake for scalable lakehouse storage.
- Kafka/Flink for streaming shipment events.
- Great Expectations for data-quality checks.
- MLflow for model registry and experiment tracking.
- PostgreSQL/Snowflake for enterprise operational storage.
- Role-based approval workflows and alerting.

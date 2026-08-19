import React, { useEffect, useState } from "react";
import { Activity, BrainCircuit, CheckCircle2, Database, RefreshCw, Send, Truck } from "lucide-react";

const API = "http://localhost:8000/api";

const initialForm = {
  supplier_reliability: 0.82,
  route_risk: 0.72,
  weather_risk: 0.65,
  inventory_days: 5,
  order_value: 18000,
  distance_km: 2100,
  capacity_utilization: 0.84,
  historical_delay_days: 4.2
};

export default function App() {
  const [form, setForm] = useState(initialForm);
  const [shipmentId, setShipmentId] = useState("SHP-DEMO-001");
  const [result, setResult] = useState(null);
  const [decisions, setDecisions] = useState([]);
  const [roi, setRoi] = useState(null);
  const [message, setMessage] = useState("");

  const load = async () => {
    try {
      const [d, r] = await Promise.all([
        fetch(`${API}/decisions`).then(x => x.json()),
        fetch(`${API}/roi`).then(x => x.json())
      ]);
      setDecisions(d);
      setRoi(r);
    } catch {
      setMessage("Start the FastAPI backend on port 8000 first.");
    }
  };

  useEffect(() => { load(); }, []);

  const update = (key, value) => setForm({...form, [key]: Number(value)});

  const prescribe = async () => {
    setMessage("Running XGBoost + SciPy...");
    const r = await fetch(`${API}/optimize`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(form)
    });
    const data = await r.json();
    setResult(data);
    setMessage("Recommendation generated.");
  };

  const execute = async (alt) => {
    const r = await fetch(`${API}/decision`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        shipment_id: shipmentId,
        action: alt.code,
        predicted_delay_days: alt.expected_delay_days,
        predicted_cost: alt.estimated_cost
      })
    });
    const data = await r.json();
    setMessage(data.success ? `Decision #${data.decision_id} written back successfully.` : "Write-back failed.");
    load();
  };

  const evaluate = async (d) => {
    const actualCost = prompt("Enter actual cost. Demo value: 18000", "18000");
    if (!actualCost) return;
    const actualDelay = prompt("Enter actual delay in days. Demo value: 3", "3");
    if (!actualDelay) return;

    const r = await fetch(`${API}/evaluate`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        decision_id: d.id,
        actual_cost: Number(actualCost),
        actual_delay_days: Number(actualDelay)
      })
    });
    const data = await r.json();
    setMessage(`Closed loop updated: ${data.outcome}. Decision ROI: ${data.decision_roi_percent}%`);
    load();
  };

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <div className="eyebrow">OPERATIONS RESEARCH · CLOSED LOOP</div>
          <h1>SupplyPrescript</h1>
          <p>From <b>“What will happen?”</b> to <b>“What should we do?”</b></p>
        </div>
        <div className="status"><span className="dot"/> AI Engine Online</div>
      </header>

      <main>
        <section className="metrics">
          <Metric icon={<BrainCircuit/>} label="Prediction Engine" value="XGBoost"/>
          <Metric icon={<Activity/>} label="Optimization" value="SciPy LP"/>
          <Metric icon={<Database/>} label="Write-back" value="SQLite"/>
          <Metric icon={<RefreshCw/>} label="Learning Loop" value={roi ? `${roi.positive_rate}% positive` : "Ready"}/>
        </section>

        <section className="grid">
          <div className="card">
            <div className="cardTitle"><Truck/> Shipment Risk Inputs</div>
            <label>Shipment ID<input value={shipmentId} onChange={e=>setShipmentId(e.target.value)}/></label>
            <Field label="Supplier reliability" value={form.supplier_reliability} min="0" max="1" step="0.01" onChange={v=>update("supplier_reliability",v)}/>
            <Field label="Route risk" value={form.route_risk} min="0" max="1" step="0.01" onChange={v=>update("route_risk",v)}/>
            <Field label="Weather risk" value={form.weather_risk} min="0" max="1" step="0.01" onChange={v=>update("weather_risk",v)}/>
            <Field label="Inventory days" value={form.inventory_days} min="0" max="30" step="0.5" onChange={v=>update("inventory_days",v)}/>
            <Field label="Order value ($)" value={form.order_value} min="1000" max="50000" step="500" onChange={v=>update("order_value",v)}/>
            <Field label="Distance (km)" value={form.distance_km} min="50" max="5000" step="50" onChange={v=>update("distance_km",v)}/>
            <Field label="Capacity utilization" value={form.capacity_utilization} min="0" max="1" step="0.01" onChange={v=>update("capacity_utilization",v)}/>
            <Field label="Historical delay (days)" value={form.historical_delay_days} min="0" max="15" step="0.1" onChange={v=>update("historical_delay_days",v)}/>
            <button className="primary" onClick={prescribe}><Send size={17}/> Predict & Prescribe</button>
            <div className="message">{message}</div>
          </div>

          <div className="card">
            <div className="cardTitle"><BrainCircuit/> AI Recommendation</div>
            {!result ? (
              <div className="empty">Enter shipment conditions and run the model. The engine will predict delay and calculate feasible alternatives.</div>
            ) : (
              <>
                <div className="prediction">
                  <div><span>Disruption probability</span><strong>{(result.disruption_probability*100).toFixed(1)}%</strong></div>
                  <div><span>Predicted delay</span><strong>{result.predicted_delay_days} days</strong></div>
                </div>
                <div className="recommendation">
                  <small>OPTIMAL ACTION</small>
                  <h2>{result.recommended_label}</h2>
                  <p>Selected under the configured budget and capacity constraints.</p>
                </div>
                <div className="alts">
                  {result.alternatives.map(a => (
                    <div className={`alt ${a.selected ? "selected":""}`} key={a.code}>
                      <div className="altTop"><b>{a.code}</b>{a.selected && <span className="pill">RECOMMENDED</span>}</div>
                      <h3>{a.action}</h3>
                      <div className="trade"><span>Estimated cost</span><b>${a.estimated_cost.toLocaleString()}</b></div>
                      <div className="trade"><span>Expected delay</span><b>{a.expected_delay_days} days</b></div>
                      <button onClick={()=>execute(a)}><CheckCircle2 size={15}/> Execute Decision</button>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        </section>

        <section className="card">
          <div className="cardTitle"><Database/> Decision ROI & Closed Loop</div>
          <div className="roiGrid">
            <div><span>Evaluated decisions</span><b>{roi?.evaluated_decisions ?? 0}</b></div>
            <div><span>Positive outcome rate</span><b>{roi?.positive_rate ?? 0}%</b></div>
            <div><span>Average cost error</span><b>${roi?.avg_cost_error ?? 0}</b></div>
          </div>
          <div className="table">
            <div className="tr head"><span>ID</span><span>Shipment</span><span>Action</span><span>Predicted cost</span><span>Outcome</span><span/></div>
            {decisions.map(d=>(
              <div className="tr" key={d.id}>
                <span>#{d.id}</span><span>{d.shipment_id}</span><span>{d.action}</span><span>${Number(d.predicted_cost).toLocaleString()}</span><span>{d.outcome || "Pending"}</span>
                <span>{!d.actual_cost && <button className="mini" onClick={()=>evaluate(d)}>Evaluate</button>}</span>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer>SupplyPrescript · Internship Prototype · Synthetic demonstration data</footer>
    </div>
  );
}

function Metric({icon,label,value}) {
  return <div className="metric"><div className="metricIcon">{icon}</div><div><span>{label}</span><b>{value}</b></div></div>
}

function Field({label,value,min,max,step,onChange}) {
  return <label>{label}<div className="inputRow"><input type="range" min={min} max={max} step={step} value={value} onChange={e=>onChange(e.target.value)}/><input className="num" type="number" min={min} max={max} step={step} value={value} onChange={e=>onChange(e.target.value)}/></div></label>
}

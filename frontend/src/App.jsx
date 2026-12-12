import { useState } from "react";
import { fetchPlan } from "./api";
import RouteList from "./components/RouteList";
import RouteMap from "./components/RouteMap";
import TripForm from "./components/TripForm";
import { RISK_LEVELS, UNKNOWN } from "./risk";

export default function App() {
  const [plan, setPlan] = useState(null);
  const [selected, setSelected] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handlePlan(trip) {
    setLoading(true);
    setError("");
    setPlan(null);
    try {
      const result = await fetchPlan(trip);
      setPlan(result);
      setSelected(result.recommended_index);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>Weather-Aware Truck Routing</h1>
        <TripForm onSubmit={handlePlan} loading={loading} />
        {error && <p className="error">{error}</p>}
        {plan && <RouteList plan={plan} selected={selected} onSelect={setSelected} />}
        <div className="legend">
          {[...RISK_LEVELS, UNKNOWN].map((level) => (
            <span key={level.label}>
              <i style={{ background: level.color }} /> {level.label}
            </span>
          ))}
        </div>
      </aside>
      <RouteMap plan={plan} selected={selected} />
    </div>
  );
}

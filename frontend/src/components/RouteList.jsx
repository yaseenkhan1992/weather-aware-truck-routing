import { ROUTE_COLORS } from "../risk";

export default function RouteList({ plan, selected, onSelect }) {
  return (
    <div className="route-list">
      {plan.warning && <p className="warning">{plan.warning}</p>}

      {plan.routes.map((route, index) => {
        const { summary } = route;
        return (
          <button
            key={index}
            className={`route-card ${index === selected ? "selected" : ""}`}
            style={{ borderLeftColor: ROUTE_COLORS[index] }}
            onClick={() => onSelect(index)}
          >
            <div className="route-title">
              Route {index + 1}
              {index === plan.recommended_index && <span className="badge">Recommended</span>}
            </div>
            <div>
              {route.distance_miles} mi · {route.duration_hours} h
            </div>
            <div className="route-stats">
              <span>No Travel: {summary.no_travel_miles} mi</span>
              <span>Severe: {summary.severe_miles} mi</span>
              <span>High: {summary.high_miles} mi</span>
              <span>Avg risk: {summary.avg_risk}</span>
            </div>
          </button>
        );
      })}
    </div>
  );
}

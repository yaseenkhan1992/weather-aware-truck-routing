import { ROUTE_COLORS } from "../risk";

export default function RouteList({ plan, selected, onSelect }) {
  const best = plan.recommended_index;
  const order = [best, ...plan.routes.map((_, index) => index).filter((index) => index !== best)];

  return (
    <div className="route-list">
      {plan.warning && <p className="warning">{plan.warning}</p>}

      {order.map((index) => {
        const route = plan.routes[index];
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
              {index === best && <span className="badge">Recommended</span>}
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

import { useEffect } from "react";
import { CircleMarker, MapContainer, Polyline, Popup, TileLayer, useMap } from "react-leaflet";
import { ROUTE_COLORS, riskInfo } from "../risk";
import Heatmap from "./Heatmap";

function FitToRoutes({ plan }) {
  const map = useMap();
  useEffect(() => {
    if (plan) {
      // Yaseen : extra space at the bottom so the forecast slider does not cover the route
      map.fitBounds(plan.routes.flatMap((route) => route.coordinates), {
        paddingTopLeft: [30, 30],
        paddingBottomRight: [30, 110],
      });
    }
  }, [plan, map]);
  return null;
}

function formatTime(iso) {
  return new Date(iso).toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" });
}

export default function RouteMap({ plan, selected }) {
  return (
    <MapContainer center={[39.5, -98.35]} zoom={4} preferCanvas className="map">
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <FitToRoutes plan={plan} />
      {plan && <Heatmap plan={plan} />}

      {plan?.routes.map((route, index) => (
        <Polyline
          key={index}
          positions={route.coordinates}
          pathOptions={{
            color: ROUTE_COLORS[index],
            weight: index === selected ? 6 : 3,
            opacity: index === selected ? 0.9 : 0.4,
          }}
        />
      ))}

      {plan?.routes[selected].checkpoints.map((checkpoint, index) => {
        const risk = riskInfo(checkpoint.risk);
        return (
          <CircleMarker
            key={`${selected}-${index}`}
            center={[checkpoint.lat, checkpoint.lng]}
            radius={6}
            pathOptions={{ color: "#fff", weight: 1, fillColor: risk.color, fillOpacity: 1 }}
          >
            <Popup>
              <strong>{risk.label}</strong> at mile {checkpoint.miles}
              <br />
              ETA {formatTime(checkpoint.eta)}
              <br />
              Wind {checkpoint.wind_mph ?? "?"} mph · Rain {checkpoint.rain_in ?? "?"} in/h · Snow{" "}
              {checkpoint.snow_in ?? "?"} in/h
            </Popup>
          </CircleMarker>
        );
      })}
    </MapContainer>
  );
}

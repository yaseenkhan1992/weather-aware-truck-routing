export const RISK_LEVELS = [
  { label: "Low", color: "#2e9e44" },
  { label: "Moderate", color: "#e0b000" },
  { label: "High", color: "#f07800" },
  { label: "Severe", color: "#d62828" },
  { label: "No Travel", color: "#6a0dad" },
];

export const UNKNOWN = { label: "Unknown", color: "#9e9e9e" };

export const ROUTE_COLORS = ["#1f6feb", "#8957e5", "#0e9f9a"];

export function riskInfo(risk) {
  return risk === null ? UNKNOWN : RISK_LEVELS[risk];
}

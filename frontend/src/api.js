const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function post(path, body) {
  const response = await fetch(`${API_URL}/api/${path}/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Please check the form fields");
  }
  return data;
}

export function fetchPlan(trip) {
  return post("plan", trip);
}

export function fetchHeatmap(plan) {
  // Yaseen : every 10th route point is enough to know where the corridor is
  const points = plan.routes.flatMap((route) => route.coordinates.filter((_, i) => i % 10 === 0));
  const departure = plan.routes[0].checkpoints[0].eta;
  return post("heatmap", { points, departure });
}

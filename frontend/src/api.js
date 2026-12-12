const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function fetchPlan(trip) {
  const response = await fetch(`${API_URL}/api/plan/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(trip),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Please check the form fields");
  }
  return data;
}

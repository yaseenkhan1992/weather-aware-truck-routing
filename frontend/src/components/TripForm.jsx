import { useState } from "react";

function nextHour() {
  const date = new Date();
  date.setHours(date.getHours() + 1, 0, 0, 0);
  // Yaseen : datetime-local wants local time without the timezone part
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

export default function TripForm({ onSubmit, loading }) {
  const [origin, setOrigin] = useState("Dallas, TX");
  const [destination, setDestination] = useState("Chicago, IL");
  const [departure, setDeparture] = useState(nextHour());
  const [loadWeight, setLoadWeight] = useState(35000);
  const [interval, setInterval] = useState(25);

  function handleSubmit(event) {
    event.preventDefault();
    onSubmit({
      origin,
      destination,
      departure: new Date(departure).toISOString(),
      load_weight: Number(loadWeight),
      interval_miles: Number(interval),
    });
  }

  return (
    <form className="trip-form" onSubmit={handleSubmit}>
      <label>
        Origin
        <input value={origin} onChange={(e) => setOrigin(e.target.value)} required />
      </label>
      <label>
        Destination
        <input value={destination} onChange={(e) => setDestination(e.target.value)} required />
      </label>
      <label>
        Departure
        <input type="datetime-local" value={departure} onChange={(e) => setDeparture(e.target.value)} required />
      </label>
      <div className="row">
        <label>
          Load (lb)
          <input type="number" min="0" value={loadWeight} onChange={(e) => setLoadWeight(e.target.value)} required />
        </label>
        <label>
          Checkpoint every
          <select value={interval} onChange={(e) => setInterval(e.target.value)}>
            <option value={10}>10 miles</option>
            <option value={25}>25 miles</option>
            <option value={50}>50 miles</option>
          </select>
        </label>
      </div>
      <button type="submit" disabled={loading}>
        {loading ? "Planning..." : "Plan routes"}
      </button>
    </form>
  );
}

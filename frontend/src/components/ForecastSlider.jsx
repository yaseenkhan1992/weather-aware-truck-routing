import { DomEvent } from "leaflet";
import { useEffect, useRef } from "react";

export default function ForecastSlider({ start, hour, incomplete, onChange }) {
  const box = useRef(null);

  // Yaseen : without this, dragging the slider also drags the map
  useEffect(() => {
    DomEvent.disableClickPropagation(box.current);
  }, []);

  const time = new Date(new Date(start).getTime() + hour * 3600 * 1000);
  const label = time.toLocaleString([], { weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });

  return (
    <div className="forecast" ref={box}>
      <label>
        Weather {hour} h after departure · {label}
        <input type="range" min="0" max="48" value={hour} onChange={(e) => onChange(Number(e.target.value))} />
      </label>
      {incomplete && <p className="error">Forecast is missing for some areas, try again in a minute</p>}
    </div>
  );
}

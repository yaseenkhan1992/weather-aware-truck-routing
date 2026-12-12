import { useEffect, useMemo, useState } from "react";
import { ImageOverlay } from "react-leaflet";
import { fetchHeatmap } from "../api";
import { heatmapImage } from "../heatmapImage";
import ForecastSlider from "./ForecastSlider";

export default function Heatmap({ plan }) {
  const [heatmap, setHeatmap] = useState(null);
  const [failed, setFailed] = useState(false);
  const [hour, setHour] = useState(0);

  useEffect(() => {
    let active = true;
    fetchHeatmap(plan)
      .then((data) => active && setHeatmap(data))
      .catch(() => active && setFailed(true));
    // Yaseen : ignore a late answer if the user already planned another trip
    return () => {
      active = false;
    };
  }, [plan]);

  // Yaseen : draw all 49 pictures once, the slider only swaps them
  const images = useMemo(
    () => heatmap && heatmap.cells[0].scores.map((_, index) => heatmapImage(heatmap, index)),
    [heatmap]
  );

  if (!heatmap) {
    return <div className="forecast">{failed ? "Heatmap is not available" : "Loading heatmap..."}</div>;
  }
  const incomplete = heatmap.cells.some((cell) => cell.scores[hour] === null);
  return (
    <>
      <ImageOverlay url={images[hour]} bounds={heatmap.bounds} opacity={0.5} />
      <ForecastSlider start={heatmap.start} hour={hour} incomplete={incomplete} onChange={setHour} />
    </>
  );
}

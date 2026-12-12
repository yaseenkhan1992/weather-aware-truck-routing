import { RISK_LEVELS } from "./risk";

const COLORS = RISK_LEVELS.map(({ color }) => [1, 3, 5].map((i) => parseInt(color.slice(i, i + 2), 16)));

function scoreColor(score) {
  const low = Math.min(Math.floor(score), COLORS.length - 2);
  const share = score - low;
  return COLORS[low].map((value, i) => value + (COLORS[low + 1][i] - value) * share);
}

// Yaseen : one pixel per grid cell, the browser blends the pixels when the map stretches the image
export function heatmapImage(heatmap, hour) {
  const canvas = document.createElement("canvas");
  canvas.width = heatmap.cols;
  canvas.height = heatmap.rows;
  const context = canvas.getContext("2d");

  heatmap.cells.forEach((cell) => {
    const score = cell.scores[hour];
    if (score === null) return;
    context.fillStyle = `rgb(${scoreColor(score).join(",")})`;
    context.fillRect(cell.col, cell.row, 1, 1);
  });
  return canvas.toDataURL();
}

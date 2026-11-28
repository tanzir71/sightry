// Frame preparation: letterbox scale, RGBA to planar tensors, coordinate scaling.

export function letterboxScale(width, height, size) {
  const scale = Math.min(size / width, size / height);
  return { scale, width: Math.round(width * scale), height: Math.round(height * scale) };
}

export function toBgrPlanes(rgba, width, height) {
  const n = width * height;
  const out = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    out[i] = rgba[i * 4 + 2];
    out[n + i] = rgba[i * 4 + 1];
    out[2 * n + i] = rgba[i * 4];
  }
  return out;
}

export function toRgbPlanes(rgba, width, height) {
  const n = width * height;
  const out = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    out[i] = rgba[i * 4];
    out[n + i] = rgba[i * 4 + 1];
    out[2 * n + i] = rgba[i * 4 + 2];
  }
  return out;
}

export function scaleDetection(detection, factor) {
  const { box } = detection;
  return {
    score: detection.score,
    box: { x: box.x / factor, y: box.y / factor, width: box.width / factor, height: box.height / factor },
    landmarks: detection.landmarks.map(([x, y]) => [x / factor, y / factor]),
  };
}

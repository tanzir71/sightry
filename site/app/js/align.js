// Least-squares 2D similarity transform (rotation, uniform scale, translation) and L2 normalisation.

export function similarityTransform(src, dst) {
  const n = src.length;
  let msx = 0, msy = 0, mdx = 0, mdy = 0;
  for (let i = 0; i < n; i++) {
    msx += src[i][0]; msy += src[i][1]; mdx += dst[i][0]; mdy += dst[i][1];
  }
  msx /= n; msy /= n; mdx /= n; mdy /= n;
  let den = 0, re = 0, im = 0;
  for (let i = 0; i < n; i++) {
    const sx = src[i][0] - msx, sy = src[i][1] - msy;
    const dx = dst[i][0] - mdx, dy = dst[i][1] - mdy;
    den += sx * sx + sy * sy;
    re += sx * dx + sy * dy;
    im += sx * dy - sy * dx;
  }
  const a = re / den;
  const b = im / den;
  const e = mdx - (a * msx - b * msy);
  const f = mdy - (b * msx + a * msy);
  return [a, b, -b, a, e, f];
}

export function l2normalize(vector) {
  let sum = 0;
  for (const value of vector) sum += value * value;
  const norm = Math.sqrt(sum) || 1;
  return Array.from(vector, (value) => value / norm);
}

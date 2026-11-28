// Enrollment quality checks for the largest face in view (Figma "Quality checks" chips).
export const PROMPTS = Object.freeze([
  'Look straight ahead',
  'Turn slightly left',
  'Turn slightly right',
  'Tilt your chin up a little',
  'Look straight ahead',
]);

export const MIN_FACE_RATIO = 0.2;
export const MIN_LUMA = 60;
export const MAX_LUMA = 210;

export function nextPrompt(shots) {
  return PROMPTS[Math.max(0, Math.min(shots, PROMPTS.length - 1))];
}

// faces: detections in frame pixels; frameHeight: height of the visible frame in the same pixels;
// luma: mean brightness 0..255 inside the largest face box; shots: shots taken so far.
export function qualityChecks({ faces, frameHeight, luma, shots }) {
  if (faces.length === 0) return [{ tone: 'warn', text: 'No face found' }];
  if (faces.length > 1) return [{ tone: 'warn', text: 'One face only' }];
  const ratio = faces[0].box.height / frameHeight;
  const size = ratio >= MIN_FACE_RATIO ? { tone: 'known', text: 'Face size good' } : { tone: 'warn', text: 'Move closer' };
  let light = { tone: 'known', text: 'Light good' };
  if (luma < MIN_LUMA) light = { tone: 'warn', text: 'Too dark' };
  else if (luma > MAX_LUMA) light = { tone: 'warn', text: 'Too bright' };
  return [size, light, { tone: 'warn', text: nextPrompt(shots) }];
}

export function isGoodShot(checks) {
  return checks.length === 3 && checks[0].tone === 'known' && checks[1].tone === 'known';
}

// Mean Rec.601 luma of an RGBA buffer region (x, y, w, h in pixels of a width-wide image).
export function meanLuma(rgba, width, box) {
  const x0 = Math.max(0, Math.floor(box.x));
  const y0 = Math.max(0, Math.floor(box.y));
  const x1 = Math.min(width, Math.ceil(box.x + box.width));
  const y1 = Math.ceil(box.y + box.height);
  let sum = 0;
  let n = 0;
  for (let y = y0; y < y1; y += 2) {
    for (let x = x0; x < x1; x += 2) {
      const i = (y * width + x) * 4;
      if (i + 2 >= rgba.length) continue;
      sum += 0.299 * rgba[i] + 0.587 * rgba[i + 1] + 0.114 * rgba[i + 2];
      n += 1;
    }
  }
  return n ? sum / n : 0;
}

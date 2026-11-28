// Session report export and import. Reports never contain embeddings or images.
import { ERROR_CODES, REPORT_FORMAT, SightryError } from './contracts.js';

export function buildReport({ people, sightings, dropped, now }) {
  return {
    format: REPORT_FORMAT,
    exportedAt: now,
    people: people.map((p) => ({ id: p.id, name: p.name })),
    sightings: sightings.map((s) => ({ at: s.at, personId: s.personId, name: s.name, score: Math.round(s.score * 100) / 100, camera: s.camera || 'Webcam' })),
    dropped,
  };
}

export function parseReport(text) {
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new SightryError(ERROR_CODES.BAD_REPORT, 'This file is not JSON.');
  }
  if (!data || data.format !== REPORT_FORMAT) throw new SightryError(ERROR_CODES.BAD_REPORT, 'This is not a Sightry report.');
  if (!Array.isArray(data.people) || !Array.isArray(data.sightings) || typeof data.dropped !== 'number') {
    throw new SightryError(ERROR_CODES.BAD_REPORT, 'This report is incomplete.');
  }
  for (const s of data.sightings) {
    if (typeof s.at !== 'string' || typeof s.personId !== 'string' || typeof s.name !== 'string' || typeof s.score !== 'number'
      || (s.camera !== undefined && typeof s.camera !== 'string')) {
      throw new SightryError(ERROR_CODES.BAD_REPORT, 'This report has a malformed sighting.');
    }
  }
  return data;
}

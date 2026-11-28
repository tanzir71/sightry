// Loads onnxruntime-web and both face models from same-origin bytes, and counts later requests.
import { ASSETS, ERROR_CODES, SightryError } from './contracts.js';

export async function loadRuntime({ importOrt, fetchBytes, onProgress = () => {} }) {
  const load = async (path) => {
    try {
      return await fetchBytes(path);
    } catch {
      throw new SightryError(ERROR_CODES.ASSET_FAILED, `Could not load ${path}.`);
    }
  };
  const ort = await importOrt(ASSETS.runtime);
  onProgress('runtime');
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmBinary = await load(ASSETS.wasm);
  onProgress('wasm');
  const detector = await ort.InferenceSession.create(await load(ASSETS.detector));
  onProgress('detector');
  const embedder = await ort.InferenceSession.create(await load(ASSETS.embedder));
  onProgress('embedder');
  return { ort, detector, embedder };
}

export function createRequestCounter(perf) {
  let since = Number.POSITIVE_INFINITY;
  return {
    start() { since = perf.now(); },
    count() { return perf.getEntriesByType('resource').filter((entry) => entry.startTime >= since).length; },
  };
}

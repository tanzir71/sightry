// Sightry Web contracts. Every shared name of the in-browser app lives here.
// Cards import from this file and never redefine these names. Do not edit in a card.

export const APP_VERSION = '0.3.0';
export const ORT_VERSION = '1.31.1';

// Paths are relative to site/app/ (the page URL). Files are fetched by scripts/fetch_web_assets.py.
export const ASSETS = Object.freeze({
  runtime: 'vendor/ort.wasm.bundle.min.mjs',
  wasm: 'vendor/ort-wasm-simd-threaded.wasm',
  detector: 'models/face_detection_yunet_2023mar.onnx',
  embedder: 'models/face_recognition_sface_2021dec_int8.onnx',
});

// YuNet 2023mar: input "input" float32 [1,3,640,640], BGR, values 0..255, no normalisation.
// Outputs per stride s in STRIDES: cls_s [1,N,1], obj_s [1,N,1], bbox_s [1,N,4], kps_s [1,N,10],
// N = (640 / s) ** 2, row-major over the grid (index = row * (640 / s) + col).
export const DETECTOR = Object.freeze({
  inputName: 'input',
  size: 640,
  strides: Object.freeze([8, 16, 32]),
  scoreThreshold: 0.6,
  nmsIou: 0.3,
  topK: 20,
  maxFaces: 5,
});

// SFace 2021dec int8: input "data" float32 [1,3,112,112], RGB, values 0..255; output "fc1" [1,128].
export const EMBEDDER = Object.freeze({ inputName: 'data', outputName: 'fc1', size: 112, dims: 128 });

// SFace alignment target: 5 landmarks in the 112x112 crop, in YuNet landmark order
// (image-left eye, image-right eye, nose tip, image-left mouth corner, image-right mouth corner).
export const SFACE_REFERENCE = Object.freeze([
  [38.2946, 51.6963],
  [73.5318, 51.5014],
  [56.0252, 71.7366],
  [41.5493, 92.3655],
  [70.7299, 92.2041],
]);

export const MATCH = Object.freeze({
  threshold: 0.40,
  minThreshold: 0.30,
  maxThreshold: 0.60,
  windowSize: 3,
  requiredHits: 2,
  cooldownMs: 60000,
  maxPhotosPerPerson: 5,
});

export const SAMPLE_INTERVAL_MS = 250;
export const STORAGE = Object.freeze({ dbName: 'sightry-web', dbVersion: 1, peopleStore: 'people' });
export const REPORT_FORMAT = 'sightry-report/v1';
export const ROUTES = Object.freeze(['watch', 'people', 'report']);

// Error codes thrown as `new SightryError(code, message)`.
export const ERROR_CODES = Object.freeze({
  BAD_REPORT: 'BAD_REPORT',
  NOT_FOUND: 'NOT_FOUND',
  TOO_MANY_PHOTOS: 'TOO_MANY_PHOTOS',
  EMPTY_NAME: 'EMPTY_NAME',
  ASSET_FAILED: 'ASSET_FAILED',
});

export class SightryError extends Error {
  constructor(code, message) {
    super(message);
    this.name = 'SightryError';
    this.code = code;
  }
}

/**
 * @typedef {{x:number, y:number, width:number, height:number}} Box
 * @typedef {{box: Box, landmarks: number[][], score: number}} Detection  landmarks: 5 [x, y] pairs
 * @typedef {{id:string, name:string, embeddings:number[][], createdAt:string}} Person
 * @typedef {{personId:string, name:string, score:number}} Match
 * @typedef {{at:string, personId:string, name:string, score:number, camera?:string}} Sighting  camera defaults to 'Webcam'
 * @typedef {{format:string, exportedAt:string, people:{id:string, name:string}[],
 *            sightings:Sighting[], dropped:number}} Report
 * @typedef {{data: Float32Array, dims: number[]}} TensorLike
 * @typedef {{inputNames: string[], outputNames: string[],
 *            run(feeds: Object<string, any>): Promise<Object<string, TensorLike>>}} SessionPort
 * @typedef {{get(key:string): Promise<any>, put(key:string, value:any): Promise<void>,
 *            delete(key:string): Promise<void>, keys(): Promise<string[]>}} KeyValueBackend
 */

// Module map: exact exports per file (all under site/app/js/). Cards implement these signatures.
//
// decode.js     decodeYunet(outputs: Object<string, TensorLike>, options = DETECTOR) -> Detection[]
//               nms(detections: Detection[], iou: number, topK: number) -> Detection[]
// preprocess.js letterboxScale(width, height, size) -> {scale, width, height}
//               toBgrPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, BGR)
//               toRgbPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, RGB)
//               scaleDetection(detection: Detection, factor: number) -> Detection     (divides coords)
// align.js      similarityTransform(src: number[][], dst: number[][]) -> [a, b, c, d, e, f]
//               l2normalize(vector: ArrayLike<number>) -> number[]
// match.js      cosine(a, b) -> number
//               bestMatch(embedding: number[], people: Person[], threshold: number) -> Match | null
//               createAlertGate(options = MATCH) -> {push(personId: string | null, nowMs: number): string | null}
// store.js      createMemoryBackend() -> KeyValueBackend
//               createIdbBackend(indexedDB) -> KeyValueBackend
//               createLibrary(backend: KeyValueBackend, makeId: () => string, now: () => string) -> Library
//               Library: list(): Promise<Person[]>, add(name): Promise<Person>,
//                        addEmbedding(id, embedding): Promise<Person>, remove(id): Promise<void>
// report.js     buildReport({people, sightings, dropped, now}) -> Report
//               parseReport(text: string) -> Report
// runtime.js    loadRuntime({importOrt, fetchBytes, onProgress}) -> Promise<{ort, detector, embedder}>
//               createRequestCounter(perf) -> {start(): void, count(): number}
// pipeline.js   createPipeline({ort, detector, embedder}) -> {analyze(frame, cropAligned): Promise<Face[]>}
//               frame: {rgba: Uint8ClampedArray (640x640 letterboxed), scale: number}
//               cropAligned(transform: number[6]) -> Promise<Uint8ClampedArray> (112x112 RGBA)
//               Face: {detection: Detection, embedding: number[]}  (detection in source coords)
// quality.js    qualityChecks({faces, frameHeight, luma, shots}) -> {tone:'known'|'warn', text}[]
//               nextPrompt(shots) -> string, isGoodShot(checks) -> boolean, meanLuma(rgba, width, box) -> number
// views/*.js    render functions returning HTML strings (see each view card)
//               shell.js: escapeHtml, icon, snapshot, initial, renderTopbar, renderFirstRun
//               people.js: renderPeople; watch.js: shortTime, renderWatch, renderCounters, renderAlert,
//               renderSheet, renderPauseButton; report.js: reportTitle, renderReport
// app.js        composition root (seam S005, restyled by v0.3 seam S102)

// One frame in, recognised faces out: detect, decode, align, embed.
import { DETECTOR, EMBEDDER, SFACE_REFERENCE } from './contracts.js';
import { decodeYunet, nms } from './decode.js';
import { toBgrPlanes, toRgbPlanes, scaleDetection } from './preprocess.js';
import { similarityTransform, l2normalize } from './align.js';

export function createPipeline({ ort, detector, embedder }) {
  return {
    async analyze(frame, cropAligned) {
      const size = DETECTOR.size;
      const input = new ort.Tensor('float32', toBgrPlanes(frame.rgba, size, size), [1, 3, size, size]);
      const outputs = await detector.run({ [DETECTOR.inputName]: input });
      const detections = nms(decodeYunet(outputs, DETECTOR), DETECTOR.nmsIou, DETECTOR.topK).slice(0, DETECTOR.maxFaces);
      const faces = [];
      for (const detection of detections) {
        const transform = similarityTransform(detection.landmarks, SFACE_REFERENCE);
        const crop = await cropAligned(transform);
        const e = EMBEDDER.size;
        const tensor = new ort.Tensor('float32', toRgbPlanes(crop, e, e), [1, 3, e, e]);
        const result = await embedder.run({ [EMBEDDER.inputName]: tensor });
        faces.push({ detection: scaleDetection(detection, frame.scale), embedding: l2normalize(result[EMBEDDER.outputName].data) });
      }
      return faces;
    },
  };
}

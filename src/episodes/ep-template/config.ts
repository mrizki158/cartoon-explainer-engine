import type { CaptionChunk } from "../../components/ExplainerPrimitives";

/**
 * Template starter episode 9:16 (1080x1920, 30 fps, 10 detik demo).
 * Duplikasi folder `src/episodes/ep-template/` saat membuat episode baru!
 */
export const TEMPLATE_CONFIG = {
  id: "Template-Episode-9x16",
  width: 1080,
  height: 1920,
  fps: 30,
  durationInFrames: 300,
} as const;

export const TEMPLATE_CAPTIONS: readonly CaptionChunk[] = [
  { text: "ENGINE *2.5D* *EXPLAINER*", startFrame: 0, endFrame: 75 },
  { text: "SIAP PRODUKSI ^SHORTS^", startFrame: 75, endFrame: 150 },
  { text: "ZONA AMAN *100%* ^BERSIH^", startFrame: 150, endFrame: 225 },
  { text: "PASTE ~MASTER~ ~PROMPT!~", startFrame: 225, endFrame: 295 },
];

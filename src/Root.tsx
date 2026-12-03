import React from "react";
import { Composition } from "remotion";
import { TemplateComposition } from "./episodes/ep-template/TemplateComposition";
import { TEMPLATE_CONFIG } from "./episodes/ep-template/config";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id={TEMPLATE_CONFIG.id}
        component={TemplateComposition}
        durationInFrames={TEMPLATE_CONFIG.durationInFrames}
        fps={TEMPLATE_CONFIG.fps}
        width={TEMPLATE_CONFIG.width}
        height={TEMPLATE_CONFIG.height}
      />
    </>
  );
};

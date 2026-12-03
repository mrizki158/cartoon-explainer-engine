import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  BoldCaption,
  FloatingZzz,
  SafeTopPill,
} from "../../components/ExplainerPrimitives";
import { ENGINE_COLORS, FONT_FAMILY } from "../../theme";
import { TEMPLATE_CAPTIONS, TEMPLATE_CONFIG } from "./config";

export const TemplateComposition: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardPop = spring({
    frame,
    fps,
    config: { damping: 11, stiffness: 200 },
  });
  const floatY = Math.sin(frame * 0.1) * 14;
  const endFade = interpolate(
    frame,
    [TEMPLATE_CONFIG.durationInFrames - 20, TEMPLATE_CONFIG.durationInFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 42%, #132245 0%, #060A17 78%)",
        overflow: "hidden",
      }}
    >
      <SafeTopPill
        text="CARTOON EXPLAINER ENGINE • READY ★"
        bg={ENGINE_COLORS.gold}
        color={ENGINE_COLORS.ink}
        startFrame={6}
      />

      {/* Stage tengah aman (280px - 1320px) */}
      <div
        style={{
          position: "absolute",
          top: 560,
          left: 110,
          right: 150,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${floatY}px) scale(${0.8 + cardPop * 0.2})`,
        }}
      >
        <div
          style={{
            width: 340,
            height: 340,
            borderRadius: "50%",
            background: "linear-gradient(145deg, #38BDF8, #1D4ED8)",
            border: `10px solid ${ENGINE_COLORS.ink}`,
            boxShadow: `0 18px 0 ${ENGINE_COLORS.ink}, 0 0 60px rgba(56,189,248,0.35)`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: FONT_FAMILY,
            fontWeight: 900,
            fontSize: 108,
            color: ENGINE_COLORS.white,
            WebkitTextStroke: `12px ${ENGINE_COLORS.ink}`,
            paintOrder: "stroke fill",
          }}
        >
          2.5D
        </div>
        <div
          style={{
            marginTop: 42,
            backgroundColor: ENGINE_COLORS.pillBg,
            border: `7px solid ${ENGINE_COLORS.ink}`,
            boxShadow: `0 10px 0 ${ENGINE_COLORS.ink}`,
            borderRadius: 28,
            padding: "18px 34px",
            fontFamily: FONT_FAMILY,
            fontWeight: 900,
            fontSize: 34,
            color: ENGINE_COLORS.cyanCool,
            textAlign: "center",
          }}
        >
          1080×1920 • 30 FPS • -14 LUFS
        </div>
      </div>

      <FloatingZzz left={680} top={580} startFrame={20} />

      <BoldCaption chunks={TEMPLATE_CAPTIONS} />

      {endFade > 0 && (
        <AbsoluteFill
          style={{
            backgroundColor: "#000000",
            opacity: endFade,
            pointerEvents: "none",
            zIndex: 100,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

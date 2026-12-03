import React from "react";
import {
  Img,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ENGINE_COLORS, FONT_FAMILY } from "../theme";

export type CaptionChunk = {
  /** `*kata*` = emas #FFD23F, `~kata~` = merah muda #FF9AA8, `^kata^` = biru cyan #38BDF8 */
  readonly text: string;
  readonly startFrame: number;
  readonly endFrame: number;
};

/**
 * Caption standar channel: Poppins 900 ALL-CAPS, stroke hitam tebal 16px,
 * tanpa kotak latar, terkunci di zona aman bawah YouTube Shorts / Reels.
 */
export const BoldCaption: React.FC<{
  readonly chunks: readonly CaptionChunk[];
}> = ({ chunks }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const active = chunks.find(
    (c) => frame >= c.startFrame && frame < c.endFrame
  );
  if (!active) {
    return null;
  }

  const pop = spring({
    frame: Math.max(0, frame - active.startFrame),
    fps,
    config: { damping: 13, stiffness: 300, mass: 0.55 },
  });

  const tokens = active.text.split(" ");

  return (
    <div
      style={{
        position: "absolute",
        bottom: 335,
        left: 88,
        right: 124,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 90,
      }}
    >
      <div
        style={{
          maxWidth: 868,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          columnGap: 18,
          rowGap: 6,
          fontFamily: FONT_FAMILY,
          fontWeight: 900,
          fontSize: 74,
          lineHeight: 1.08,
          letterSpacing: -0.5,
          textTransform: "uppercase",
          opacity: pop,
          scale: `${0.84 + pop * 0.16}`,
          translate: `0px ${(1 - pop) * 14}px`,
          filter: `drop-shadow(0px 9px 0px ${ENGINE_COLORS.ink})`,
        }}
      >
        {tokens.map((raw, idx) => {
          let color: string = ENGINE_COLORS.white;
          let label = raw;
          const match = raw.match(/^([*~^])(.+?)\1([.,!?:;]*)$/);
          if (match) {
            color =
              match[1] === "*"
                ? ENGINE_COLORS.gold
                : match[1] === "~"
                  ? ENGINE_COLORS.pinkSoft
                  : ENGINE_COLORS.cyanCool;
            label = `${match[2]}${match[3]}`;
          }
          return (
            <span
              key={`${active.startFrame}-${idx}`}
              style={{
                color,
                WebkitTextStroke: `16px ${ENGINE_COLORS.ink}`,
                paintOrder: "stroke fill",
              }}
            >
              {label}
            </span>
          );
        })}
      </div>
    </div>
  );
};

/**
 * Pill status atas yang otomatis aman di bawah zona merah atas (0–280px)
 * dan kiri rail tombol kanan Shorts/Reels.
 */
export const SafeTopPill: React.FC<{
  readonly text: string;
  readonly bg: string;
  readonly color?: string;
  readonly startFrame: number;
  readonly shake?: boolean;
}> = ({ text, bg, color = ENGINE_COLORS.white, startFrame, shake = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < startFrame) {
    return null;
  }
  const pop = spring({
    frame: frame - startFrame,
    fps,
    config: { damping: 11, stiffness: 260, mass: 0.6 },
  });
  const shakeX = shake
    ? Math.sin(frame * 2.3) * 9 * Math.max(0, 1 - (frame - startFrame) / 24)
    : 0;

  return (
    <div
      style={{
        position: "absolute",
        top: 295,
        left: 72,
        right: 132,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 65,
      }}
    >
      <div
        style={{
          backgroundColor: bg,
          color,
          fontFamily: FONT_FAMILY,
          fontWeight: 900,
          fontSize: 32,
          letterSpacing: 0.6,
          textTransform: "uppercase",
          padding: "13px 30px",
          borderRadius: 999,
          border: `7px solid ${ENGINE_COLORS.ink}`,
          boxShadow: `0 9px 0 ${ENGINE_COLORS.ink}`,
          opacity: pop,
          transform: `translate(${shakeX}px, ${(1 - pop) * -20}px) scale(${0.74 + pop * 0.26})`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/**
 * Gelembung reaksi karakter bulat di pojok aman kanan-atas (bebas dari rail tombol).
 */
export const ReactionBubble: React.FC<{
  readonly src: string;
  readonly startFrame: number;
  readonly left?: number;
  readonly right?: number;
  readonly top?: number;
  readonly size?: number;
  readonly ringColor?: string;
  readonly shake?: boolean;
}> = ({
  src,
  startFrame,
  left,
  right = 140,
  top = 405,
  size = 195,
  ringColor = ENGINE_COLORS.gold,
  shake = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < startFrame) {
    return null;
  }
  const pop = spring({
    frame: frame - startFrame,
    fps,
    config: { damping: 10, stiffness: 270, mass: 0.55 },
  });
  const jitterX = shake ? Math.sin(frame * 2.1) * 6 : 0;
  const tilt = shake ? Math.sin(frame * 1.5) * 5 : Math.sin(frame * 0.14) * 3.5;

  return (
    <div
      style={{
        position: "absolute",
        left,
        right: left !== undefined ? undefined : right,
        top,
        width: size,
        height: size,
        borderRadius: "50%",
        backgroundColor: "#0F172A",
        border: `8px solid ${ENGINE_COLORS.ink}`,
        boxShadow: `0 0 0 5px ${ringColor}, 0 11px 0 ${ENGINE_COLORS.ink}`,
        overflow: "hidden",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `translate(${jitterX}px, ${(1 - pop) * 30}px) scale(${0.4 + pop * 0.6}) rotate(${tilt}deg)`,
        opacity: pop,
        zIndex: 45,
      }}
    >
      <Img src={src} style={{ width: "92%", height: "92%", objectFit: "contain" }} />
    </div>
  );
};

/**
 * Huruf Zzz mengambang lembut untuk adegan tidur pulas.
 */
export const FloatingZzz: React.FC<{
  readonly left: number;
  readonly top: number;
  readonly startFrame: number;
}> = ({ left, top, startFrame }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) {
    return null;
  }
  const t = frame - startFrame;
  return (
    <div style={{ position: "absolute", left, top, pointerEvents: "none", zIndex: 45 }}>
      {[0, 1, 2].map((i) => {
        const cyc = ((t + i * 24) % 72) / 72;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: i * 28 + Math.sin(cyc * Math.PI * 2 + i) * 16,
              top: -cyc * 135,
              fontFamily: FONT_FAMILY,
              fontWeight: 900,
              fontSize: 40 + i * 12,
              color: i === 1 ? ENGINE_COLORS.gold : "#BAE6FD",
              WebkitTextStroke: `8px ${ENGINE_COLORS.ink}`,
              paintOrder: "stroke fill",
              opacity: interpolate(cyc, [0, 0.2, 0.78, 1], [0, 1, 0.9, 0]),
            }}
          >
            Z
          </div>
        );
      })}
    </div>
  );
};

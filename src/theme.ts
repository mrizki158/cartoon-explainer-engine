import { loadFont } from "@remotion/google-fonts/Poppins";

const poppins = loadFont("normal", {
  weights: ["500", "700", "800", "900"],
  subsets: ["latin"],
});

export const FONT_FAMILY = poppins.fontFamily;

export const ENGINE_COLORS = {
  bgNavy: "#060A17",
  pillBg: "#101A2E",
  ink: "#0B0F1A",
  white: "#FFFFFF",
  gold: "#FFD23F",
  amber: "#F59E0B",
  pinkSoft: "#FF9AA8",
  pinkNoise: "#F472B6",
  redHot: "#EF4444",
  cyanCool: "#38BDF8",
  greenCalm: "#4ADE80",
} as const;

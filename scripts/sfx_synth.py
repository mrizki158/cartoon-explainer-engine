"""Zero-dependency procedural Python SFX synthesizer (fallback when local SFX lacks a match).
Generates clean, deterministic 44.1kHz mono WAV SFX into `public/assets/sfx/`.

Usage:
    python scripts/sfx_synth.py --list
    python scripts/sfx_synth.py --only switch_click keyboard_type radar_beep
    python scripts/sfx_synth.py --all
"""
import argparse
import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "assets" / "sfx"
SR = 44100


def write_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        packed = struct.pack(
            f"<{len(samples)}h",
            *[max(-32767, min(32767, int(s * 32767))) for s in samples],
        )
        w.writeframes(packed)


def gen_clock_tick() -> list[float]:
    out = []
    for i in range(int(SR * 0.22)):
        t = i / SR
        env = math.exp(-t * 48)
        s = env * (0.65 * math.sin(2 * math.pi * 1650 * t) + 0.35 * math.sin(2 * math.pi * 3100 * t))
        out.append(s * 0.8)
    return out


def gen_curtain_pull() -> list[float]:
    out = []
    lp = 0.0
    rng = random.Random(42)
    for i in range(int(SR * 0.65)):
        t = i / SR
        env = math.sin(math.pi * min(1.0, t / 0.65)) ** 1.4
        lp = 0.88 * lp + 0.12 * rng.uniform(-1.0, 1.0)
        out.append(lp * env * 0.75)
    return out


def gen_kick_boing() -> list[float]:
    out = []
    for i in range(int(SR * 0.38)):
        t = i / SR
        thump = math.exp(-t * 28) * math.sin(2 * math.pi * (190 - 120 * min(1.0, t * 8)) * t)
        swoosh = math.exp(-t * 10) * math.sin(2 * math.pi * (320 + 950 * t) * t) * 0.35
        out.append((thump * 0.75 + swoosh) * 0.85)
    return out


def gen_switch_click() -> list[float]:
    out = []
    rng = random.Random(7)
    for i in range(int(SR * 0.12)):
        t = i / SR
        snap = math.exp(-t * 110) * (0.6 * math.sin(2 * math.pi * 2400 * t) + 0.4 * rng.uniform(-1, 1))
        body = math.exp(-t * 45) * math.sin(2 * math.pi * 520 * t) * 0.45
        out.append((snap + body) * 0.85)
    return out


def gen_keyboard_type() -> list[float]:
    out = [0.0] * int(SR * 0.75)
    rng = random.Random(101)
    for tap_t in (0.02, 0.11, 0.19, 0.29, 0.36, 0.47, 0.56):
        start = int(tap_t * SR)
        pitch = 1900 + rng.uniform(-300, 400)
        for j in range(int(SR * 0.045)):
            idx = start + j
            if idx >= len(out):
                break
            t = j / SR
            env = math.exp(-t * 95)
            out[idx] += env * (0.55 * math.sin(2 * math.pi * pitch * t) + 0.45 * rng.uniform(-1, 1)) * 0.5
    return out


def gen_radar_beep() -> list[float]:
    out = []
    for i in range(int(SR * 0.26)):
        t = i / SR
        env = min(1.0, t / 0.01) * math.exp(-max(0.0, t - 0.06) * 20)
        s = math.sin(2 * math.pi * 1320 * t) + 0.25 * math.sin(2 * math.pi * 2640 * t)
        out.append(s * env * 0.65)
    return out


def gen_whoosh_soft() -> list[float]:
    out = []
    lp = 0.0
    rng = random.Random(19)
    dur = 0.42
    for i in range(int(SR * dur)):
        t = i / SR
        p = t / dur
        env = math.sin(math.pi * p) ** 1.6
        alpha = 0.06 + 0.18 * math.sin(math.pi * p)
        lp = (1.0 - alpha) * lp + alpha * rng.uniform(-1.0, 1.0)
        out.append(lp * env * 0.85)
    return out


def gen_pop_bubble() -> list[float]:
    out = []
    for i in range(int(SR * 0.16)):
        t = i / SR
        freq = 360 + 680 * (t / 0.16)
        env = math.sin(math.pi * min(1.0, t / 0.16)) * math.exp(-t * 14)
        out.append(math.sin(2 * math.pi * freq * t) * env * 0.85)
    return out


def gen_chime_reward() -> list[float]:
    out = []
    for i in range(int(SR * 0.72)):
        t = i / SR
        n1 = math.exp(-t * 6.5) * math.sin(2 * math.pi * 587.33 * t)
        n2 = (math.exp(-(t - 0.09) * 5.5) * math.sin(2 * math.pi * 880.0 * (t - 0.09))) if t >= 0.09 else 0.0
        n3 = (math.exp(-(t - 0.18) * 4.8) * math.sin(2 * math.pi * 1174.66 * (t - 0.18))) if t >= 0.18 else 0.0
        out.append((n1 * 0.42 + n2 * 0.42 + n3 * 0.48) * 0.75)
    return out


GENERATORS = {
    "clock_tick": ("py_clock_tick.wav", gen_clock_tick),
    "curtain_pull": ("py_curtain_pull.wav", gen_curtain_pull),
    "kick_boing": ("py_kick_boing.wav", gen_kick_boing),
    "switch_click": ("py_switch_click.wav", gen_switch_click),
    "keyboard_type": ("py_keyboard_type.wav", gen_keyboard_type),
    "radar_beep": ("py_radar_beep.wav", gen_radar_beep),
    "whoosh_soft": ("py_whoosh_soft.wav", gen_whoosh_soft),
    "pop_bubble": ("py_pop_bubble.wav", gen_pop_bubble),
    "chime_reward": ("py_chime_reward.wav", gen_chime_reward),
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Procedural Python SFX synthesizer for Remotion.")
    ap.add_argument("--list", action="store_true", help="List available procedural SFX presets")
    ap.add_argument("--all", action="store_true", help="Generate all presets into public/assets/sfx/")
    ap.add_argument("--only", nargs="+", default=[], help="Generate specific preset name(s)")
    args = ap.parse_args()

    if args.list:
        print("Available procedural SFX presets:")
        for key, (fname, _) in GENERATORS.items():
            print(f"  - {key:<15} -> public/assets/sfx/{fname}")
        return

    targets = list(GENERATORS.keys()) if args.all else args.only
    if not targets:
        ap.print_help()
        return

    for key in targets:
        if key not in GENERATORS:
            print(f"WARN: unknown preset '{key}' (use --list)")
            continue
        fname, fn = GENERATORS[key]
        out_path = OUT_DIR / fname
        write_wav(out_path, fn())
        print(f"OK generated -> {out_path}")


if __name__ == "__main__":
    main()

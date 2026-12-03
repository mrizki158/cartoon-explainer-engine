"""Word-level voiceover alignment for Remotion using faster-whisper (local/offline).

Usage:
    python scripts/align_vo.py public/assets/voiceover/06-tidur-di-mars.wav --out out/words.json
    python scripts/align_vo.py public/assets/voiceover/06-tidur-di-mars.wav --ts-out src/episodes/my-ep/words.ts --fps 30
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np


def load_audio_16k_mono(src: Path) -> np.ndarray:
    """Decode any audio format to 16kHz mono float32 numpy array via ffmpeg (avoids PyAV API mismatches)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        root = Path(__file__).resolve().parent.parent
        for cand in root.glob("node_modules/@remotion/compositor-*/ffmpeg*"):
            if cand.is_file() and cand.suffix.lower() in ("", ".exe"):
                ffmpeg = str(cand)
                break
    if not ffmpeg:
        raise FileNotFoundError("ffmpeg not found in PATH or Remotion compositor.")

    cmd = [
        ffmpeg, "-v", "error", "-i", str(src),
        "-f", "s16le", "-acodec", "pcm_s16le", "-ac", "1", "-ar", "16000", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def main() -> None:
    ap = argparse.ArgumentParser(description="Align local VO audio to word-level Remotion timestamps.")
    ap.add_argument("audio", help="Path to local VO audio (.wav / .mp3 / .m4a)")
    ap.add_argument("--out", default="", help="Optional JSON output path")
    ap.add_argument("--ts-out", default="", help="Optional Remotion TypeScript output path")
    ap.add_argument("--lang", default="id", help="Language code (default: id)")
    ap.add_argument("--model", default="small", help="faster-whisper model (tiny|base|small|medium)")
    ap.add_argument("--fps", type=int, default=30, help="Remotion composition FPS (default: 30)")
    args = ap.parse_args()

    src = Path(args.audio)
    if not src.exists():
        print(f"ERROR: audio file not found: {src}", file=sys.stderr)
        sys.exit(1)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "ERROR: faster-whisper is not installed. Run: python -m pip install faster-whisper",
            file=sys.stderr,
        )
        sys.exit(1)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    audio_arr = load_audio_16k_mono(src)
    segments, info = model.transcribe(audio_arr, language=args.lang, word_timestamps=True)

    words = []
    for seg in segments:
        for w in (seg.words or []):
            tok = (w.word or "").strip()
            if not tok:
                continue
            start_ms = round(float(w.start) * 1000)
            end_ms = round(float(w.end) * 1000)
            words.append(
                {
                    "text": tok,
                    "startMs": start_ms,
                    "endMs": end_ms,
                    "startFrame": round((start_ms / 1000.0) * args.fps),
                    "endFrame": round((end_ms / 1000.0) * args.fps),
                }
            )

    dur_sec = round(float(info.duration), 3) if getattr(info, "duration", None) else (
        round(words[-1]["endMs"] / 1000.0, 3) if words else 0.0
    )
    total_frames = round(dur_sec * args.fps)

    payload = {
        "audio": str(src),
        "language": args.lang,
        "fps": args.fps,
        "durationSec": dur_sec,
        "totalFrames": total_frames,
        "wordCount": len(words),
        "words": words,
    }

    out_json = Path(args.out) if args.out else src.with_suffix(".words.json")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK JSON: {len(words)} words (~{dur_sec:.2f}s / {total_frames}f @ {args.fps}fps) -> {out_json}")

    if args.ts_out:
        out_ts = Path(args.ts_out)
        out_ts.parent.mkdir(parents=True, exist_ok=True)
        ts_lines = [
            f"// Auto-generated from {src.name} via scripts/align_vo.py ({args.fps}fps)",
            "export type AlignedWord = {",
            "  readonly text: string;",
            "  readonly startMs: number;",
            "  readonly endMs: number;",
            "  readonly startFrame: number;",
            "  readonly endFrame: number;",
            "};",
            "",
            f"export const VO_DURATION_SEC = {dur_sec};",
            f"export const VO_DURATION_FRAMES = {total_frames};",
            "",
            "export const VO_WORDS: readonly AlignedWord[] = "
            + json.dumps(words, indent=2, ensure_ascii=False)
            + ";",
            "",
        ]
        out_ts.write_text("\n".join(ts_lines), encoding="utf-8")
        print(f"OK TS:   {out_ts}")


if __name__ == "__main__":
    main()

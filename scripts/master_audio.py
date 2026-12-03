"""Audio mastering utility for Remotion videos:
1) Post-master any rendered MP4 to -14.0 LUFS / -1.5 dBTP (2-pass EBU R128 loudnorm, lossless video copy).
2) Optional pre-mix of VO + BGM with automatic sidechain ducking + -14.0 LUFS loudnorm.

Usage:
    # Post-master rendered MP4 (video copied losslessly, ~2 seconds)
    python scripts/master_audio.py out/tidur-di-mars-hybrid3d-9x16.mp4 out/tidur-di-mars-hybrid3d-master.mp4

    # Pre-mix local VO + BGM with automatic sidechain ducking
    python scripts/master_audio.py --mix-vo public/assets/voiceover/06-tidur-di-mars.wav --bgm "public/assets/bgm/Scheming Weasel Faster (Kevin Macleod) - Vanoss Gaming Background Music (HD).mp3" --out out/vo-ducked-master.wav
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_ffmpeg() -> str:
    in_path = shutil.which("ffmpeg")
    if in_path:
        return in_path
    # Fallback to Remotion's bundled ffmpeg binary inside node_modules
    for candidate in ROOT.glob("node_modules/@remotion/compositor-*/ffmpeg*"):
        if candidate.is_file() and candidate.suffix.lower() in ("", ".exe"):
            return str(candidate)
    raise FileNotFoundError(
        "ffmpeg not found in PATH or node_modules/@remotion/compositor-*. Please install ffmpeg."
    )


def measure_loudness(ffmpeg: str, input_path: Path) -> dict:
    cmd = [
        ffmpeg, "-v", "info", "-y", "-i", str(input_path),
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9:print_format=json",
        "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    match = re.search(r'\{[^{}]*"input_i"[^{}]*\}', proc.stderr, re.S)
    if not match:
        raise RuntimeError(f"Failed measuring loudness:\n{proc.stderr[-600:]}")
    return json.loads(match.group(0))


def build_loudnorm_filter(stats: dict) -> str:
    return (
        "loudnorm=I=-14.0:TP=-1.5:LRA=9:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )


def master_mp4(ffmpeg: str, src: Path, dst: Path) -> None:
    if not src.exists():
        raise FileNotFoundError(f"Input MP4 not found: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() == dst.resolve():
        raise ValueError("Output path must differ from input path.")

    print(f"Pass 1/2 measuring loudness: {src.name} ...")
    before = measure_loudness(ffmpeg, src)
    af = build_loudnorm_filter(before)

    print(f"Pass 2/2 mastering to -14.0 LUFS / -1.5 dBTP (video stream copied losslessly) ...")
    cmd = [
        ffmpeg, "-v", "error", "-y", "-i", str(src),
        "-c:v", "copy",
        "-af", af,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(dst),
    ]
    subprocess.run(cmd, check=True)

    after = measure_loudness(ffmpeg, dst)
    print(
        f"OK mastered MP4 -> {dst}\n"
        f"  Before: I={before.get('input_i')} LUFS | TP={before.get('input_tp')} dBTP\n"
        f"  After:  I={after.get('input_i')} LUFS | TP={after.get('input_tp')} dBTP"
    )


def mix_vo_bgm(ffmpeg: str, vo: Path, bgm: Path, dst: Path, bgm_gain: float) -> None:
    if not vo.exists():
        raise FileNotFoundError(f"VO not found: {vo}")
    if not bgm.exists():
        raise FileNotFoundError(f"BGM not found: {bgm}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    raw_tmp = dst.with_suffix(".raw.wav")

    # Sidechain ducking: BGM ducks smoothly whenever VO speaks
    filter_complex = (
        f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[vo_main][vo_sc];"
        f"[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={bgm_gain}[bgm_in];"
        f"[bgm_in][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=280[bgm_duck];"
        f"[vo_main][bgm_duck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[mix]"
    )
    subprocess.run(
        [
            ffmpeg, "-v", "error", "-y",
            "-i", str(vo), "-stream_loop", "-1", "-i", str(bgm),
            "-filter_complex", filter_complex,
            "-map", "[mix]", "-ar", "48000", "-ac", "2", str(raw_tmp),
        ],
        check=True,
    )

    stats = measure_loudness(ffmpeg, raw_tmp)
    af = build_loudnorm_filter(stats)
    subprocess.run(
        [ffmpeg, "-v", "error", "-y", "-i", str(raw_tmp), "-af", af, "-ar", "48000", "-ac", "2", str(dst)],
        check=True,
    )
    raw_tmp.unlink(missing_ok=True)
    after = measure_loudness(ffmpeg, dst)
    print(
        f"OK sidechain-ducked mix -> {dst} | "
        f"I={after.get('input_i')} LUFS | TP={after.get('input_tp')} dBTP"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="EBU R128 -14 LUFS mastering & optional VO+BGM sidechain ducking.")
    ap.add_argument("input_mp4", nargs="?", help="Rendered Remotion MP4 to loudness-master")
    ap.add_argument("output_mp4", nargs="?", help="Output mastered MP4 path")
    ap.add_argument("--mix-vo", default="", help="Pre-mix mode: path to local VO audio")
    ap.add_argument("--bgm", default="", help="Pre-mix mode: path to BGM audio")
    ap.add_argument("--bgm-gain", type=float, default=0.14, help="Pre-duck BGM volume (default: 0.14)")
    ap.add_argument("--out", default="", help="Pre-mix mode: output WAV path")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()

    if args.mix_vo:
        if not args.bgm or not args.out:
            print("ERROR: --mix-vo requires --bgm and --out", file=sys.stderr)
            sys.exit(1)
        mix_vo_bgm(ffmpeg, Path(args.mix_vo), Path(args.bgm), Path(args.out), args.bgm_gain)
    elif args.input_mp4 and args.output_mp4:
        master_mp4(ffmpeg, Path(args.input_mp4), Path(args.output_mp4))
    else:
        ap.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

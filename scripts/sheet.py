"""Build a visual QC contact sheet (with optional 9:16 / 16:9 safe-zone overlay)
from any folder of Remotion preview PNG frames.

Usage:
    python scripts/sheet.py out/mars-hybrid3d-previews --zona
    python scripts/sheet.py out/flat-mars-previews --zona --cols 5
"""
import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw


def draw_safe_zones(im: Image.Image) -> Image.Image:
    w, h = im.size
    wide = w > h
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    if wide:
        # 16:9 safe guides
        sx, sy = w / 1920.0, h / 1080.0
        d.rectangle([0, 0, w, int(48 * sy)], fill=(255, 60, 60, 55))
        d.rectangle([0, int(990 * sy), w, h], fill=(255, 60, 60, 55))
        d.rectangle([0, 0, int(48 * sx), h], fill=(255, 165, 0, 45))
        d.rectangle([int(1872 * sx), 0, w, h], fill=(255, 165, 0, 45))
        d.line([(0, int(860 * sy)), (w, int(860 * sy))], fill=(60, 220, 160, 180), width=4)
        d.line([(0, int(985 * sy)), (w, int(985 * sy))], fill=(60, 220, 160, 180), width=4)
    else:
        # 9:16 YouTube Shorts / IG Reels safe zones (matching channel-style.md)
        sx, sy = w / 1080.0, h / 1920.0
        # Red: top chrome (0-180px) + subtle headroom line at 280px
        d.rectangle([0, 0, w, int(180 * sy)], fill=(255, 60, 60, 60))
        d.line([(0, int(280 * sy)), (w, int(280 * sy))], fill=(255, 120, 120, 140), width=3)
        # Red: bottom Shorts title / Subscribe overlay (1620-1920px)
        d.rectangle([0, int(1620 * sy), w, h], fill=(255, 60, 60, 65))
        # Orange: right-side Like / Comment / Share rail (940-1080px, y=780-1620px)
        d.rectangle([int(940 * sx), int(780 * sy), w, int(1620 * sy)], fill=(255, 165, 0, 60))
        # Green: dedicated lower-center caption band (1350-1600px)
        d.line([(0, int(1350 * sy)), (w, int(1350 * sy))], fill=(60, 220, 160, 200), width=5)
        d.line([(0, int(1600 * sy)), (w, int(1600 * sy))], fill=(60, 220, 160, 200), width=5)

    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser(description="Create a QC contact sheet from Remotion PNG previews.")
    ap.add_argument("folder", help="Folder containing preview PNG frames (e.g. out/mars-hybrid3d-previews)")
    ap.add_argument("--zona", action="store_true", help="Overlay 9:16 / 16:9 platform safe zones")
    ap.add_argument("--cols", type=int, default=5, help="Columns per row (default: 5)")
    ap.add_argument("--out", default="", help="Optional output JPG path")
    args = ap.parse_args()

    folder = Path(args.folder)
    imgs = sorted(folder.glob("*.png"))
    if not imgs:
        print(f"ERROR: no PNG files found in {folder}", file=sys.stderr)
        sys.exit(1)

    first = Image.open(imgs[0])
    wide = first.width > first.height
    tw, th = (480, 270) if wide else (270, 480)
    cols = min(2 if wide else args.cols, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    pad = 14

    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad) + pad), (16, 20, 34))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(imgs):
        im = Image.open(p).convert("RGB")
        if args.zona:
            im = draw_safe_zones(im)
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
        c, r = idx % cols, idx // cols
        x, y = pad + c * (tw + pad), pad + r * (th + pad)
        sheet.paste(im, (x, y))
        label = p.stem[:18]
        draw.rectangle([x, y, x + 135, y + 26], fill=(11, 15, 26))
        draw.text((x + 8, y + 6), label, fill=(255, 240, 200))

    out_path = Path(args.out) if args.out else folder / ("_zona.jpg" if args.zona else "_sheet.jpg")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)
    print(f"OK contact sheet ({len(imgs)} frames) -> {out_path}")


if __name__ == "__main__":
    main()

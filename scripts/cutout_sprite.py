"""Clean chroma-green (#00FF00) background removal for bold-ink cartoon sprites.
Uses edge-connected flood-fill from image corners + soft green-spill suppression
+ tight alpha bounding-box crop with comfortable padding.

Usage:
    python scripts/cutout_sprite.py input.png output.png
    python scripts/cutout_sprite.py --dir public/assets/episodes/ep4/raw public/assets/episodes/ep4/poses
"""
import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image


def is_green_bg(r: float, g: float, b: float, strict: bool = False) -> bool:
    """Detect chroma-green screen pixels without touching white or baby-blue pajamas."""
    if strict:
        return g > 135 and (g - max(r, b)) > 48
    return g > 105 and (g - max(r, b)) > 26


def cutout_image(src: Path, dst: Path, pad: int = 24) -> None:
    im = Image.open(src).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Sample border color to ensure it's green-keyed; fallback to corner color distance if needed
    border_pixels = np.concatenate([arr[0, :, :3], arr[-1, :, :3], arr[:, 0, :3], arr[:, -1, :3]], axis=0)
    bg_med = np.median(border_pixels, axis=0)
    use_green = bg_med[1] > 140 and (bg_med[1] - max(bg_med[0], bg_med[2])) > 50

    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    # Seed from all 4 borders
    for x in range(w):
        for y in (0, h - 1):
            visited[y, x] = True
            q.append((y, x))
    for y in range(1, h - 1):
        for x in (0, w - 1):
            visited[y, x] = True
            q.append((y, x))

    while q:
        y, x = q.popleft()
        pr, pg, pb = r[y, x], g[y, x], b[y, x]
        match = (
            is_green_bg(pr, pg, pb, strict=False)
            if use_green
            else (np.linalg.norm(np.array([pr, pg, pb]) - bg_med) < 38.0)
        )
        if not match:
            continue
        bg_mask[y, x] = True
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(bg_mask, 0.0, 255.0)

    # Also clear enclosed pure chroma-green pockets (e.g., gaps inside coiled cooling tubes)
    if use_green:
        interior_green = (~bg_mask) & (g > 155.0) & ((g - np.maximum(r, b)) > 65.0)
        bg_mask = bg_mask | interior_green
        alpha = np.where(bg_mask, 0.0, 255.0)

    # Anti-aliased halo cleanup on 1-2px frontier touching bg_mask
    if use_green:
        # Dilate bg_mask by 2px to inspect fringe pixels only
        fringe = bg_mask.copy()
        for _ in range(2):
            f_pad = np.pad(fringe, 1, mode="edge")
            fringe = (
                f_pad[:-2, 1:-1]
                | f_pad[2:, 1:-1]
                | f_pad[1:-1, :-2]
                | f_pad[1:-1, 2:]
                | fringe
            )
        edge_only = fringe & (~bg_mask)
        green_excess = g - np.maximum(r, b)
        # Soft feather where green bleed sits on the outer ink anti-aliasing edge
        soft_fade = np.clip(1.0 - (green_excess - 12.0) / 40.0, 0.0, 1.0)
        alpha = np.where(edge_only & (green_excess > 12.0), alpha * soft_fade, alpha)
        # Despill green fringe into neutral dark ink / clean edge
        arr[:, :, 1] = np.where(edge_only & (g > np.maximum(r, b)), np.maximum(r, b), g)

    arr[:, :, 3] = np.clip(alpha, 0, 255)
    out_rgba = arr.astype(np.uint8)

    # Tight crop to visible sprite bounds + padding
    ys, xs = np.where(out_rgba[:, :, 3] > 20)
    if len(ys) > 0:
        y0 = max(0, int(ys.min()) - pad)
        y1 = min(h, int(ys.max()) + pad + 1)
        x0 = max(0, int(xs.min()) - pad)
        x1 = min(w, int(xs.max()) + pad + 1)
        out_rgba = out_rgba[y0:y1, x0:x1]

    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_rgba, mode="RGBA").save(dst)
    print(f"OK cutout -> {dst} ({out_rgba.shape[1]}x{out_rgba.shape[0]})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", action="store_true", help="Batch convert all PNGs in src_dir to dst_dir")
    ap.add_argument("src")
    ap.add_argument("dst")
    args = ap.parse_args()

    src = Path(args.src)
    dst = Path(args.dst)
    if args.dir:
        for p in sorted(src.glob("*.png")):
            cutout_image(p, dst / p.name)
    else:
        cutout_image(src, dst)


if __name__ == "__main__":
    main()

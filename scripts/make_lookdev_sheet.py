"""Builds a visual Asset & Look-Dev Review Sheet (PNG/JPG) for Creative Director approval
before coding full Remotion animations.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "out" / "ep4-lookdev-sheet.jpg"

W, H = 540, 960  # 1/2 scale 9:16 hero panels


def load_cover(path: Path, tw: int, th: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    ratio = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * ratio), int(im.height * ratio)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))


def paste_sprite(canvas: Image.Image, sprite_path: Path, cx: int, cy: int, max_w: int) -> None:
    sp = Image.open(sprite_path).convert("RGBA")
    scale = max_w / sp.width
    sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.Resampling.LANCZOS)
    # Soft drop shadow so 2D mascot grounds nicely in 2.5D scene
    shadow = Image.new("RGBA", sp.size, (0, 0, 0, 0))
    alpha = sp.getchannel("A")
    shadow_alpha = alpha.point(lambda a: int(a * 0.42))
    shadow.paste((8, 12, 26, 255), (0, 0), shadow_alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    x = cx - sp.width // 2
    y = cy - sp.height // 2
    canvas.alpha_composite(shadow, (x, y + 10))
    canvas.alpha_composite(sp, (x, y))


def add_label(canvas: Image.Image, title: str, subtitle: str) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([0, 0, W, 62], fill=(9, 14, 28, 220))
    try:
        f_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
        f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
    except OSError:
        f_title = ImageFont.load_default()
        f_sub = ImageFont.load_default()
    draw.text((16, 10), title, fill=(255, 210, 63, 255), font=f_title)
    draw.text((16, 36), subtitle, fill=(220, 232, 255, 255), font=f_sub)
    # Caption safe-zone guide band
    draw.rectangle([28, int(H * 0.72), W - 28, int(H * 0.84)], outline=(74, 222, 128, 160), width=2)


def make_panel_flip() -> Image.Image:
    bg = load_cover(ROOT / "public/assets/backgorunds/environtment.png", W, H)
    # Cool night grade
    bg = ImageEnhance.Brightness(bg).enhance(0.74)
    tint = Image.new("RGBA", (W, H), (22, 55, 115, 72))
    bg = Image.alpha_composite(bg, tint)
    paste_sprite(bg, ROOT / "public/assets/episodes/ep4/poses/ep4_flip_pillow.png", W // 2, int(H * 0.48), 375)
    add_label(bg, "LOOK-DEV 1: SHOT 1 (BALIK BANTAL)", "environtment.png (cool grade) + NEW ep4_flip_pillow.png")
    return bg


def make_panel_thermal() -> Image.Image:
    bg = load_cover(ROOT / "public/assets/episodes/ep4/backgrounds/bg_ep4_thermal_pillow.png", W, H)
    # Subtle expressive reaction head inset in upper-right safe spot
    paste_sprite(bg, ROOT / "public/assets/characters/poses/angry_hot.png", int(W * 0.74), int(H * 0.25), 148)
    add_label(bg, "LOOK-DEV 2: SHOT 3A (THERMAL BANTAL)", "NEW bg_ep4_thermal_pillow.png + ekspresi angry_hot")
    return bg


def make_panel_macro() -> Image.Image:
    bg = load_cover(ROOT / "public/assets/backgorunds/Latar Sains Terapan Diagram Makro Serat Sprei 2.5D.png", W, H)
    # Warm thermal heat-trap glow overlay in center
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    for r, a in [(220, 40), (160, 55), (105, 68), (58, 75)]:
        gd.ellipse([W // 2 - r, int(H * 0.48) - r, W // 2 + r, int(H * 0.48) + r], fill=(239, 68, 68, a))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    bg = Image.alpha_composite(bg, glow)
    paste_sprite(bg, ROOT / "public/assets/characters/poses/shocked.png", int(W * 0.26), int(H * 0.27), 152)
    add_label(bg, "LOOK-DEV 3: SHOT 3B (MAKRO SERAT PANAS)", "Existing Macro Fiber 2.5D + heat trap + shocked")
    return bg


def make_panel_cta() -> Image.Image:
    bg = load_cover(ROOT / "public/assets/backgorunds/Latar Utama Kamar Tidur Kartun 2.5D.png", W, H)
    bg = ImageEnhance.Brightness(bg).enhance(0.84)
    tint = Image.new("RGBA", (W, H), (14, 42, 96, 62))
    bg = Image.alpha_composite(bg, tint)
    paste_sprite(bg, ROOT / "public/assets/episodes/ep4/poses/ep4_happy_wave_pillow.png", W // 2, int(H * 0.47), 330)
    add_label(bg, "LOOK-DEV 4: SHOT 6 (COZY PAYOFF + CTA)", "Kamar 2.5D + NEW ep4_happy_wave_pillow.png")
    return bg


def main() -> None:
    panels = [make_panel_flip(), make_panel_thermal(), make_panel_macro(), make_panel_cta()]
    gap = 18
    sheet = Image.new("RGB", (W * 4 + gap * 5, H + gap * 2), (11, 15, 26))
    for i, p in enumerate(panels):
        sheet.paste(p.convert("RGB"), (gap + i * (W + gap), gap))
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PATH, quality=92)
    print(f"OK Look-Dev Sheet -> {OUT_PATH} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()

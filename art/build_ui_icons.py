"""Regenerate all UI icons, wheel assets, and 9-slice buttons/panels in clean 2D vector style."""
from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"d:\DProjects\Smash-Arena\Smash Arena")
SPRITES = ROOT / "assets" / "sprites"
ART_DIR = Path(r"d:\DProjects\Smash-Arena\art")

OUTLINE = (18, 24, 38, 255)        # #121826
WHITE = (255, 255, 255, 255)
CREAM = (248, 243, 232, 255)
GOLD = (245, 184, 46, 255)         # #F5B82E
GOLD_HI = (255, 230, 118, 255)
GOLD_SH = (214, 142, 24, 255)
COBALT = (45, 112, 246, 255)       # #2D70F6
COBALT_HI = (99, 164, 255, 255)    # #63A4FF
COBALT_SH = (26, 76, 192, 255)
CRIMSON = (246, 58, 45, 255)       # #F63A2D
CRIMSON_HI = (255, 120, 110, 255)  # #FF786E
CRIMSON_SH = (186, 32, 28, 255)
GREEN = (55, 214, 91, 255)         # #37D65B
CYAN = (62, 168, 255, 255)         # #3EA8FF
CYAN_HI = (158, 232, 255, 255)
NAVY_MID = (39, 52, 82, 255)
SLATE_HI = (232, 238, 248, 255)
SLATE_MID = (196, 208, 228, 255)
SLATE_SH = (148, 164, 192, 255)
TRANSPARENT = (0, 0, 0, 0)


def safe_save_png(img: Image.Image, path: Path, quantize_colors: int | None = 256) -> None:
    out = img.convert("RGBA")
    if quantize_colors:
        out = out.quantize(colors=quantize_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    tmp = path.with_suffix(".tmp.png")
    out.save(tmp, format="PNG", optimize=True)
    os.replace(tmp, path)


def render_ss(size: tuple[int, int], fn, scale: int = 4) -> Image.Image:
    w, h = size
    canvas = Image.new("RGBA", (w * scale, h * scale), TRANSPARENT)
    d = ImageDraw.Draw(canvas)
    fn(d, w * scale, h * scale, scale)
    return canvas.resize((w, h), Image.Resampling.LANCZOS)


def rot_pt(x: float, y: float, cx: float, cy: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = x - cx, y - cy
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def rot_poly(pts: list[tuple[float, float]], cx: float, cy: float, deg: float) -> list[tuple[float, float]]:
    return [rot_pt(x, y, cx, cy, deg) for x, y in pts]


def make_battle() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        cx, cy = w / 2, h / 2
        ow = 9 * s

        # Subtle glowing gold star flash behind swords
        star_pts = []
        for i in range(16):
            ang = math.radians(i * 22.5)
            rad = (88 if i % 2 == 0 else 44) * s
            star_pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        d.polygon(star_pts, fill=GOLD_HI, outline=OUTLINE, width=6 * s)

        def draw_sword(deg: float) -> None:
            # Vertical sword template centered at (cx, cy), tip up
            blade = [
                (cx, cy - 98 * s),
                (cx + 16 * s, cy - 68 * s),
                (cx + 14 * s, cy + 36 * s),
                (cx - 14 * s, cy + 36 * s),
                (cx - 16 * s, cy - 68 * s),
            ]
            blade_hi = [
                (cx, cy - 94 * s),
                (cx, cy + 34 * s),
                (cx - 12 * s, cy + 34 * s),
                (cx - 14 * s, cy - 66 * s),
            ]
            # Handle
            grip = [
                (cx - 8 * s, cy + 44 * s),
                (cx + 8 * s, cy + 44 * s),
                (cx + 8 * s, cy + 84 * s),
                (cx - 8 * s, cy + 84 * s),
            ]
            # Crossguard
            guard = [
                (cx - 32 * s, cy + 32 * s),
                (cx + 32 * s, cy + 32 * s),
                (cx + 28 * s, cy + 48 * s),
                (cx - 28 * s, cy + 48 * s),
            ]
            # Outline pass
            d.polygon(rot_poly(blade, cx, cy, deg), fill=SLATE_MID, outline=OUTLINE, width=ow)
            d.polygon(rot_poly(blade_hi, cx, cy, deg), fill=WHITE)
            # Fuller ridge line
            f0 = rot_pt(cx, cy - 64 * s, cx, cy, deg)
            f1 = rot_pt(cx, cy + 28 * s, cx, cy, deg)
            d.line([f0, f1], fill=SLATE_SH, width=4 * s)

            d.polygon(rot_poly(grip, cx, cy, deg), fill=COBALT, outline=OUTLINE, width=ow)
            d.polygon(rot_poly(guard, cx, cy, deg), fill=GOLD, outline=OUTLINE, width=ow)
            # Pommel orb
            px, py = rot_pt(cx, cy + 88 * s, cx, cy, deg)
            pr = 12 * s
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=GOLD, outline=OUTLINE, width=ow)

        draw_sword(-42)
        draw_sword(42)

    return render_ss((256, 256), draw)


def make_chest() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        # Main wood body
        d.rounded_rectangle([24 * s, 94 * s, 232 * s, 224 * s], radius=24 * s, fill=(138, 78, 42, 255), outline=OUTLINE, width=ow)
        # Body bottom shadow
        d.rounded_rectangle([30 * s, 178 * s, 226 * s, 218 * s], radius=14 * s, fill=(104, 56, 28, 255))
        # Wood plank lines
        for py in (142, 180):
            d.line([(32 * s, py * s), (224 * s, py * s)], fill=OUTLINE, width=4 * s)

        # Curved chest lid
        d.rounded_rectangle([20 * s, 44 * s, 236 * s, 122 * s], radius=38 * s, fill=(176, 102, 54, 255), outline=OUTLINE, width=ow)
        # Lid top highlight
        d.rounded_rectangle([40 * s, 54 * s, 216 * s, 74 * s], radius=10 * s, fill=(208, 134, 78, 255))

        # Gold iron straps on left and right
        for sx in (52, 180):
            d.rounded_rectangle([sx * s, 44 * s, (sx + 24) * s, 224 * s], radius=8 * s, fill=GOLD, outline=OUTLINE, width=ow)
            d.rounded_rectangle([(sx + 4) * s, 54 * s, (sx + 12) * s, 104 * s], radius=4 * s, fill=GOLD_HI)

        # Horizontal lid trim lip
        d.rounded_rectangle([20 * s, 98 * s, 236 * s, 122 * s], radius=10 * s, fill=GOLD, outline=OUTLINE, width=ow)
        d.rounded_rectangle([32 * s, 103 * s, 224 * s, 111 * s], radius=4 * s, fill=GOLD_HI)

        # Central shield lock plate
        lock = [(106 * s, 96 * s), (150 * s, 96 * s), (150 * s, 136 * s), (128 * s, 156 * s), (106 * s, 136 * s)]
        d.polygon(lock, fill=GOLD_HI, outline=OUTLINE, width=ow)
        # Gem/keyhole inside lock
        d.ellipse([119 * s, 110 * s, 137 * s, 128 * s], fill=CYAN, outline=OUTLINE, width=4 * s)

    return render_ss((256, 256), draw)


def make_coin() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        # Subtle coin 3D depth rim at bottom
        d.ellipse([22 * s, 30 * s, 234 * s, 240 * s], fill=GOLD_SH, outline=OUTLINE, width=ow)
        # Main front gold circle
        d.ellipse([22 * s, 18 * s, 234 * s, 226 * s], fill=GOLD, outline=OUTLINE, width=ow)
        # Top-left bright cel arc
        d.arc([34 * s, 30 * s, 222 * s, 214 * s], start=195, end=330, fill=GOLD_HI, width=10 * s)
        # Inner stamped ring
        d.ellipse([44 * s, 40 * s, 212 * s, 204 * s], fill=(230, 160, 26, 255), outline=OUTLINE, width=6 * s)
        # Embossed 5-point cartoon star
        cx, cy = 128 * s, 122 * s
        pts = []
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rad = (54 if i % 2 == 0 else 24) * s
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        d.polygon(pts, fill=GOLD_HI, outline=OUTLINE, width=6 * s)

    return render_ss((256, 256), draw)


def make_almaz() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        top = (128 * s, 22 * s)
        ul = (36 * s, 84 * s)
        ur = (220 * s, 84 * s)
        ml = (48 * s, 162 * s)
        mr = (208 * s, 162 * s)
        bot = (128 * s, 234 * s)
        c_top = (128 * s, 72 * s)
        c_mid = (128 * s, 152 * s)

        # Facets
        d.polygon([top, ur, ml, ul], fill=CYAN)
        d.polygon([top, ul, ml, bot, mr, ur], fill=COBALT, outline=OUTLINE, width=ow)
        d.polygon([top, c_top, ul], fill=CYAN_HI)
        d.polygon([top, ur, c_top], fill=CYAN)
        d.polygon([ul, c_top, c_mid, ml], fill=COBALT_HI)
        d.polygon([ur, mr, c_mid, c_top], fill=COBALT)
        d.polygon([ml, c_mid, bot], fill=COBALT_SH)
        d.polygon([mr, bot, c_mid], fill=(22, 60, 156, 255))
        d.polygon([c_top, ur, c_mid], fill=CYAN)
        # Crisp interior facet ink lines
        for a, b in [(ul, c_top), (c_top, ur), (c_top, c_mid), (ml, c_mid), (c_mid, mr), (c_mid, bot), (top, c_top)]:
            d.line([a, b], fill=OUTLINE, width=5 * s)
        # Outer contour crisp
        d.polygon([top, ur, mr, bot, ml, ul], outline=OUTLINE, width=ow)
        # White specular diamond sparkle
        d.ellipse([78 * s, 54 * s, 96 * s, 72 * s], fill=WHITE)

    return render_ss((256, 256), draw)


def make_prestige() -> Image.Image:
    """Golden championship trophy cup with blue gem emblem."""
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        # Left & right handles
        d.arc([28 * s, 44 * s, 108 * s, 134 * s], start=90, end=270, fill=GOLD, width=16 * s)
        d.arc([28 * s, 44 * s, 108 * s, 134 * s], start=90, end=270, fill=OUTLINE, width=6 * s)
        d.arc([148 * s, 44 * s, 228 * s, 134 * s], start=270, end=90, fill=GOLD, width=16 * s)
        d.arc([148 * s, 44 * s, 228 * s, 134 * s], start=270, end=90, fill=OUTLINE, width=6 * s)

        # Clean thick curved handle rings with outlines
        for hx in (56, 200):
            d.ellipse([(hx - 24) * s, 50 * s, (hx + 24) * s, 124 * s], fill=TRANSPARENT, outline=OUTLINE, width=18 * s)
            d.ellipse([(hx - 24) * s, 50 * s, (hx + 24) * s, 124 * s], fill=TRANSPARENT, outline=GOLD, width=8 * s)

        # Pedestal base
        d.rounded_rectangle([72 * s, 194 * s, 184 * s, 228 * s], radius=10 * s, fill=NAVY_MID, outline=OUTLINE, width=ow)
        d.rounded_rectangle([94 * s, 178 * s, 162 * s, 200 * s], radius=8 * s, fill=GOLD_SH, outline=OUTLINE, width=ow)
        # Stem
        d.rectangle([112 * s, 146 * s, 144 * s, 184 * s], fill=GOLD, outline=OUTLINE, width=ow)

        # Trophy chalice bowl
        bowl = [(58 * s, 36 * s), (198 * s, 36 * s), (186 * s, 114 * s), (154 * s, 152 * s), (102 * s, 152 * s), (70 * s, 114 * s)]
        d.polygon(bowl, fill=GOLD, outline=OUTLINE, width=ow)
        # Left highlight stripe on bowl
        d.polygon([(70 * s, 44 * s), (94 * s, 44 * s), (108 * s, 142 * s), (80 * s, 110 * s)], fill=GOLD_HI)
        d.polygon(bowl, outline=OUTLINE, width=ow)
        # Top rim bar
        d.rounded_rectangle([50 * s, 26 * s, 206 * s, 48 * s], radius=10 * s, fill=GOLD_HI, outline=OUTLINE, width=ow)

        # Center star crest
        cx, cy = 128 * s, 94 * s
        pts = []
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rad = (28 if i % 2 == 0 else 13) * s
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        d.polygon(pts, fill=COBALT_HI, outline=OUTLINE, width=5 * s)

    return render_ss((256, 256), draw)


def make_settings() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        cx, cy = 128 * s, 128 * s
        # Smooth 8-tooth cartoon cogwheel silhouette
        n_teeth = 8
        pts = []
        r_out = 104 * s
        r_in = 76 * s
        for i in range(n_teeth):
            base_a = i * (360.0 / n_teeth)
            for off, rad in [(-14, r_in), (-9, r_out), (9, r_out), (14, r_in)]:
                a = math.radians(base_a + off)
                pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=SLATE_MID, outline=OUTLINE, width=ow)
        # Inner body circle highlight
        d.ellipse([cx - 64 * s, cy - 64 * s, cx + 64 * s, cy + 64 * s], fill=SLATE_HI, outline=OUTLINE, width=6 * s)
        # Cobalt mechanical ring
        d.ellipse([cx - 42 * s, cy - 42 * s, cx + 42 * s, cy + 42 * s], fill=COBALT, outline=OUTLINE, width=6 * s)
        # Inner transparent/dark hole
        d.ellipse([cx - 20 * s, cy - 20 * s, cx + 20 * s, cy + 20 * s], fill=NAVY_MID, outline=OUTLINE, width=6 * s)

    return render_ss((256, 256), draw)


def make_store() -> Image.Image:
    """Cute vector market stall / striped red-and-cream shopfront."""
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        # Lower shop stall box
        d.rounded_rectangle([36 * s, 108 * s, 220 * s, 224 * s], radius=16 * s, fill=CREAM, outline=OUTLINE, width=ow)
        # Warm counter base
        d.rounded_rectangle([36 * s, 174 * s, 220 * s, 224 * s], radius=14 * s, fill=GOLD, outline=OUTLINE, width=ow)
        # Coin/gem badge on shopfront
        d.ellipse([104 * s, 126 * s, 152 * s, 174 * s], fill=CYAN, outline=OUTLINE, width=6 * s)
        d.ellipse([114 * s, 134 * s, 128 * s, 148 * s], fill=CYAN_HI)

        # Striped awning roof
        roof = [(24 * s, 72 * s), (232 * s, 72 * s), (212 * s, 32 * s), (44 * s, 32 * s)]
        d.polygon(roof, fill=CRIMSON, outline=OUTLINE, width=ow)
        # 5 scalloped stripes hanging over front edge
        stripe_w = 208 * s / 5.0
        for i in range(5):
            x0 = 24 * s + i * stripe_w
            x1 = x0 + stripe_w
            col = CRIMSON if i % 2 == 0 else CREAM
            rx0 = 44 * s + i * (168 * s / 5.0)
            rx1 = rx0 + (168 * s / 5.0)
            d.polygon([(rx0, 32 * s), (rx1, 32 * s), (x1, 74 * s), (x0, 74 * s)], fill=col, outline=OUTLINE, width=5 * s)
            d.chord([x0, 56 * s, x1, 106 * s], start=0, end=180, fill=col, outline=OUTLINE, width=6 * s)

    return render_ss((256, 256), draw)


def make_cancel() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 9 * s
        cx, cy = w / 2, h / 2
        # Rounded badge backing
        d.rounded_rectangle([18 * s, 18 * s, w - 18 * s, h - 18 * s], radius=52 * s, fill=CRIMSON, outline=OUTLINE, width=ow)
        # Top cel highlight arc
        d.rounded_rectangle([34 * s, 30 * s, w - 34 * s, 72 * s], radius=24 * s, fill=CRIMSON_HI)
        # Bold rounded white X with seamless rounded dark-navy outline caps
        off = 52 * s
        pts_x = [((cx - off, cy - off), (cx + off, cy + off)), ((cx + off, cy - off), (cx - off, cy + off))]
        for p0, p1 in pts_x:
            d.line([p0, p1], fill=OUTLINE, width=38 * s)
            d.ellipse([p0[0] - 19 * s, p0[1] - 19 * s, p0[0] + 19 * s, p0[1] + 19 * s], fill=OUTLINE)
            d.ellipse([p1[0] - 19 * s, p1[1] - 19 * s, p1[0] + 19 * s, p1[1] + 19 * s], fill=OUTLINE)
        for p0, p1 in pts_x:
            d.line([p0, p1], fill=WHITE, width=22 * s)
            d.ellipse([p0[0] - 11 * s, p0[1] - 11 * s, p0[0] + 11 * s, p0[1] + 11 * s], fill=WHITE)
            d.ellipse([p1[0] - 11 * s, p1[1] - 11 * s, p1[0] + 11 * s, p1[1] + 11 * s], fill=WHITE)

    return render_ss((252, 256), draw)


def make_wheel_icon() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 3 * s
        cx, cy = w / 2, h / 2
        r = 28 * s
        cols = [GOLD, COBALT, CRIMSON, GREEN, GOLD, COBALT, CYAN, CRIMSON]
        for i, col in enumerate(cols):
            a0 = -90 + i * 45
            d.pieslice([cx - r, cy - r, cx + r, cy + r], start=a0, end=a0 + 45, fill=col, outline=OUTLINE, width=ow)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=OUTLINE, width=4 * s)
        d.ellipse([cx - 8 * s, cy - 8 * s, cx + 8 * s, cy + 8 * s], fill=WHITE, outline=OUTLINE, width=ow)

    return render_ss((64, 64), draw)


def make_wheel_pointer() -> Image.Image:
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 3 * s
        pts = [(6 * s, 8 * s), (34 * s, 8 * s), (20 * s, 44 * s)]
        d.polygon(pts, fill=GOLD, outline=OUTLINE, width=ow)
        d.ellipse([14 * s, 6 * s, 26 * s, 18 * s], fill=GOLD_HI, outline=OUTLINE, width=2 * s)

    return render_ss((40, 50), draw)


def make_wheel_disk() -> Image.Image:
    """8-wedge fortune wheel matching exact angular alignment of the original wheel_disk."""
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        cx, cy = w / 2, h / 2
        r_outer = 152 * s
        r_inner = 136 * s
        # Outer gold rim
        d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=GOLD, outline=OUTLINE, width=6 * s)

        # Match the original sector palette pattern starting at -90 (12:00 clockwise 45 deg each):
        # 0: -90..-45 (cards dark blue), 1: -45..0 (chest navy), 2: 0..45 (gold), 3: 45..90 (cards blue),
        # 4: 90..135 (gold), 5: 135..180 (gems cyan), 6: 180..225 (cards blue), 7: 225..270 (gold)
        wedges = [
            (COBALT, "cards"),
            (NAVY_MID, "chest"),
            (GOLD, "coin"),
            (COBALT, "cards"),
            (GOLD, "coin"),
            (CYAN, "gem"),
            (COBALT, "cards"),
            (GOLD_HI, "coin"),
        ]
        for i, (bg, kind) in enumerate(wedges):
            a0 = -90 + i * 45
            d.pieslice([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], start=a0, end=a0 + 45, fill=bg, outline=OUTLINE, width=4 * s)

            # Mini vector icon centered in wedge at radius ~88px
            ang = math.radians(a0 + 22.5)
            ix = cx + 88 * s * math.cos(ang)
            iy = cy + 88 * s * math.sin(ang)
            if kind == "coin":
                d.ellipse([ix - 15 * s, iy - 15 * s, ix + 15 * s, iy + 15 * s], fill=GOLD_HI, outline=OUTLINE, width=3 * s)
                d.ellipse([ix - 7 * s, iy - 7 * s, ix + 7 * s, iy + 7 * s], fill=GOLD, outline=OUTLINE, width=2 * s)
            elif kind == "gem":
                d.polygon([(ix, iy - 16 * s), (ix + 15 * s, iy - 3 * s), (ix + 9 * s, iy + 15 * s), (ix - 9 * s, iy + 15 * s), (ix - 15 * s, iy - 3 * s)], fill=CYAN_HI, outline=OUTLINE, width=3 * s)
            elif kind == "cards":
                d.rounded_rectangle([ix - 14 * s, iy - 16 * s, ix + 6 * s, iy + 12 * s], radius=3 * s, fill=WHITE, outline=OUTLINE, width=3 * s)
                d.rounded_rectangle([ix - 4 * s, iy - 12 * s, ix + 16 * s, iy + 16 * s], radius=3 * s, fill=COBALT_HI, outline=OUTLINE, width=3 * s)
            elif kind == "chest":
                d.rounded_rectangle([ix - 17 * s, iy - 13 * s, ix + 17 * s, iy + 14 * s], radius=4 * s, fill=(168, 94, 48, 255), outline=OUTLINE, width=3 * s)
                d.rectangle([ix - 17 * s, iy - 3 * s, ix + 17 * s, iy + 3 * s], fill=GOLD, outline=OUTLINE, width=2 * s)

        # Rim studs (8 brass pins on the gold bezel)
        for i in range(8):
            ang = math.radians(-90 + i * 45)
            sx = cx + 144 * s * math.cos(ang)
            sy = cy + 144 * s * math.sin(ang)
            d.ellipse([sx - 4 * s, sy - 4 * s, sx + 4 * s, sy + 4 * s], fill=WHITE, outline=OUTLINE, width=2 * s)

        # Center hub
        d.ellipse([cx - 34 * s, cy - 34 * s, cx + 34 * s, cy + 34 * s], fill=GOLD, outline=OUTLINE, width=5 * s)
        d.ellipse([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s], fill=GOLD_HI, outline=OUTLINE, width=4 * s)

    return render_ss((320, 320), draw)


def make_slice9_box(size: tuple[int, int], fill: tuple, hi: tuple, sh: tuple, radius: int = 20) -> Image.Image:
    """Create crisp 2D cartoon 9-slice panel/button compatible with slice9=16px."""
    def draw(d: ImageDraw.ImageDraw, w: int, h: int, s: int) -> None:
        ow = 4 * s
        pad = 3 * s
        rad = radius * s
        # Bottom shadow lip
        d.rounded_rectangle([pad, pad + 4 * s, w - pad, h - pad], radius=rad, fill=sh, outline=OUTLINE, width=ow)
        # Main face
        d.rounded_rectangle([pad, pad, w - pad, h - pad - 5 * s], radius=rad, fill=fill, outline=OUTLINE, width=ow)
        # Subtle cel top highlight band (keeps well clear of left/right 16px corners visually)
        d.rounded_rectangle([pad + 14 * s, pad + 6 * s, w - pad - 14 * s, pad + 16 * s], radius=5 * s, fill=hi)

    return render_ss(size, draw)


def main() -> None:
    outputs: dict[str, Image.Image] = {
        "battle.png": make_battle(),
        "chest.png": make_chest(),
        "coin.png": make_coin(),
        "almaz.png": make_almaz(),
        "prestige.png": make_prestige(),
        "settings.png": make_settings(),
        "store.png": make_store(),
        "cancel.png": make_cancel(),
        "wheel_icon.png": make_wheel_icon(),
        "wheel_pointer.png": make_wheel_pointer(),
        "wheel_disk.png": make_wheel_disk(),
        "panel.png": make_slice9_box((124, 119), (247, 243, 235, 255), (255, 255, 255, 255), (222, 213, 198, 255), radius=18),
        "panel2.png": make_slice9_box((128, 128), (238, 228, 210, 255), (252, 247, 238, 255), (206, 192, 170, 255), radius=18),
        "btn_blue.png": make_slice9_box((128, 128), (58, 134, 250, 255), (120, 180, 255, 255), (32, 86, 198, 255), radius=20),
        "btn_orange.png": make_slice9_box((128, 128), (245, 176, 42, 255), (255, 216, 108, 255), (198, 124, 22, 255), radius=20),
        "btn_purple.png": make_slice9_box((128, 128), (138, 92, 246, 255), (178, 146, 255, 255), (96, 56, 194, 255), radius=20),
        "btn_red.png": make_slice9_box((128, 128), (246, 66, 54, 255), (255, 128, 118, 255), (186, 36, 30, 255), radius=20),
        "bottom_btn.png": make_slice9_box((128, 128), (74, 96, 136, 255), (108, 134, 180, 255), (46, 62, 92, 255), radius=18),
    }

    for name, img in outputs.items():
        safe_save_png(img, SPRITES / name, quantize_colors=256)
        print(f"{name:16s} -> {img.size}, {(SPRITES / name).stat().st_size:6d}B")

    # Render combined preview contact sheet
    names = list(outputs.keys())
    cols, cell = 5, 180
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (235, 240, 248, 255))
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        im = Image.open(SPRITES / name).convert("RGBA")
        im.thumbnail((132, 132), Image.Resampling.LANCZOS)
        x = (i % cols) * cell + (cell - im.width) // 2
        y = (i // cols) * cell + (cell - im.height) // 2 - 12
        sheet.alpha_composite(im, (x, y))
        draw.text(((i % cols) * cell + 12, (i // cols) * cell + cell - 24), name, fill=(18, 24, 38, 255))
    sheet.save(ART_DIR / "ui_icons_new.png")
    print("Saved D:\\DProjects\\Smash-Arena\\art\\ui_icons_new.png")


if __name__ == "__main__":
    main()

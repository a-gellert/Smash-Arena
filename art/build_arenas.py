"""Build and vector-restyle arenas 2..5 (Forest, Dungeon, Dragon, Frost Citadel)."""
from __future__ import annotations

from collections import deque
import math
from pathlib import Path
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"d:\DProjects\Smash-Arena\Smash Arena")
SPRITES = ROOT / "assets" / "sprites"
ARTIFACTS = Path(r"C:\Users\User\.gemini\antigravity\brain\1be6a622-e289-44c5-9d25-26bd06d17e9d")
ART_DIR = Path(r"d:\DProjects\Smash-Arena\art")

OUTLINE = (18, 24, 38, 255)   # #121826
SKY = (62, 168, 255, 255)     # #3EA8FF
TRANSPARENT = (0, 0, 0, 0)


def safe_save_png(img: Image.Image, path: Path, quantize_colors: int | None = 256) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out = img.convert("RGBA")
    if quantize_colors:
        out = out.quantize(colors=quantize_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    tmp = path.with_suffix(".tmp.png")
    out.save(tmp, format="PNG", optimize=True)
    os.replace(tmp, path)


def key_generated_arena(src_path: Path) -> Image.Image:
    """Key out #3EA8FF sky from generated arena JPG and add clean #121826 outer rim."""
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im)
    h, w, _ = arr.shape

    is_sky = (arr[:, :, 2].astype(int) - arr[:, :, 0].astype(int) > 52) & (arr[:, :, 2] > 155)
    ext = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_sky[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if is_sky[h - 1, x] and not ext[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_sky[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if is_sky[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and is_sky[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))

    alpha = (~ext).astype(np.uint8) * 255
    alpha_img = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(0.8))
    rgba = Image.fromarray(arr, "RGB").convert("RGBA")
    rgba.putalpha(alpha_img)

    pad_x, pad_top, pad_bot = 20, 12, 12
    out_w, out_h = w + pad_x * 2, h + pad_top + pad_bot
    padded = Image.new("RGBA", (out_w, out_h), TRANSPARENT)
    padded.paste(rgba, (pad_x, pad_top))

    d = ImageDraw.Draw(padded)
    for sx in (pad_x, pad_x + w - 1):
        ys = np.where(~ext[:, 0 if sx == pad_x else w - 1])[0]
        if len(ys) > 0:
            y_start, y_end = int(ys.min()) + pad_top, int(ys.max()) + pad_top
            x_draw = sx - 2 if sx == pad_x else sx + 2
            d.line([(x_draw, y_start), (x_draw, y_end)], fill=OUTLINE, width=5)

    flat_y = pad_top + h - 1
    cliff_xs = np.where(~ext[h - 1, :])[0]
    if len(cliff_xs) > 20:
        cx0 = int(cliff_xs.min()) + pad_x
        cx1 = int(cliff_xs.max()) + pad_x
        d.line([(cx0 + 4, flat_y - 1), (cx1 - 4, flat_y - 1)], fill=OUTLINE, width=5)

    # Ensure exact 808x1400 match with arena_1.png
    if padded.size != (808, 1400):
        padded = padded.resize((808, 1400), Image.Resampling.LANCZOS)
    return padded


def build_region_masks(base_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Identify outline, floor, raised wall stone, and cliff regions on arena_1 (808x1400)."""
    h, w, _ = base_arr.shape
    r, g, b, a = [base_arr[:, :, i].astype(np.float32) for i in range(4)]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    opaque = a > 20
    # Dark ink outline & cliff shadows
    is_dark = opaque & (lum < 72)

    # Outer octagonal rim polygon separating inner arena floor from stone border/cliff
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2.0, 682.0
    # Smooth octagonal inner floor mask matching inner stone bevel of arena_1
    dx = np.abs(xx - cx)
    dy = np.abs(yy - cy)
    # Octagonal inner bevel reaches +-274 horizontally and +-476 vertically, diagonal cut around dx + dy*0.64 < 638
    inner_hard = (dx < 274) & (yy > 205) & (yy < 1160) & ((dx + dy * 0.64) < 638) & opaque
    floor_mask_img = Image.fromarray((inner_hard.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(5.0))
    floor_weight = np.array(floor_mask_img, dtype=np.float32) / 255.0

    # Cliff zone: lower underside below bottom outer rim
    is_cliff = opaque & (yy > 1135) & ((b > r + 8) | (lum < 125)) & (~inner_hard) & (
        (yy > 1255) | (dx > 225)
    )
    return is_dark, floor_weight, opaque & (~is_cliff) & (~is_dark), is_cliff


def tint_regions(
    base: Image.Image,
    floor_target: tuple[int, int, int],
    wall_target: tuple[int, int, int],
    cliff_target: tuple[int, int, int],
    floor_blend: float = 0.72,
    wall_blend: float = 0.78,
    cliff_blend: float = 0.85,
) -> Image.Image:
    """Recolor floor, walls, and cliff while preserving shading, highlights, and #121826 outlines."""
    arr = np.array(base).copy()
    is_dark, floor_w, non_cliff_non_dark, is_cliff = build_region_masks(arr)

    rgb = arr[:, :, :3].astype(np.float32)
    lum = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]) / 255.0

    def tinted_layer(target: tuple[int, int, int], lum_gain: float, lum_bias: float) -> np.ndarray:
        tr, tg, tb = [c / 255.0 for c in target]
        l_mod = np.clip(lum * lum_gain + lum_bias, 0.25, 1.12)
        return np.stack([tr * l_mod, tg * l_mod, tb * l_mod], axis=-1) * 255.0

    wall_rgb = rgb * (1.0 - wall_blend) + tinted_layer(wall_target, 1.18, 0.04) * wall_blend
    floor_rgb = rgb * (1.0 - floor_blend) + tinted_layer(floor_target, 1.08, 0.05) * floor_blend
    cliff_rgb = rgb * (1.0 - cliff_blend) + tinted_layer(cliff_target, 1.15, 0.38) * cliff_blend

    fw = floor_w[:, :, None]
    mixed_main = wall_rgb * (1.0 - fw) + floor_rgb * fw
    rgb[non_cliff_non_dark] = np.clip(mixed_main[non_cliff_non_dark], 0, 255)
    rgb[is_cliff] = np.clip(cliff_rgb[is_cliff], 0, 255)

    # Crisp outline normalization so edges stay clean #121826
    rgb[is_dark] = np.array([18, 24, 38], dtype=np.float32)
    arr[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def draw_ss_layer(w: int, h: int, fn, scale: int = 3) -> Image.Image:
    """Draw vector elements at high resolution and downsample cleanly."""
    canvas = Image.new("RGBA", (w * scale, h * scale), TRANSPARENT)
    d = ImageDraw.Draw(canvas)
    fn(d, scale)
    return canvas.resize((w, h), Image.Resampling.LANCZOS)


def draw_star_polygon(d: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, n: int, rot_deg: float, **kw) -> None:
    pts = []
    for i in range(n * 2):
        ang = math.radians(rot_deg + i * (180.0 / n))
        rad = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, **kw)


def add_dungeon_details(base_tinted: Image.Image) -> Image.Image:
    w, h = base_tinted.size

    def render(d: ImageDraw.ImageDraw, s: int) -> None:
        cx, cy = 404 * s, 682 * s

        # Clear central floor disc gently and paint arcane violet dungeon crypt seal
        d.ellipse([cx - 118 * s, cy - 118 * s, cx + 118 * s, cy + 118 * s], fill=(176, 174, 200, 240))
        d.ellipse([cx - 108 * s, cy - 108 * s, cx + 108 * s, cy + 108 * s], outline=(112, 98, 172, 210), width=6 * s)
        d.ellipse([cx - 86 * s, cy - 86 * s, cx + 86 * s, cy + 86 * s], outline=(112, 98, 172, 190), width=4 * s)
        # Octagram rune lines
        for rot in (0, 45):
            draw_star_polygon(d, cx, cy, 84 * s, 58 * s, 4, rot, outline=(120, 106, 182, 185), width=4 * s)
        # Center shield crest
        shield = [
            (cx - 26 * s, cy - 28 * s),
            (cx + 26 * s, cy - 28 * s),
            (cx + 24 * s, cy + 6 * s),
            (cx, cy + 32 * s),
            (cx - 24 * s, cy + 6 * s),
        ]
        d.polygon(shield, fill=(134, 120, 196, 215), outline=(92, 80, 148, 225), width=4 * s)
        # Keyhole / crypt cross inside shield
        d.ellipse([cx - 7 * s, cy - 14 * s, cx + 7 * s, cy], fill=(176, 174, 200, 235))
        d.polygon([(cx - 4 * s, cy - 3 * s), (cx + 4 * s, cy - 3 * s), (cx + 7 * s, cy + 15 * s), (cx - 7 * s, cy + 15 * s)], fill=(176, 174, 200, 235))

        # Subtle iron floor grates in top/bottom corners of floor (low-contrast so heroes pop)
        for gx, gy in [(215, 290), (593, 290), (215, 1065), (593, 1065)]:
            rx, ry = gx * s, gy * s
            d.rounded_rectangle([rx - 28 * s, ry - 20 * s, rx + 28 * s, ry + 20 * s], radius=6 * s, fill=(122, 124, 148, 150), outline=(88, 90, 114, 180), width=3 * s)
            for bar_x in (-14, 0, 14):
                d.line([(rx + bar_x * s, ry - 16 * s), (rx + bar_x * s, ry + 16 * s)], fill=(76, 78, 100, 175), width=4 * s)

        # Iron corner brackets + purple rune gems on the 4 diagonal walls
        brackets = [(192, 165, -35), (616, 165, 35), (192, 1185, 35), (616, 1185, -35)]
        for bx, by, ang_deg in brackets:
            px, py = bx * s, by * s
            # Steel plate
            d.rounded_rectangle([px - 22 * s, py - 14 * s, px + 22 * s, py + 14 * s], radius=6 * s, fill=(92, 98, 126, 255), outline=OUTLINE, width=4 * s)
            # Rivets
            for rv in (-14, 14):
                d.ellipse([px + (rv - 3) * s, py - 3 * s, px + (rv + 3) * s, py + 3 * s], fill=(160, 168, 198, 255), outline=OUTLINE, width=2 * s)
            # Glowing arcane amethyst stud
            d.ellipse([px - 7 * s, py - 7 * s, px + 7 * s, py + 7 * s], fill=(156, 110, 255, 255), outline=OUTLINE, width=2 * s)

        # 4 glowing wall torches mounted on the side walls (outer rim so play area is clean)
        torches = [(74, 470, 1), (74, 880, 1), (734, 470, -1), (734, 880, -1)]
        for tx, ty, side in torches:
            px, py = tx * s, ty * s
            # Soft warm glow halo behind flame
            d.ellipse([px - 28 * s, py - 28 * s, px + 28 * s, py + 28 * s], fill=(255, 165, 50, 72))
            # Iron sconce bracket
            d.rounded_rectangle([px - 10 * s, py + 4 * s, px + 10 * s, py + 18 * s], radius=4 * s, fill=(75, 80, 102, 255), outline=OUTLINE, width=3 * s)
            # Outer orange flame
            flame_pts = [
                (px, py - 24 * s),
                (px + 13 * s, py - 5 * s),
                (px + 9 * s, py + 8 * s),
                (px - 9 * s, py + 8 * s),
                (px - 13 * s, py - 5 * s),
            ]
            d.polygon(flame_pts, fill=(255, 118, 36, 255), outline=OUTLINE, width=3 * s)
            # Inner bright gold flame
            inner_pts = [
                (px, py - 14 * s),
                (px + 7 * s, py - 2 * s),
                (px + 4 * s, py + 6 * s),
                (px - 4 * s, py + 6 * s),
                (px - 7 * s, py - 2 * s),
            ]
            d.polygon(inner_pts, fill=(255, 214, 72, 255))

    overlay = draw_ss_layer(w, h, render, scale=3)
    return Image.alpha_composite(base_tinted, overlay)


def add_dragon_details(base_tinted: Image.Image) -> Image.Image:
    w, h = base_tinted.size

    def render(d: ImageDraw.ImageDraw, s: int) -> None:
        cx, cy = 404 * s, 682 * s

        # Central etched volcanic dragon crest medallion
        d.ellipse([cx - 118 * s, cy - 118 * s, cx + 118 * s, cy + 118 * s], fill=(208, 184, 160, 240))
        d.ellipse([cx - 108 * s, cy - 108 * s, cx + 108 * s, cy + 108 * s], outline=(168, 92, 62, 210), width=6 * s)
        d.ellipse([cx - 82 * s, cy - 82 * s, cx + 82 * s, cy + 82 * s], outline=(168, 92, 62, 180), width=4 * s)
        draw_star_polygon(d, cx, cy, 94 * s, 54 * s, 6, -90, outline=(182, 98, 60, 185), width=4 * s)
        # Central stylized dragon flame / fang emblem
        crest = [
            (cx, cy - 34 * s),
            (cx + 26 * s, cy - 4 * s),
            (cx + 15 * s, cy + 28 * s),
            (cx, cy + 16 * s),
            (cx - 15 * s, cy + 28 * s),
            (cx - 26 * s, cy - 4 * s),
        ]
        d.polygon(crest, fill=(212, 102, 58, 210), outline=(140, 62, 42, 220), width=4 * s)

        # Subtle lava cracks around outer floor rim (never center, keeps units super readable)
        cracks = [
            [(140, 390), (168, 412), (185, 405)],
            [(668, 395), (636, 416), (620, 408)],
            [(145, 955), (174, 938), (192, 946)],
            [(664, 950), (635, 932), (618, 940)],
        ]
        for pts in cracks:
            spts = [(x * s, y * s) for x, y in pts]
            d.line(spts, fill=(248, 120, 32, 220), width=4 * s, joint="curve")

        # Glowing lava veins carved along the bottom obsidian cliff underside
        cliff_veins = [
            [(145, 1290), (175, 1326), (188, 1368)],
            [(265, 1312), (282, 1348), (275, 1380)],
            [(385, 1318), (402, 1352), (416, 1382)],
            [(528, 1314), (546, 1348), (536, 1380)],
            [(648, 1286), (628, 1322), (614, 1360)],
        ]
        for pts in cliff_veins:
            spts = [(x * s, y * s) for x, y in pts]
            d.line(spts, fill=OUTLINE, width=10 * s, joint="curve")
            d.line(spts, fill=(255, 92, 22, 255), width=6 * s, joint="curve")
            d.line(spts, fill=(255, 218, 88, 255), width=2 * s, joint="curve")

        # 4 Dragon horn corner spikes + glowing ember runes on diagonal walls
        horns = [
            (182, 152, -1, -1),
            (626, 152, 1, -1),
            (182, 1196, -1, 1),
            (626, 1196, 1, 1),
        ]
        for hx, hy, sx_dir, sy_dir in horns:
            px, py = hx * s, hy * s
            # Curved spike / horn base
            horn_poly = [
                (px - 10 * sx_dir * s, py + 12 * sy_dir * s),
                (px + 28 * sx_dir * s, py + 24 * sy_dir * s),
                (px + 8 * sx_dir * s, py - 12 * sy_dir * s),
            ]
            d.polygon(horn_poly, fill=(235, 216, 185, 255), outline=OUTLINE, width=4 * s)
            # Glowing molten rune plate at corner joint
            d.ellipse([px - 12 * s, py - 12 * s, px + 12 * s, py + 12 * s], fill=(255, 108, 32, 255), outline=OUTLINE, width=3 * s)
            d.ellipse([px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s], fill=(255, 224, 96, 255))

        # Mid-side basalt flame braziers
        for bx, by in [(68, 675), (740, 675)]:
            px, py = bx * s, by * s
            d.rounded_rectangle([px - 16 * s, py - 18 * s, px + 16 * s, py + 18 * s], radius=7 * s, fill=(84, 62, 66, 255), outline=OUTLINE, width=4 * s)
            d.ellipse([px - 9 * s, py - 9 * s, px + 9 * s, py + 9 * s], fill=(255, 126, 34, 255), outline=OUTLINE, width=2 * s)
            d.ellipse([px - 4 * s, py - 4 * s, px + 4 * s, py + 4 * s], fill=(255, 226, 104, 255))

    overlay = draw_ss_layer(w, h, render, scale=3)
    return Image.alpha_composite(base_tinted, overlay)


def add_ice_details(base_tinted: Image.Image) -> Image.Image:
    w, h = base_tinted.size

    def render(d: ImageDraw.ImageDraw, s: int) -> None:
        cx, cy = 404 * s, 682 * s

        # Clear central floor disc gently and paint frosted 6-point snowflake seal
        d.ellipse([cx - 118 * s, cy - 118 * s, cx + 118 * s, cy + 118 * s], fill=(214, 236, 248, 242))
        d.ellipse([cx - 108 * s, cy - 108 * s, cx + 108 * s, cy + 108 * s], outline=(102, 174, 218, 215), width=6 * s)
        d.ellipse([cx - 86 * s, cy - 86 * s, cx + 86 * s, cy + 86 * s], outline=(126, 194, 232, 195), width=3 * s)
        for i in range(6):
            ang = math.radians(i * 60 - 90)
            x2 = cx + 80 * s * math.cos(ang)
            y2 = cy + 80 * s * math.sin(ang)
            d.line([(cx, cy), (x2, y2)], fill=(96, 168, 212, 200), width=5 * s)
            # Small snowflake branches
            bx = cx + 52 * s * math.cos(ang)
            by = cy + 52 * s * math.sin(ang)
            for branch_a in (-40, 40):
                ba = ang + math.radians(branch_a)
                d.line([(bx, by), (bx + 20 * s * math.cos(ba), by + 20 * s * math.sin(ba))], fill=(96, 168, 212, 200), width=4 * s)
        d.polygon([(cx, cy - 22 * s), (cx + 19 * s, cy), (cx, cy + 22 * s), (cx - 19 * s, cy)], fill=(144, 214, 246, 225), outline=(84, 152, 198, 220), width=4 * s)

        # Cel-shaded snow drifts hugging top & corner wall caps (strictly inside stone cap contour)
        snow_caps = [
            [(236, 124), (322, 118), (404, 121), (506, 118), (572, 124), (560, 140), (484, 134), (404, 138), (308, 133), (244, 140)],
            [(110, 246), (156, 190), (198, 155), (210, 170), (168, 206), (124, 256)],
            [(698, 246), (652, 190), (610, 155), (598, 170), (640, 206), (684, 256)],
        ]
        for pts in snow_caps:
            spts = [(x * s, y * s) for x, y in pts]
            d.polygon(spts, fill=(246, 251, 255, 250), outline=OUTLINE, width=4 * s)

        # Faceted cyan ice crystal clusters at the 4 diagonal walls
        clusters = [
            (182, 160, -1, -1),
            (626, 160, 1, -1),
            (182, 1190, -1, 1),
            (626, 1190, 1, 1),
        ]
        for kx, ky, sx_dir, sy_dir in clusters:
            px, py = kx * s, ky * s
            # Main shard
            shard1 = [
                (px - 10 * sx_dir * s, py + 8 * sy_dir * s),
                (px + 26 * sx_dir * s, py + 18 * sy_dir * s),
                (px + 4 * sx_dir * s, py - 24 * sy_dir * s),
            ]
            # Secondary shard
            shard2 = [
                (px + 4 * sx_dir * s, py + 14 * sy_dir * s),
                (px + 28 * sx_dir * s, py - 4 * sy_dir * s),
                (px + 12 * sx_dir * s, py - 18 * sy_dir * s),
            ]
            d.polygon(shard2, fill=(76, 206, 248, 255), outline=OUTLINE, width=3 * s)
            d.polygon(shard1, fill=(154, 238, 255, 255), outline=OUTLINE, width=4 * s)

        # Hanging sharp icicles along the bottom sapphire cliff edge (safe above y=1395)
        icicles = [(145, 1315, 28), (225, 1345, 36), (315, 1358, 30), (404, 1362, 34), (492, 1358, 30), (582, 1344, 36), (662, 1312, 28)]
        for ix, iy, ilen in icicles:
            px, py = ix * s, iy * s
            pts = [(px - 11 * s, py - 6 * s), (px + 11 * s, py - 6 * s), (px, py + ilen * s)]
            d.polygon(pts, fill=(138, 224, 252, 255), outline=OUTLINE, width=3 * s)
            # Left bright facet
            fpts = [(px - 8 * s, py - 5 * s), (px, py - 5 * s), (px, py + (ilen - 4) * s)]
            d.polygon(fpts, fill=(214, 246, 255, 255))

    overlay = draw_ss_layer(w, h, render, scale=3)
    return Image.alpha_composite(base_tinted, overlay)


def make_preview(arena_img: Image.Image, out_name: str) -> None:
    sky_bg = Image.new("RGBA", arena_img.size, SKY)
    comp = Image.alpha_composite(sky_bg, arena_img).convert("RGB")
    w, h = arena_img.size
    preview = comp.crop((40, 440, w - 40, 860)).resize((216, 96), Image.Resampling.LANCZOS)
    safe_save_png(preview, SPRITES / out_name, quantize_colors=256)


def main() -> None:
    # 1. Forest Grove from generated image
    forest_matches = sorted(ARTIFACTS.glob("vec_arena_forest_*.jpg"))
    if not forest_matches:
        raise FileNotFoundError("Missing vec_arena_forest_*.jpg")
    arena_forest = key_generated_arena(forest_matches[-1])
    safe_save_png(arena_forest, SPRITES / "arena_forest.png", quantize_colors=256)
    make_preview(arena_forest, "preview_arena_2.png")
    print(f"arena_forest.png -> {arena_forest.size}, {(SPRITES / 'arena_forest.png').stat().st_size}B")

    # Load clean arena_1 base (808x1400) for dungeon, dragon, frost
    base = Image.open(SPRITES / "arena_1.png").convert("RGBA")

    # 2. Dungeon Crypt (Arena 3)
    dungeon_base = tint_regions(
        base,
        floor_target=(186, 184, 212),
        wall_target=(120, 126, 162),
        cliff_target=(68, 74, 112),
        floor_blend=0.76,
        wall_blend=0.82,
        cliff_blend=0.86,
    )
    arena_dungeon = add_dungeon_details(dungeon_base)
    safe_save_png(arena_dungeon, SPRITES / "arena_dungeon.png", quantize_colors=256)
    make_preview(arena_dungeon, "preview_arena_3.png")
    print(f"arena_dungeon.png -> {arena_dungeon.size}, {(SPRITES / 'arena_dungeon.png').stat().st_size}B")

    # 3. Dragon's Lair (Arena 4)
    dragon_base = tint_regions(
        base,
        floor_target=(222, 196, 168),
        wall_target=(126, 86, 90),
        cliff_target=(84, 48, 56),
        floor_blend=0.76,
        wall_blend=0.82,
        cliff_blend=0.88,
    )
    arena_dragon = add_dragon_details(dragon_base)
    safe_save_png(arena_dragon, SPRITES / "arena_dragon.png", quantize_colors=256)
    make_preview(arena_dragon, "preview_arena_4.png")
    print(f"arena_dragon.png -> {arena_dragon.size}, {(SPRITES / 'arena_dragon.png').stat().st_size}B")

    # 4. Frost Citadel (Arena 5 - NEW!)
    ice_base = tint_regions(
        base,
        floor_target=(204, 232, 248),
        wall_target=(126, 188, 232),
        cliff_target=(62, 118, 178),
        floor_blend=0.82,
        wall_blend=0.84,
        cliff_blend=0.86,
    )
    arena_ice = add_ice_details(ice_base)
    safe_save_png(arena_ice, SPRITES / "arena_ice.png", quantize_colors=256)
    make_preview(arena_ice, "preview_arena_5.png")
    print(f"arena_ice.png -> {arena_ice.size}, {(SPRITES / 'arena_ice.png').stat().st_size}B")

    # 5. Contact sheet of all 5 arenas + previews
    names = ["arena_1.png", "arena_forest.png", "arena_dungeon.png", "arena_dragon.png", "arena_ice.png"]
    thumb_w, thumb_h = 260, 450
    sheet = Image.new("RGBA", (thumb_w * 5, thumb_h + 120), (42, 52, 72, 255))
    draw = ImageDraw.Draw(sheet)
    for i, fname in enumerate(names):
        im = Image.open(SPRITES / fname).convert("RGBA")
        bg = Image.new("RGBA", im.size, SKY)
        comp = Image.alpha_composite(bg, im).resize((thumb_w - 16, thumb_h - 16), Image.Resampling.LANCZOS)
        sheet.paste(comp, (i * thumb_w + 8, 8))
        pv = Image.open(SPRITES / f"preview_arena_{i+1}.png").convert("RGBA")
        sheet.paste(pv, (i * thumb_w + (thumb_w - pv.width) // 2, thumb_h + 6))
        draw.text((i * thumb_w + 14, thumb_h + 104), fname, fill=(240, 246, 255, 255))
    sheet.save(ART_DIR / "arenas_preview.png")
    print("Saved D:\\DProjects\\Smash-Arena\\art\\arenas_preview.png")


if __name__ == "__main__":
    main()

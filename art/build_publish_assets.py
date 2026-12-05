"""Generate publishing promotional assets (800x800, 1920x1080, 1080x1920) in exact 2D vector style."""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"d:\DProjects\Smash-Arena\Smash Arena")
SPRITES = ROOT / "assets" / "sprites"
UNITS = SPRITES / "units"
PUBLISH = Path(r"d:\DProjects\Smash-Arena\publish")
ART_DIR = Path(r"d:\DProjects\Smash-Arena\art")

OUTLINE = (18, 24, 38, 255)        # #121826
SKY_TOP = (34, 146, 245)           # #2292F5
SKY_BOT = (108, 202, 255)          # #6CCAFF
GOLD = (245, 184, 46, 255)         # #F5B82E
GOLD_HI = (255, 234, 132, 255)
GOLD_SH = (204, 130, 18, 255)
GREEN = (55, 214, 91, 255)         # #37D65B
RED = (255, 71, 87, 255)           # #FF4757
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

# Exact eye offsets from entities/unit/unit.script scaled to 256px portrait space
PORTRAIT_SCALE = 256.0 / 47.36
EYE_MAP = {
    "paladin":   (5.13 * PORTRAIT_SCALE, 2.81 * PORTRAIT_SCALE, True),
    "berserker": (5.58 * PORTRAIT_SCALE, 3.89 * PORTRAIT_SCALE, True),
    "tank":      (4.62 * PORTRAIT_SCALE, 2.40 * PORTRAIT_SCALE, False),
    "reaper":    (4.40 * PORTRAIT_SCALE, 2.60 * PORTRAIT_SCALE, False),
    "ice_mage":  (4.10 * PORTRAIT_SCALE, 2.40 * PORTRAIT_SCALE, False),
    "bomber":    (6.16 * PORTRAIT_SCALE, 1.59 * PORTRAIT_SCALE, True),
    "monk":      (4.70 * PORTRAIT_SCALE, 6.41 * PORTRAIT_SCALE, True),
    "vampire":   (5.22 * PORTRAIT_SCALE, 3.61 * PORTRAIT_SCALE, True),
    "golem":     (4.80 * PORTRAIT_SCALE, 2.40 * PORTRAIT_SCALE, False),
    "wraith":    (4.10 * PORTRAIT_SCALE, 2.20 * PORTRAIT_SCALE, False),
}


import time

def safe_save_png(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.png")
    img.convert("RGBA").save(tmp, format="PNG", optimize=True)
    for attempt in range(8):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.25)
    os.replace(tmp, path)


def make_sky_sunburst(w: int, h: int, burst_cx: float, burst_cy: float, rays: int = 16) -> Image.Image:
    """Create vibrant cartoon sky gradient with subtle comic radial rays."""
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    r = (SKY_TOP[0] * (1 - t) + SKY_BOT[0] * t)
    g = (SKY_TOP[1] * (1 - t) + SKY_BOT[1] * t)
    b = (SKY_TOP[2] * (1 - t) + SKY_BOT[2] * t)
    grad = np.broadcast_to(np.stack([r, g, b], axis=-1), (h, w, 3)).astype(np.uint8)
    base = Image.fromarray(grad, "RGB").convert("RGBA")

    # Radial rays overlay
    yy, xx = np.mgrid[0:h, 0:w]
    ang = np.arctan2(yy - burst_cy, xx - burst_cx)
    sector = np.floor((ang + math.pi) / (2 * math.pi / (rays * 2))) % 2
    dist = np.hypot(xx - burst_cx, yy - burst_cy)
    fade = np.clip(1.0 - dist / (max(w, h) * 0.85), 0.0, 1.0)
    alpha = (sector * 36.0 * (0.35 + 0.65 * fade)).astype(np.uint8)
    ray_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    ray_rgba[:, :, :3] = 255
    ray_rgba[:, :, 3] = alpha
    return Image.alpha_composite(base, Image.fromarray(ray_rgba, "RGBA"))


def draw_vector_cloud(canvas: Image.Image, cx: float, cy: float, scale: float = 1.0, alpha: int = 245) -> None:
    """Draw a clean 2D vector cel-shaded cloud."""
    cw = int(340 * scale)
    ch = int(170 * scale)
    s = 2
    tmp = Image.new("RGBA", (cw * s, ch * s), TRANSPARENT)
    d = ImageDraw.Draw(tmp)
    ox, oy = cw * s / 2, ch * s * 0.62

    puffs = [
        (-86, -6, 46),
        (-36, -34, 58),
        (30, -40, 62),
        (88, -10, 48),
    ]
    # Base flat pill + puff circles silhouette outline
    ow = int(6 * scale * s)
    # Shadow rim + outline pass
    d.rounded_rectangle([ox - 128 * scale * s, oy - 36 * scale * s, ox + 128 * scale * s, oy + 42 * scale * s],
                        radius=int(39 * scale * s), fill=OUTLINE)
    for px, py, pr in puffs:
        d.ellipse([ox + (px - pr) * scale * s - ow, oy + (py - pr) * scale * s - ow,
                   ox + (px + pr) * scale * s + ow, oy + (py + pr) * scale * s + ow], fill=OUTLINE)

    # Lower cel-shadow fill (#CBE7FF)
    shadow_col = (205, 234, 255, alpha)
    white_col = (255, 255, 255, alpha)
    d.rounded_rectangle([ox - 128 * scale * s + ow, oy - 36 * scale * s + ow,
                         ox + 128 * scale * s - ow, oy + 42 * scale * s - ow],
                        radius=int(34 * scale * s), fill=shadow_col)
    for px, py, pr in puffs:
        d.ellipse([ox + (px - pr) * scale * s, oy + (py - pr) * scale * s,
                   ox + (px + pr) * scale * s, oy + (py + pr) * scale * s], fill=shadow_col)

    # Bright white upper body clipped slightly up
    d.rounded_rectangle([ox - 120 * scale * s, oy - 34 * scale * s,
                         ox + 120 * scale * s, oy + 24 * scale * s],
                        radius=int(28 * scale * s), fill=white_col)
    for px, py, pr in puffs:
        d.ellipse([ox + (px - pr * 0.92) * scale * s, oy + (py - pr * 0.96) * scale * s,
                   ox + (px + pr * 0.92) * scale * s, oy + (py + pr * 0.72) * scale * s], fill=white_col)

    cloud_img = tmp.resize((cw, ch), Image.Resampling.LANCZOS)
    canvas.alpha_composite(cloud_img, (int(cx - cw / 2), int(cy - ch / 2)))


def load_assets() -> dict[str, Image.Image]:
    assets = {
        "arena_1": Image.open(SPRITES / "arena_1.png").convert("RGBA"),
        "arena_forest": Image.open(SPRITES / "arena_forest.png").convert("RGBA"),
        "arena_dragon": Image.open(SPRITES / "arena_dragon.png").convert("RGBA"),
        "arena_ice": Image.open(SPRITES / "arena_ice.png").convert("RGBA"),
        "blue_platform": Image.open(SPRITES / "blue_platform.png").convert("RGBA"),
        "red_platform": Image.open(SPRITES / "red_platform.png").convert("RGBA"),
        "contact_shadow": Image.open(SPRITES / "contact_shadow.png").convert("RGBA"),
        "eye_pupil": Image.open(SPRITES / "eye_pupil.png").convert("RGBA"),
        "eye_hit_x": Image.open(SPRITES / "eye_hit_x.png").convert("RGBA"),
        "aim_dot": Image.open(SPRITES / "aim_dot.png").convert("RGBA"),
        "aim_arrow": Image.open(SPRITES / "aim_arrow.png").convert("RGBA"),
        "spark": Image.open(SPRITES / "spark.png").convert("RGBA"),
        "battle": Image.open(SPRITES / "battle.png").convert("RGBA"),
        "hud_active_bg": Image.open(SPRITES / "hud_active_bg.png").convert("RGBA"),
    }
    for name in EYE_MAP:
        assets[f"unit_{name}"] = Image.open(UNITS / f"{name}.png").convert("RGBA")
    return assets


def draw_hp_arc_image(size: int, hp_ratio: float, is_player: bool) -> Image.Image:
    """Render crisp curved cartoon HP arc tight above hero chip."""
    s = 2
    w = int(size * 1.12)
    h = int(size * 0.30)
    canvas = Image.new("RGBA", (w * s, h * s), TRANSPARENT)
    d = ImageDraw.Draw(canvas)

    cx = (w * s) / 2.0
    cy = (size * 0.52) * s
    r = (size * 0.50) * s
    thick = max(6, int(size * 0.066)) * s
    ow = max(3, int(size * 0.028)) * s

    bbox = [cx - r, cy - r, cx + r, cy + r]
    start_ang = 226
    end_ang = 314

    d.arc([cx - r - ow, cy - r - ow, cx + r + ow, cy + r + ow], start=start_ang - 2, end=end_ang + 2, fill=OUTLINE, width=thick + ow * 2)
    d.arc(bbox, start=start_ang, end=end_ang, fill=(28, 36, 54, 235), width=thick)

    fill_col = GREEN if is_player else RED
    fill_end = start_ang + (end_ang - start_ang) * max(0.08, min(1.0, hp_ratio))
    d.arc(bbox, start=start_ang, end=fill_end, fill=fill_col, width=max(4, thick - ow))

    return canvas.resize((w, h), Image.Resampling.LANCZOS)


def compose_hero_chip(
    assets: dict[str, Image.Image],
    hero_name: str,
    team: str,
    diameter: int,
    aim_dir: tuple[float, float] = (0.0, 0.0),
    active_glow: bool = False,
    hit_x: bool = False,
    hp_ratio: float | None = 1.0,
    tilt_deg: float = 0.0,
) -> tuple[Image.Image, tuple[int, int]]:
    """Build a crisp hero chip sprite centered on a generous canvas and return (img, center_xy)."""
    pad = int(diameter * 0.42)
    cw = diameter + pad * 2
    ch = diameter + pad * 2
    cx, cy = cw // 2, ch // 2

    chip = Image.new("RGBA", (cw, ch), TRANSPARENT)

    # 1. Contact shadow (drawn upright before chip body)
    sh = assets["contact_shadow"].resize((int(diameter * 1.06), int(diameter * 0.34)), Image.Resampling.LANCZOS)
    chip.alpha_composite(sh, (cx - sh.width // 2, cy + int(diameter * 0.34)))

    # Assemble rotatable body
    body = Image.new("RGBA", (cw, ch), TRANSPARENT)

    # 2. Optional golden active halo
    if active_glow:
        glow = Image.new("RGBA", (cw, ch), TRANSPARENT)
        gd = ImageDraw.Draw(glow)
        gr = int(diameter * 0.56)
        gd.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=(245, 184, 46, 135))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=max(3, diameter * 0.05)))
        body = Image.alpha_composite(body, glow)
        # Sharp inner gold ring
        rd = ImageDraw.Draw(body)
        rr = int(diameter * 0.525)
        rd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=GOLD, outline=OUTLINE, width=max(2, int(diameter * 0.025)))

    # 3. Platform ring
    plat_key = "blue_platform" if team == "blue" else "red_platform"
    plat = assets[plat_key].resize((diameter, diameter), Image.Resampling.LANCZOS)
    body.alpha_composite(plat, (cx - diameter // 2, cy - diameter // 2))

    # 4. Hero portrait (exact ratio: 0.185*256 / 0.5*128 = 0.74)
    port_sz = int(diameter * 0.74)
    portrait = assets[f"unit_{hero_name}"].resize((port_sz, port_sz), Image.Resampling.LANCZOS)
    body.alpha_composite(portrait, (cx - port_sz // 2, cy - port_sz // 2))

    # 5. Live pupils or X X hit emotion
    dx_256, dy_256, has_pupil = EYE_MAP[hero_name]
    eye_dx = dx_256 * (port_sz / 256.0)
    eye_dy = dy_256 * (port_sz / 256.0)  # +dy in unit.script is upward = -y in PIL
    lx = cx - eye_dx
    rx = cx + eye_dx
    ey = cy - eye_dy

    if hit_x:
        hx_sz = max(12, int(port_sz * 0.145))
        hx_img = assets["eye_hit_x"].resize((hx_sz, hx_sz), Image.Resampling.LANCZOS)
        body.alpha_composite(hx_img, (int(lx - hx_sz / 2), int(ey - hx_sz / 2)))
        body.alpha_composite(hx_img, (int(rx - hx_sz / 2), int(ey - hx_sz / 2)))
    elif has_pupil:
        p_sz = max(7, int(port_sz * 0.068))
        p_img = assets["eye_pupil"].resize((p_sz, p_sz), Image.Resampling.LANCZOS)
        mag = math.hypot(aim_dir[0], aim_dir[1])
        ux, uy = (aim_dir[0] / mag, aim_dir[1] / mag) if mag > 0.001 else (0.0, 0.0)
        shift = port_sz * 0.024
        body.alpha_composite(p_img, (int(lx + ux * shift - p_sz / 2), int(ey + uy * shift - p_sz / 2)))
        body.alpha_composite(p_img, (int(rx + ux * shift - p_sz / 2), int(ey + uy * shift - p_sz / 2)))

    if abs(tilt_deg) > 0.1:
        body = body.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, center=(cx, cy))

    chip = Image.alpha_composite(chip, body)

    # 6. Upright curved HP arc above chip
    if hp_ratio is not None:
        arc = draw_hp_arc_image(diameter, hp_ratio, team == "blue")
        chip.alpha_composite(arc, (cx - arc.width // 2, cy - int(diameter * 0.62)))

    return chip, (cx, cy)


def paste_centered(canvas: Image.Image, overlay: Image.Image, center: tuple[int, int], dest_x: float, dest_y: float) -> None:
    canvas.alpha_composite(overlay, (int(dest_x - center[0]), int(dest_y - center[1])))


def draw_impact_burst(canvas: Image.Image, cx: float, cy: float, radius: float, sparks: Image.Image) -> None:
    """Draw jagged comic collision starburst + shockwave ring + radial sparks."""
    s = 2
    sz = int(radius * 3.0)
    tmp = Image.new("RGBA", (sz * s, sz * s), TRANSPARENT)
    d = ImageDraw.Draw(tmp)
    mid = sz * s / 2.0

    # Faint shockwave ring
    sr = radius * 1.18 * s
    d.ellipse([mid - sr, mid - sr, mid + sr, mid + sr], outline=(255, 245, 190, 175), width=max(3, int(radius * 0.07)) * s)

    # Outer golden jagged 10-pt star with dark outline
    pts_out = []
    pts_in = []
    n = 10
    for i in range(n * 2):
        ang = math.radians(i * (180.0 / n) - 18)
        ro = radius * (1.05 if i % 2 == 0 else 0.48) * s
        ri = radius * (0.72 if i % 2 == 0 else 0.34) * s
        if i % 2 == 0 and i % 4 == 0:
            ro *= 1.15
        pts_out.append((mid + ro * math.cos(ang), mid + ro * math.sin(ang)))
        pts_in.append((mid + ri * math.cos(ang), mid + ri * math.sin(ang)))

    ow = max(4, int(radius * 0.075)) * s
    d.polygon(pts_out, fill=GOLD, outline=OUTLINE, width=ow)
    d.polygon(pts_in, fill=(255, 248, 204, 255))

    burst_img = tmp.resize((sz, sz), Image.Resampling.LANCZOS)
    canvas.alpha_composite(burst_img, (int(cx - sz / 2), int(cy - sz / 2)))

    # Radial sparks around burst
    rng_angles = [18, 54, 118, 152, 205, 248, 295, 336]
    for idx, deg in enumerate(rng_angles):
        dist = radius * (0.95 + 0.32 * (idx % 2))
        sx = cx + dist * math.cos(math.radians(deg))
        sy = cy + dist * math.sin(math.radians(deg))
        sp_sz = int(radius * (0.28 if idx % 2 == 0 else 0.20))
        sp = sparks.resize((sp_sz, sp_sz), Image.Resampling.LANCZOS).rotate(-deg, expand=True)
        canvas.alpha_composite(sp, (int(sx - sp.width / 2), int(sy - sp.height / 2)))


def draw_trajectory(canvas: Image.Image, pts: list[tuple[float, float]], dot_img: Image.Image, arrow_img: Image.Image, dot_size: int) -> None:
    """Draw crisp dotted gold #F5B82E trajectory polyline ending with aim_arrow."""
    spacing = dot_size * 1.45
    acc = 0.0
    for seg_i in range(len(pts) - 1):
        x0, y0 = pts[seg_i]
        x1, y1 = pts[seg_i + 1]
        dx, dy = x1 - x0, y1 - y0
        seg_len = math.hypot(dx, dy)
        if seg_len < 1:
            continue
        ux, uy = dx / seg_len, dy / seg_len
        t = spacing * 0.5
        while t < seg_len - spacing * 0.6:
            px, py = x0 + ux * t, y0 + uy * t
            dot = dot_img.resize((dot_size, dot_size), Image.Resampling.LANCZOS)
            canvas.alpha_composite(dot, (int(px - dot_size / 2), int(py - dot_size / 2)))
            t += spacing

    # Final arrow pointing along last segment
    lx0, ly0 = pts[-2]
    lx1, ly1 = pts[-1]
    ang_deg = math.degrees(math.atan2(-(ly1 - ly0), lx1 - lx0)) - 90.0  # aim_arrow points up (+y) by default
    arr_sz = int(dot_size * 2.55)
    arr = arrow_img.resize((arr_sz, arr_sz), Image.Resampling.LANCZOS).rotate(ang_deg, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(arr, (int(lx1 - arr.width / 2), int(ly1 - arr.height / 2)))


def draw_logo(canvas: Image.Image, cx: float, cy: float, width_target: float, swords_img: Image.Image) -> None:
    """Draw bold 2D cartoon vector 'SMASH ARENA' logo badge with crossed swords crest."""
    s = 2
    font_path = r"C:\Windows\Fonts\impact.ttf"
    if not Path(font_path).exists():
        font_path = r"C:\Windows\Fonts\arialbd.ttf"

    font_top = ImageFont.truetype(font_path, int(width_target * 0.23 * s))
    font_bot = ImageFont.truetype(font_path, int(width_target * 0.145 * s))

    box_w = int(width_target * 1.25)
    box_h = int(width_target * 0.65)
    tmp = Image.new("RGBA", (box_w * s, box_h * s), TRANSPARENT)
    d = ImageDraw.Draw(tmp)
    tx = box_w * s / 2.0
    ty1 = box_h * s * 0.42
    ty2 = box_h * s * 0.76

    # Crossed swords emblem behind top center of logo
    sw_sz = int(width_target * 0.34)
    sw = swords_img.resize((sw_sz, sw_sz), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sw, (int(cx - sw_sz / 2), int(cy - box_h * 0.56)))

    def draw_extruded_text(txt: str, y_pos: float, fnt: ImageFont.FreeTypeFont, top_col: tuple, bot_col: tuple, stroke_w: int, depth: int) -> None:
        # Extruded dark-navy 3D drop block
        for dz in range(depth, 0, -2):
            d.text((tx, y_pos + dz), txt, font=fnt, fill=OUTLINE, anchor="mm", stroke_width=stroke_w, stroke_fill=OUTLINE)
        # Main bold stroke
        d.text((tx, y_pos), txt, font=fnt, fill=bot_col, anchor="mm", stroke_width=stroke_w, stroke_fill=OUTLINE)
        # Bright upper fill (offset slightly up via clipping strip or double draw)
        # Render clean bright fill inside dark stroke
        d.text((tx, y_pos - max(2, depth // 5)), txt, font=fnt, fill=top_col, anchor="mm")

    draw_extruded_text("SMASH", ty1, font_top, GOLD_HI, GOLD, stroke_w=int(width_target * 0.024 * s), depth=int(width_target * 0.022 * s))
    draw_extruded_text("ARENA", ty2, font_bot, WHITE, (195, 224, 255, 255), stroke_w=int(width_target * 0.018 * s), depth=int(width_target * 0.016 * s))

    logo_img = tmp.resize((box_w, box_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo_img, (int(cx - box_w / 2), int(cy - box_h / 2)))


def build_cover_800(assets: dict[str, Image.Image]) -> Image.Image:
    """800x800 Square Store Cover / Icon (close-up readable hero clash, zero text clutter)."""
    w, h = 800, 800
    canvas = make_sky_sunburst(w, h, 430, 360, rays=14)

    # Crisp cartoon clouds in upper sky
    draw_vector_cloud(canvas, 130, 128, scale=0.82)
    draw_vector_cloud(canvas, 685, 112, scale=0.72)

    # Zoomed octagonal arena filling lower 65% smoothly
    arena = assets["arena_1"]
    crop = arena.crop((0, 95, arena.width, 960))
    scale_f = 840.0 / crop.width
    arena_r = crop.resize((int(crop.width * scale_f), int(crop.height * scale_f)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(arena_r, (int((w - arena_r.width) / 2), 235))

    # Supporting fighters cleanly spaced away from HP bars
    reaper, r_c = compose_hero_chip(assets, "reaper", "red", diameter=148, hp_ratio=0.82, tilt_deg=-7)
    paste_centered(canvas, reaper, r_c, 180, 238)

    paladin, p_c = compose_hero_chip(assets, "paladin", "blue", diameter=166, aim_dir=(0.7, -0.7), hp_ratio=0.95, tilt_deg=6)
    paste_centered(canvas, paladin, p_c, 625, 625)

    # Golden dotted ricochet slingshot path from Berserker bouncing off left wall to Vampire
    traj_pts = [
        (255, 555),
        (92, 410),
        (428, 342),
    ]
    draw_trajectory(canvas, traj_pts, assets["aim_dot"], assets["aim_arrow"], dot_size=22)

    # Foreground Hero 1: Blue Berserker charging up bottom-left
    berserker, b_c = compose_hero_chip(
        assets, "berserker", "blue", diameter=274,
        aim_dir=(-0.7, -0.7), active_glow=True, hp_ratio=1.0, tilt_deg=8,
    )
    paste_centered(canvas, berserker, b_c, 255, 555)

    # Foreground Enemy: Red Vampire taking direct hit top-right (stunned X X eyes!)
    vampire, v_c = compose_hero_chip(
        assets, "vampire", "red", diameter=258,
        hit_x=True, hp_ratio=0.42, tilt_deg=-13,
    )
    paste_centered(canvas, vampire, v_c, 565, 290)

    # Comic impact starburst cleanly layered at the rim-to-rim collision seam
    draw_impact_burst(canvas, 422, 346, radius=74, sparks=assets["spark"])

    return canvas


def build_promo_1920x1080(assets: dict[str, Image.Image]) -> Image.Image:
    """1920x1080 Landscape Promotional Key Art Banner."""
    w, h = 1920, 1080
    canvas = make_sky_sunburst(w, h, 960, 560, rays=20)

    # Symmetrical distant floating islands (Forest left, Frost right)
    for key, dx, dy, sc in [("arena_forest", 200, 620, 0.45), ("arena_ice", 1720, 620, 0.45)]:
        isl = assets[key]
        iw, ih = int(isl.width * sc), int(isl.height * sc)
        isl_s = isl.resize((iw, ih), Image.Resampling.LANCZOS)
        arr = np.array(isl_s, dtype=np.float32)
        sky_rgb = np.array([76, 178, 255], dtype=np.float32)
        arr[:, :, :3] = arr[:, :, :3] * 0.76 + sky_rgb * 0.24
        isl_hazed = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        canvas.alpha_composite(isl_hazed, (int(dx - iw / 2), int(dy - ih / 2)))

    # Crisp cartoon clouds across sky
    draw_vector_cloud(canvas, 240, 165, scale=1.22)
    draw_vector_cloud(canvas, 1680, 175, scale=1.18)
    draw_vector_cloud(canvas, 490, 245, scale=0.80, alpha=215)
    draw_vector_cloud(canvas, 1430, 245, scale=0.84, alpha=215)

    # Wide floating battle arena stage centered at bottom-middle
    arena_crop = assets["arena_1"].crop((0, 75, 808, 1390))
    aw = 1260
    ah = int(arena_crop.height * 1.05)
    arena_main = arena_crop.resize((aw, ah), Image.Resampling.LANCZOS)
    canvas.alpha_composite(arena_main, (int((w - aw) / 2), 268))

    # Back-row teams tucked cleanly INSIDE the octagonal arena floor
    ice_mage, im_c = compose_hero_chip(assets, "ice_mage", "blue", diameter=186, hp_ratio=0.92, tilt_deg=5)
    paste_centered(canvas, ice_mage, im_c, 535, 530)

    golem, g_c = compose_hero_chip(assets, "golem", "blue", diameter=192, hp_ratio=0.88, tilt_deg=4)
    paste_centered(canvas, golem, g_c, 530, 885)

    wraith, wr_c = compose_hero_chip(assets, "wraith", "red", diameter=186, hp_ratio=0.95, tilt_deg=-5)
    paste_centered(canvas, wraith, wr_c, 1385, 530)

    tank, tk_c = compose_hero_chip(assets, "tank", "red", diameter=192, hp_ratio=0.76, tilt_deg=-4)
    paste_centered(canvas, tank, tk_c, 1390, 885)

    # Clean unobstructed golden ricochet trajectory bouncing off bottom stone area up to Vampire
    traj_pts = [
        (740, 805),
        (915, 1025),
        (1030, 645),
    ]
    draw_trajectory(canvas, traj_pts, assets["aim_dot"], assets["aim_arrow"], dot_size=22)

    # Front Blue Duo
    paladin, pl_c = compose_hero_chip(assets, "paladin", "blue", diameter=242, aim_dir=(0.9, 0.2), hp_ratio=1.0, tilt_deg=5)
    paste_centered(canvas, paladin, pl_c, 775, 510)

    berserker, bz_c = compose_hero_chip(assets, "berserker", "blue", diameter=280, aim_dir=(0.55, 0.82), active_glow=True, hp_ratio=1.0, tilt_deg=8)
    paste_centered(canvas, berserker, bz_c, 740, 805)

    # Front Red Duo
    reaper, rp_c = compose_hero_chip(assets, "reaper", "red", diameter=242, hp_ratio=0.84, tilt_deg=-5)
    paste_centered(canvas, reaper, rp_c, 1175, 875)

    vampire, vp_c = compose_hero_chip(assets, "vampire", "red", diameter=275, hit_x=True, hp_ratio=0.38, tilt_deg=-13)
    paste_centered(canvas, vampire, vp_c, 1180, 580)

    # Center collision burst right at arrow contact point on Vampire's left rim
    draw_impact_burst(canvas, 1020, 625, radius=82, sparks=assets["spark"])

    # Bold "SMASH ARENA" Vector Logo in top-center sky
    draw_logo(canvas, 960, 198, width_target=580, swords_img=assets["battle"])

    return canvas


def build_promo_1080x1920(assets: dict[str, Image.Image]) -> Image.Image:
    """1080x1920 Portrait Promotional Key Art Banner."""
    w, h = 1080, 1920
    canvas = make_sky_sunburst(w, h, 540, 880, rays=18)

    # Crisp cartoon clouds in sky around logo & island
    draw_vector_cloud(canvas, 180, 185, scale=1.05)
    draw_vector_cloud(canvas, 900, 215, scale=1.0)
    draw_vector_cloud(canvas, 130, 1660, scale=0.95, alpha=220)
    draw_vector_cloud(canvas, 935, 1690, scale=0.92, alpha=220)

    # Full octagonal floating island centered cleanly below the logo
    arena = assets["arena_1"]
    aw = 940
    ah = int(arena.height * (aw / arena.width))
    arena_r = arena.resize((aw, ah), Image.Resampling.LANCZOS)
    canvas.alpha_composite(arena_r, (int((w - aw) / 2), 340))

    # Top Enemy Squad (Red)
    wraith_r, wr_c = compose_hero_chip(assets, "wraith", "red", diameter=184, hp_ratio=0.92, tilt_deg=-5)
    paste_centered(canvas, wraith_r, wr_c, 330, 620)

    tank_r, tk_c = compose_hero_chip(assets, "tank", "red", diameter=188, hp_ratio=0.84, tilt_deg=4)
    paste_centered(canvas, tank_r, tk_c, 745, 620)

    reaper_r, rp_c = compose_hero_chip(assets, "reaper", "red", diameter=192, hp_ratio=0.70, tilt_deg=7)
    paste_centered(canvas, reaper_r, rp_c, 740, 915)

    # Golden dotted ricochet slingshot path from Berserker off left wall into Vampire
    traj_pts = [
        (370, 1315),
        (168, 1085),
        (455, 865),
    ]
    draw_trajectory(canvas, traj_pts, assets["aim_dot"], assets["aim_arrow"], dot_size=24)

    # Struck Red Vampire (with stunned X X eyes)
    vampire, vp_c = compose_hero_chip(assets, "vampire", "red", diameter=238, hit_x=True, hp_ratio=0.40, tilt_deg=-12)
    paste_centered(canvas, vampire, vp_c, 555, 825)

    # Comic impact explosion right at contact seam
    draw_impact_burst(canvas, 442, 868, radius=80, sparks=assets["spark"])

    # Bottom Player Squad (Blue) - spaced cleanly so Golem's HP bar has room
    paladin, pl_c = compose_hero_chip(assets, "paladin", "blue", diameter=200, aim_dir=(0.2, -0.9), hp_ratio=1.0, tilt_deg=5)
    paste_centered(canvas, paladin, pl_c, 725, 1265)

    golem, gl_c = compose_hero_chip(assets, "golem", "blue", diameter=186, hp_ratio=0.95, tilt_deg=-4)
    paste_centered(canvas, golem, gl_c, 330, 1605)

    ice_mage_b, ib_c = compose_hero_chip(assets, "ice_mage", "blue", diameter=186, hp_ratio=0.90, tilt_deg=4)
    paste_centered(canvas, ice_mage_b, ib_c, 725, 1590)

    # Hero Striker: Berserker active with golden aura
    berserker, bz_c = compose_hero_chip(assets, "berserker", "blue", diameter=248, aim_dir=(-0.6, -0.8), active_glow=True, hp_ratio=1.0, tilt_deg=7)
    paste_centered(canvas, berserker, bz_c, 370, 1315)

    # Bold "SMASH ARENA" Vector Logo at top
    draw_logo(canvas, 540, 215, width_target=640, swords_img=assets["battle"])

    return canvas


def main() -> None:
    assets = load_assets()

    c800 = build_cover_800(assets)
    p800 = PUBLISH / "cover_800x800.png"
    safe_save_png(c800, p800)

    c1920 = build_promo_1920x1080(assets)
    p1920 = PUBLISH / "promo_1920x1080.png"
    safe_save_png(c1920, p1920)

    c1080 = build_promo_1080x1920(assets)
    p1080 = PUBLISH / "promo_1080x1920.png"
    safe_save_png(c1080, p1080)

    for p in (p800, p1920, p1080):
        im = Image.open(p)
        print(f"{p.name:22s} -> {im.size}, {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

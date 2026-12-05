#!/usr/bin/env python3
"""Постобработка 2D-векторных ассетов под стиль референса Poki."""

from __future__ import annotations

import glob
import os
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ARTIFACT_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\1be6a622-e289-44c5-9d25-26bd06d17e9d")
SPRITES = ROOT / "Smash Arena" / "assets" / "sprites"
UNITS = SPRITES / "units"

OUTLINE = (18, 24, 38, 255)      # #121826
BLUE = (45, 112, 246, 255)       # #2D70F6
BLUE_LIGHT = (99, 164, 255, 255) # #63A4FF
BLUE_DARK = (27, 74, 178, 255)
RED = (246, 58, 45, 255)         # #F63A2D
RED_LIGHT = (255, 120, 110, 255) # #FF786E
RED_DARK = (182, 34, 28, 255)
GOLD = (245, 184, 46, 255)       # #F5B82E
HUD_NAVY = (38, 50, 75, 255)     # #26324B
HUD_NAVY_DARK = (30, 40, 62, 255)
PAUSE_FILL = (59, 73, 104, 255)  # #3B4968
PAUSE_HIGH = (84, 102, 142, 255)
WHITE = (255, 255, 255, 255)
SKY = (62, 168, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

HERO_FILES = {
    "paladin": "vec_paladin_*.jpg",
    "berserker": "vec_berserker_*.jpg",
    "tank": "vec_tank_1796406030183.jpg",
    "reaper": "vec_reaper_*.jpg",
    "ice_mage": "vec_ice_mage_*.jpg",
    "bomber": "vec_bomber_1796406042064.jpg",
    "monk": "vec_monk_*.jpg",
    "vampire": "vec_vampire_*.jpg",
    "golem": "vec_golem_*.jpg",
    "wraith": "vec_wraith_*.jpg",
}


def flood_exterior_white(arr_rgb: np.ndarray, thresh: int = 236) -> np.ndarray:
    """Flood-fill from image border through near-white pixels -> returns boolean exterior mask."""
    h, w, _ = arr_rgb.shape
    is_white = (arr_rgb[:, :, 0] >= thresh) & (arr_rgb[:, :, 1] >= thresh) & (arr_rgb[:, :, 2] >= thresh)
    ext = np.zeros((h, w), dtype=bool)
    q = deque()

    for x in range(w):
        if is_white[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if is_white[h - 1, x] and not ext[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_white[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if is_white[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and is_white[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))
    return ext


def detect_white_eyes(rgba_256: Image.Image):
    """Detect centers of left/right white eye regions in the middle band for pupil alignment."""
    arr = np.array(rgba_256)
    # Eyes are typically around y in [95..165], x in [70..186]
    band = arr[92:168, 68:188]
    white_eye = (band[:, :, 3] > 200) & (band[:, :, 0] > 240) & (band[:, :, 1] > 240) & (band[:, :, 2] > 240)
    # Split left vs right of center x=128 (relative 60)
    left_mask = white_eye[:, :58]
    right_mask = white_eye[:, 62:]
    ly, lx = np.where(left_mask)
    ry, rx = np.where(right_mask)
    if len(lx) < 12 or len(rx) < 12:
        return None
    lcx = 68 + float(lx.mean())
    lcy = 92 + float(ly.mean())
    rcx = 68 + 62 + float(rx.mean())
    rcy = 92 + float(ry.mean())
    # Convert to unit.go local offset (sprite scale = 0.215 of 256 -> 55.04px, or scale 0.185 -> 47.36px)
    return (lcx, lcy, rcx, rcy)


def safe_save_png(img: Image.Image, path: Path) -> None:
    tmp = path.with_suffix(".tmp.png")
    img.save(str(tmp), format="PNG", optimize=True)
    os.replace(tmp, path)


def process_portraits() -> None:
    UNITS.mkdir(parents=True, exist_ok=True)
    SIZE = 256
    for name, pattern in HERO_FILES.items():
        matches = sorted(ARTIFACT_DIR.glob(pattern))
        if not matches:
            raise FileNotFoundError(f"Missing portrait for {name}: {pattern}")
        src = matches[-1]
        im = Image.open(src).convert("RGB")
        arr = np.array(im)
        ext = flood_exterior_white(arr, thresh=234)

        # Compute bounding box of subject (non-exterior)
        subj = ~ext
        ys, xs = np.where(subj)
        x0, x1 = int(xs.min()), int(xs.max())
        y0, y1 = int(ys.min()), int(ys.max())
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        span = max(x1 - x0 + 1, y1 - y0 + 1)

        # Build alpha from exterior mask + slight 1px feather + clean circular outer clip
        alpha = (~ext).astype(np.uint8) * 255
        rgba = Image.fromarray(np.dstack([arr, alpha]), "RGBA")

        # Crop square centered on subject with slight breathing room so bust fills inner circle nicely
        half = span * 0.53
        crop_box = (cx - half, cy - half, cx + half, cy + half)
        # Pad original image with transparent border in case crop_box extends past 0..1024
        pad = 256
        padded = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), TRANSPARENT)
        padded.paste(rgba, (pad, pad))
        crop_box_p = (crop_box[0] + pad, crop_box[1] + pad, crop_box[2] + pad, crop_box[3] + pad)

        out = padded.crop(crop_box_p).resize((SIZE, SIZE), Image.Resampling.LANCZOS)

        # Apply clean antialiased circular mask (r = 120 out of 128) so portraits fit cleanly inside team ring
        ss = 4
        mask_hi = Image.new("L", (SIZE * ss, SIZE * ss), 0)
        md = ImageDraw.Draw(mask_hi)
        r_hi = 120 * ss
        c_hi = SIZE * ss / 2.0
        md.ellipse((c_hi - r_hi, c_hi - r_hi, c_hi + r_hi, c_hi + r_hi), fill=255)
        circ_mask = mask_hi.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

        existing_a = out.split()[3]
        final_a = Image.fromarray(np.minimum(np.array(existing_a), np.array(circ_mask)), "L")
        out.putalpha(final_a)

        out_path = UNITS / f"{name}.png"
        safe_save_png(out, out_path)

        eyes = detect_white_eyes(out)
        if eyes:
            lcx, lcy, rcx, rcy = eyes
            # Map from 256x256 to Defold local units at sprite scale 0.185 (47.36 px)
            dx = (rcx - lcx) / 2.0 / 256.0 * 47.36
            dy = (128.0 - (lcy + rcy) / 2.0) / 256.0 * 47.36
            print(f"{name:10s} -> size={out_path.stat().st_size:6d}B | eyes_px=({lcx:.1f},{lcy:.1f}) ({rcx:.1f},{rcy:.1f}) | unit_offset dx={dx:.2f}, dy={dy:.2f}")
        else:
            print(f"{name:10s} -> size={out_path.stat().st_size:6d}B | no white eyes detected")


def process_arena() -> None:
    matches = sorted(ARTIFACT_DIR.glob("vec_arena_base_*.jpg"))
    if not matches:
        raise FileNotFoundError("Missing vec_arena_base_*.jpg")
    im = Image.open(matches[-1]).convert("RGB")
    arr = np.array(im)
    h, w, _ = arr.shape

    # Sky blue pixels outside island: blue dominant (B > R + 60 and B > 165)
    is_sky = (arr[:, :, 2].astype(int) - arr[:, :, 0].astype(int) > 55) & (arr[:, :, 2] > 160)
    ext = np.zeros((h, w), dtype=bool)
    q = deque()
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
    # Slight smooth feather on alpha boundary (1px blur on alpha edge)
    alpha_img = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(0.8))
    # Remove blue sky color contamination along the 1px edge by clamping edge pixels inside island
    rgba = Image.fromarray(arr, "RGB").convert("RGBA")
    rgba.putalpha(alpha_img)

    # Pad left/right by 18px so clipped dark outline on x=0 / x=767 gets a clean dark-navy outer contour
    pad_x = 20
    pad_top = 12
    pad_bot = 12
    out_w, out_h = w + pad_x * 2, h + pad_top + pad_bot
    padded = Image.new("RGBA", (out_w, out_h), TRANSPARENT)
    padded.paste(rgba, (pad_x, pad_top))

    # Draw clean #121826 outer cap lines along the clipped vertical side bumper edges (y around 330..1040)
    d = ImageDraw.Draw(padded)
    for sx in (pad_x, pad_x + w - 1):
        # Find y rows where island touches the edge
        ys = np.where(~ext[:, 0 if sx == pad_x else w - 1])[0]
        if len(ys) > 0:
            y_start, y_end = int(ys.min()) + pad_top, int(ys.max()) + pad_top
            x_draw = sx - 2 if sx == pad_x else sx + 2
            d.line([(x_draw, y_start), (x_draw, y_end)], fill=OUTLINE, width=5)

    # Taper & outline the flat bottom cliff edge (last 18px) so the island bottom is cleanly rounded
    flat_y = pad_top + h - 1
    cliff_xs = np.where(~ext[h - 1, :])[0]
    if len(cliff_xs) > 20:
        cx0 = int(cliff_xs.min()) + pad_x
        cx1 = int(cliff_xs.max()) + pad_x
        d.line([(cx0 + 4, flat_y - 1), (cx1 - 4, flat_y - 1)], fill=OUTLINE, width=5)

    canvas_out = padded

    safe_save_png(canvas_out, SPRITES / "arena_1.png")
    print(f"arena_1.png -> {canvas_out.size}, { (SPRITES / 'arena_1.png').stat().st_size }B")

    # Derive forest, dungeon, dragon variants preserving transparent sky
    base_alpha = canvas_out.split()[3]
    variants = {
        "arena_forest": (46, 178, 86, 42),
        "arena_dungeon": (68, 92, 172, 54),
        "arena_dragon": (244, 92, 38, 46),
    }
    for vname, tint_rgba in variants.items():
        tint_layer = Image.new("RGBA", canvas_out.size, tint_rgba)
        masked_tint = Image.composite(tint_layer, Image.new("RGBA", canvas_out.size, TRANSPARENT), base_alpha)
        var = Image.alpha_composite(canvas_out, masked_tint)
        safe_save_png(var, SPRITES / f"{vname}.png")

    # Previews
    for idx, fname in enumerate(["arena_1.png", "arena_forest.png", "arena_dungeon.png", "arena_dragon.png"], start=1):
        a = Image.open(SPRITES / fname).convert("RGBA")
        sky_bg = Image.new("RGBA", a.size, SKY)
        comp = Image.alpha_composite(sky_bg, a)
        preview = comp.convert("RGB").crop((40, 440, out_w - 40, 860)).resize((216, 96), Image.Resampling.LANCZOS)
        safe_save_png(preview, SPRITES / f"preview_arena_{idx}.png")


def polish_chips_and_hud() -> None:
    S = 6
    # 1. Chips (blue_platform, red_platform): exact thick #121826 ring, vibrant team ring, inner #121826 rim
    for name, base_c, light_c, dark_c, inner_c in [
        ("blue_platform", BLUE, BLUE_LIGHT, BLUE_DARK, (28, 72, 176, 255)),
        ("red_platform", RED, RED_LIGHT, RED_DARK, (186, 36, 32, 255)),
    ]:
        img = Image.new("RGBA", (128 * S, 128 * S), TRANSPARENT)
        d = ImageDraw.Draw(img)
        d.ellipse([5 * S, 5 * S, 123 * S, 123 * S], fill=base_c, outline=OUTLINE, width=6 * S)
        d.arc([12 * S, 12 * S, 116 * S, 116 * S], 18, 162, fill=dark_c, width=7 * S)
        d.arc([12 * S, 12 * S, 116 * S, 116 * S], 205, 335, fill=light_c, width=6 * S)
        d.ellipse([16 * S, 16 * S, 112 * S, 112 * S], fill=inner_c, outline=OUTLINE, width=4 * S)
        safe_save_png(img.resize((128, 128), Image.Resampling.LANCZOS), SPRITES / f"{name}.png")

    # 2. Active HUD slot golden rounded square background (hud_active_bg.png)
    img = Image.new("RGBA", (96 * S, 96 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4 * S, 4 * S, 92 * S, 92 * S], radius=16 * S, fill=GOLD, outline=OUTLINE, width=4 * S)
    d.rounded_rectangle([10 * S, 10 * S, 86 * S, 42 * S], radius=10 * S, fill=(255, 218, 105, 160))
    safe_save_png(img.resize((96, 96), Image.Resampling.LANCZOS), SPRITES / "hud_active_bg.png")

    # 3. HUD bar (#26324B clean dark slate pill matching reference)
    img = Image.new("RGBA", (192 * S, 96 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4 * S, 4 * S, 188 * S, 92 * S], radius=22 * S, fill=HUD_NAVY, outline=OUTLINE, width=4 * S)
    d.rounded_rectangle([9 * S, 9 * S, 183 * S, 87 * S], radius=18 * S, fill=HUD_NAVY_DARK)
    safe_save_png(img.resize((192, 96), Image.Resampling.LANCZOS), SPRITES / "hud_bar.png")

    # 4. Pause button (exact slate-navy bevel rounded square #3B4968 with white II)
    img = Image.new("RGBA", (96 * S, 96 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([5 * S, 5 * S, 91 * S, 91 * S], radius=22 * S, fill=PAUSE_FILL, outline=OUTLINE, width=5 * S)
    d.rounded_rectangle([12 * S, 11 * S, 84 * S, 24 * S], radius=6 * S, fill=PAUSE_HIGH)
    d.rounded_rectangle([30 * S, 26 * S, 42 * S, 70 * S], radius=5 * S, fill=WHITE)
    d.rounded_rectangle([54 * S, 26 * S, 66 * S, 70 * S], radius=5 * S, fill=WHITE)
    safe_save_png(img.resize((96, 96), Image.Resampling.LANCZOS), SPRITES / "pause_btn.png")

    # 5. Active glow halo (path59.png) — warm soft golden aura around active chip
    img = Image.new("RGBA", (144 * S, 144 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse([10 * S, 10 * S, 134 * S, 134 * S], fill=(245, 184, 46, 135))
    img = img.filter(ImageFilter.GaussianBlur(7 * S))
    d2 = ImageDraw.Draw(img)
    d2.ellipse([20 * S, 20 * S, 124 * S, 124 * S], outline=(255, 218, 92, 235), width=6 * S)
    safe_save_png(img.resize((128, 128), Image.Resampling.LANCZOS), SPRITES / "path59.png")
    print("chips & hud polished")


def make_previews() -> None:
    # Preview contact sheet
    blue_chip = Image.open(SPRITES / "blue_platform.png").convert("RGBA")
    red_chip = Image.open(SPRITES / "red_platform.png").convert("RGBA")
    sheet = Image.new("RGBA", (5 * 260, 4 * 260), (236, 229, 216, 255))
    for i, name in enumerate(HERO_FILES.keys()):
        p = Image.open(UNITS / f"{name}.png").convert("RGBA")
        col, row = i % 5, i // 5
        sheet.alpha_composite(p, (col * 260 + 2, row * 260 + 2))
        chip = (blue_chip if i % 2 == 0 else red_chip).resize((256, 256), Image.Resampling.LANCZOS)
        tok = p.resize((200, 200), Image.Resampling.LANCZOS)
        cell = chip.copy()
        cell.alpha_composite(tok, (28, 28))
        sheet.alpha_composite(cell, (col * 260 + 2, (row + 2) * 260 + 2))
    sheet.save(ROOT / "art" / "portraits_preview.png")

    # Full scene mockup preview matching reference layout
    bg = Image.new("RGBA", (780, 1560), SKY)
    cloud = Image.open(SPRITES / "cloud.png").convert("RGBA")
    bg.alpha_composite(cloud.resize((200, 100)), (20, 175))
    bg.alpha_composite(cloud.resize((180, 90)), (580, 1260))

    arena = Image.open(SPRITES / "arena_1.png").convert("RGBA").resize((808, 1408), Image.Resampling.LANCZOS)
    bg.alpha_composite(arena, (-14, 96))

    plat_b = Image.open(SPRITES / "blue_platform.png").convert("RGBA").resize((124, 124))
    plat_r = Image.open(SPRITES / "red_platform.png").convert("RGBA").resize((124, 124))
    sh = Image.open(SPRITES / "contact_shadow.png").convert("RGBA").resize((136, 126))
    glow = Image.open(SPRITES / "path59.png").convert("RGBA").resize((164, 164))

    def put_unit(cx, cy, hero, team, active=False):
        if active:
            bg.alpha_composite(glow, (cx - 82, cy - 82))
        bg.alpha_composite(sh, (cx - 68, cy - 52))
        bg.alpha_composite(plat_b if team == 1 else plat_r, (cx - 62, cy - 62))
        u = Image.open(UNITS / f"{hero}.png").convert("RGBA").resize((94, 94))
        bg.alpha_composite(u, (cx - 47, cy - 47))

    put_unit(275, 420, "ice_mage", 2)
    put_unit(505, 445, "berserker", 2)
    put_unit(275, 575, "paladin", 2)
    put_unit(505, 620, "wraith", 2)

    put_unit(275, 1045, "berserker", 1, active=True)
    put_unit(505, 1080, "vampire", 1)
    put_unit(275, 1205, "reaper", 1)
    put_unit(505, 1190, "paladin", 1)

    hud = Image.open(SPRITES / "hud_bar.png").convert("RGBA").resize((570, 130))
    pause = Image.open(SPRITES / "pause_btn.png").convert("RGBA").resize((88, 88))
    ring = Image.open(SPRITES / "chip_ring.png").convert("RGBA")
    act_bg = Image.open(SPRITES / "hud_active_bg.png").convert("RGBA").resize((126, 126))

    bg.alpha_composite(hud, (55, 18))
    bg.alpha_composite(pause, (664, 38))
    bg.alpha_composite(hud, (105, 1412))

    # Populate top & bottom HUD icons
    top_heroes = ["ice_mage", "berserker", "paladin", "vampire"]
    bot_heroes = ["berserker", "reaper", "vampire", "paladin"]
    for idx, hname in enumerate(top_heroes):
        cx = 135 + idx * 136
        cy = 83
        r_red = ring.copy().resize((104, 104))
        arr = np.array(r_red)
        # Tint ring red
        arr[:, :, 0] = np.clip(arr[:, :, 0].astype(float) * 0.96, 0, 255).astype(np.uint8)
        arr[:, :, 1] = np.clip(arr[:, :, 1].astype(float) * 0.23, 0, 255).astype(np.uint8)
        arr[:, :, 2] = np.clip(arr[:, :, 2].astype(float) * 0.18, 0, 255).astype(np.uint8)
        bg.alpha_composite(Image.fromarray(arr, "RGBA"), (cx - 52, cy - 52))
        bg.alpha_composite(Image.open(UNITS / f"{hname}.png").convert("RGBA").resize((82, 82)), (cx - 41, cy - 41))

    for idx, hname in enumerate(bot_heroes):
        cx = 185 + idx * 136
        cy = 1477
        if idx == 0:
            bg.alpha_composite(act_bg, (cx - 63, cy - 63))
        r_blue = ring.copy().resize((104, 104))
        arr = np.array(r_blue)
        arr[:, :, 0] = np.clip(arr[:, :, 0].astype(float) * 0.18, 0, 255).astype(np.uint8)
        arr[:, :, 1] = np.clip(arr[:, :, 1].astype(float) * 0.44, 0, 255).astype(np.uint8)
        arr[:, :, 2] = np.clip(arr[:, :, 2].astype(float) * 0.96, 0, 255).astype(np.uint8)
        bg.alpha_composite(Image.fromarray(arr, "RGBA"), (cx - 52, cy - 52))
        bg.alpha_composite(Image.open(UNITS / f"{hname}.png").convert("RGBA").resize((82, 82)), (cx - 41, cy - 41))

    bg.save(ROOT / "art" / "scene_preview.png")
    print("previews ok")


if __name__ == "__main__":
    polish_chips_and_hud()
    process_portraits()
    process_arena()
    make_previews()

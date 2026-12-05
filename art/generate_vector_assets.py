#!/usr/bin/env python3
"""Чистый 2D-векторный генератор ассетов Smash Arena (Poki / Vector Art Bible).

Использует сэмплирование кривых Безье (Cubic / Quadratic), скруглённые
обводки #121826 и 6x-суперсэмплинг для идеально гладкого 2D-вектора:
- 4 арены-восьмиугольника на прозрачном фоне (под парящий остров на небе #3EA8FF);
- 4 превью арен;
- фишки команд (blue_platform, red_platform), контактная тень, ауры;
- живые глаза (eye_sclera, eye_pupil, eye_hit_x);
- прицел и эффекты (aim_dot, aim_arrow, aim_ghost, spark, cloud);
- HUD-элементы (hud_bar, pause_btn, chip_ring, finger, background);
- 10 векторных портретов героев (256x256 RGBA).
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SPRITES = ROOT / "Smash Arena" / "assets" / "sprites"
UNITS = SPRITES / "units"

# ---------------------------------------------------------------------------
# Палитра арт-библии
# ---------------------------------------------------------------------------
OUTLINE = (18, 24, 38, 255)          # #121826
SKY = (62, 168, 255, 255)            # #3EA8FF
SKY_LIGHT = (128, 206, 255, 255)
FLOOR = (236, 229, 216, 255)         # #ECE5D8
FLOOR_MARK = (213, 203, 184, 255)    # #D5CBB8
FLOOR_PATCH = (226, 217, 200, 255)
BORDER = (199, 184, 165, 255)        # #C7B8A5
BORDER_LIGHT = (219, 206, 190, 255)
BORDER_DARK = (173, 158, 140, 255)
GOLD = (245, 184, 46, 255)           # #F5B82E
GOLD_LIGHT = (255, 221, 114, 255)
GOLD_DARK = (204, 140, 24, 255)
BLUE = (45, 112, 246, 255)           # #2D70F6
BLUE_LIGHT = (99, 164, 255, 255)     # #63A4FF
BLUE_DARK = (27, 74, 178, 255)
RED = (246, 58, 45, 255)             # #F63A2D
RED_LIGHT = (255, 120, 110, 255)     # #FF786E
RED_DARK = (182, 34, 28, 255)
GREEN = (55, 214, 91, 255)           # #37D65B
HUD_NAVY = (32, 43, 68, 255)
HUD_NAVY_DARK = (23, 31, 51, 255)
HUD_NAVY_HIGH = (63, 82, 122, 255)
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

S = 6  # supersampling factor

Point = Tuple[float, float]


# ---------------------------------------------------------------------------
# Векторные примитивы + Безье
# ---------------------------------------------------------------------------

def canvas(w: int, h: int, bg=TRANSPARENT) -> Image.Image:
    return Image.new("RGBA", (w * S, h * S), bg)


def finish(img: Image.Image, w: int, h: int) -> Image.Image:
    return img.resize((w, h), Image.Resampling.LANCZOS)


def sc(vals: Iterable[float]) -> Tuple[float, ...]:
    return tuple(v * S for v in vals)


def cubic_bezier(p0: Point, p1: Point, p2: Point, p3: Point, steps: int = 28) -> List[Point]:
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def quad_bezier(p0: Point, p1: Point, p2: Point, steps: int = 22) -> List[Point]:
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 2) * p0[0] + 2 * u * t * p1[0] + (t ** 2) * p2[0]
        y = (u ** 2) * p0[1] + 2 * u * t * p1[1] + (t ** 2) * p2[1]
        pts.append((x, y))
    return pts


def stroke_poly(draw: ImageDraw.ImageDraw, pts: Sequence[Point], color=OUTLINE, width: float = 4.0, closed: bool = True) -> None:
    if len(pts) < 2:
        return
    w = max(1, int(round(width * S)))
    r = w / 2.0
    poly_pts = [(p[0] * S, p[1] * S) for p in pts]
    if closed:
        poly_pts.append(poly_pts[0])
    draw.line(poly_pts, fill=color, width=w, joint="curve")
    # Сглаживаем углы и концы круглыми шапками.
    for x, y in poly_pts:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def fill_poly(draw: ImageDraw.ImageDraw, pts: Sequence[Point], fill, outline=OUTLINE, width: float = 4.0) -> None:
    if fill is not None:
        draw.polygon([(p[0] * S, p[1] * S) for p in pts], fill=fill)
    if outline is not None and width > 0:
        stroke_poly(draw, pts, outline, width, closed=True)


def fill_ellipse(draw: ImageDraw.ImageDraw, box, fill, outline=OUTLINE, width: float = 4.0) -> None:
    b = [v * S for v in box]
    draw.ellipse(b, fill=fill, outline=outline if outline and width > 0 else None, width=int(round(width * S)))


def fill_rounded(draw: ImageDraw.ImageDraw, box, radius: float, fill, outline=OUTLINE, width: float = 4.0) -> None:
    b = [v * S for v in box]
    draw.rounded_rectangle(
        b, radius=radius * S, fill=fill,
        outline=outline if outline and width > 0 else None,
        width=int(round(width * S)),
    )


def mirror_x(pts: Sequence[Point], cx: float = 256.0) -> List[Point]:
    return [(2 * cx - x, y) for x, y in pts]


def smooth_blob(center: Point, rx: float, ry: float, lobes=None, steps: int = 96) -> List[Point]:
    cx, cy = center
    pts = []
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        mul = 1.0
        if lobes:
            for amp, freq, phase in lobes:
                mul += amp * math.sin(freq * ang + phase)
        pts.append((cx + math.cos(ang) * rx * mul, cy + math.sin(ang) * ry * mul))
    return pts


# ---------------------------------------------------------------------------
# Арена (точное совпадение с физикой arena.collection)
# ---------------------------------------------------------------------------

def oct_pts(x0: float, y0: float, x1: float, y1: float, c_top: float, c_bot: float) -> List[Point]:
    return [
        (x0 + c_top, y0),
        (x1 - c_top, y0),
        (x1, y0 + c_top),
        (x1, y1 - c_bot),
        (x1 - c_bot, y1),
        (x0 + c_bot, y1),
        (x0, y1 - c_bot),
        (x0, y0 + c_top),
    ]


def build_arena_base() -> Image.Image:
    # Логический спрайт 390x768, рисуем 780x1536 (коэфф 2x).
    # В arena.collection: l_wall=-170 (px=50), r_wall=+170 (px=730),
    # t_wall=+271 (px=226), b_wall=-251 (px=1270).
    W, H = 780, 1536
    img = canvas(W, H, TRANSPARENT)

    outer = oct_pts(14, 174, 766, 1322, 128, 128)
    inner = oct_pts(50, 226, 730, 1270, 96, 96)

    # 1. Мягкая тень под парящим островом + толстый 3D-низ камня.
    shadow = canvas(W, H, TRANSPARENT)
    sd = ImageDraw.Draw(shadow)
    fill_poly(sd, [(x, y + 36) for x, y in outer], (16, 46, 92, 95), None, 0)
    shadow = shadow.filter(ImageFilter.GaussianBlur(16 * S))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    # Нижняя фаска острова (глубина как на референсе).
    fill_poly(d, [(x, y + 18) for x, y in outer], (138, 124, 108, 255), OUTLINE, 7)

    # 2. Внешний борт.
    fill_poly(d, outer, BORDER, OUTLINE, 7)

    # Верхний светлый скос борта.
    bevel_pts = oct_pts(26, 186, 754, 1310, 120, 120)
    fill_poly(d, bevel_pts, BORDER_LIGHT, None, 0)

    # Внутренний скос вниз к полу.
    fill_poly(d, oct_pts(38, 206, 742, 1290, 108, 108), BORDER_DARK, None, 0)

    # 3. Пол арены #ECE5D8 + мягкая внутренняя тень от борта.
    floor_layer = canvas(W, H, TRANSPARENT)
    fd = ImageDraw.Draw(floor_layer)
    fill_poly(fd, inner, FLOOR, None, 0)

    # Разделённые каменные сегменты/пятна и трещинки как на референсе.
    random.seed(11)
    patches = [
        [(90, 340), (195, 330), (210, 395), (110, 415)],
        [(560, 460), (680, 440), (700, 510), (575, 520)],
        [(105, 1020), (225, 1010), (235, 1085), (120, 1095)],
        [(540, 1140), (650, 1125), (670, 1190), (555, 1200)],
        [(310, 290), (440, 280), (455, 325), (320, 332)],
    ]
    for p in patches:
        fill_poly(fd, p, FLOOR_PATCH, None, 0)

    # Декоративная геометрическая разметка в центре (как на референсе: двойное кольцо + 8-конечная звезда + горизонталь).
    cx, cy = 390, 748
    stroke_poly(fd, [(50, cy), (cx - 180, cy)], FLOOR_MARK, 4, closed=False)
    stroke_poly(fd, [(cx + 180, cy), (730, cy)], FLOOR_MARK, 4, closed=False)
    stroke_poly(fd, [(cx, 226), (cx, cy - 180)], FLOOR_MARK, 3, closed=False)
    stroke_poly(fd, [(cx, cy + 180), (cx, 1270)], FLOOR_MARK, 3, closed=False)

    for r, w in [(180, 5), (146, 3.5), (66, 4.5)]:
        fd.ellipse(sc((cx - r, cy - r, cx + r, cy + r)), outline=FLOOR_MARK, width=int(w * S))

    # 8-конечная звезда (два наложенных квадрата/ромба, как в референсе).
    for offset_ang in (0.0, math.pi / 4.0):
        sq = []
        for k in range(4):
            ang = offset_ang + k * math.pi / 2.0
            sq.append((cx + math.cos(ang) * 144, cy + math.sin(ang) * 144))
        stroke_poly(fd, sq, FLOOR_MARK, 4, closed=True)

    # Несколько аккуратных трещинок по камню.
    cracks = [
        [(130, 540), (165, 565), (150, 595)],
        [(620, 360), (595, 388), (618, 410)],
        [(635, 930), (600, 955), (615, 985)],
        [(160, 1160), (200, 1145), (220, 1170)],
    ]
    for c in cracks:
        stroke_poly(fd, c, FLOOR_MARK, 3, closed=False)

    # Маскируем пол ровно внутри inner.
    floor_mask = Image.new("L", (W * S, H * S), 0)
    fmd = ImageDraw.Draw(floor_mask)
    fmd.polygon([(p[0] * S, p[1] * S) for p in inner], fill=255)
    img.paste(floor_layer, (0, 0), floor_mask)

    # Внутренняя тень по периметру пола.
    in_shadow = canvas(W, H, TRANSPARENT)
    isd = ImageDraw.Draw(in_shadow)
    fill_poly(isd, inner, (18, 24, 38, 0), OUTLINE, 22)
    in_shadow = in_shadow.filter(ImageFilter.GaussianBlur(7 * S))
    img.paste(in_shadow, (0, 0), ImageChops.multiply(in_shadow.split()[3], floor_mask))

    # Чёткий внутренний контур пола поверх тени.
    d = ImageDraw.Draw(img)
    stroke_poly(d, inner, OUTLINE, 5.5, closed=True)

    # 4. Выступающие каменные сегменты бортов (как на референсе: боковые и торцевые блоки).
    # Линии стыков борта.
    seam_pairs = [
        ((142, 174), (146, 226)),
        ((638, 174), (634, 226)),
        ((14, 302), (50, 322)),
        ((766, 302), (730, 322)),
        ((14, 1194), (50, 1174)),
        ((766, 1194), (730, 1174)),
        ((142, 1322), (146, 1270)),
        ((638, 1322), (634, 1270)),
    ]
    for p1, p2 in seam_pairs:
        stroke_poly(d, [p1, p2], OUTLINE, 4.0, closed=False)

    # Боковые подушки-блоки (левый и правый борт, по 3 блока).
    for side in (-1, 1):
        bx = 28 if side < 0 else 752
        for y0, y1 in [(355, 580), (620, 876), (916, 1141)]:
            box = (bx - 20, y0, bx + 20, y1)
            fill_rounded(d, box, 16, BORDER_LIGHT, OUTLINE, 5.0)
            # Внутренний блик на блоке.
            hl_x = bx - 10 if side < 0 else bx + 4
            fill_rounded(d, (hl_x, y0 + 16, hl_x + 6, y1 - 16), 3, (238, 228, 214, 190), None, 0)

    # Верхняя и нижняя перемычки по центру.
    for cy_bar in (194, 1302):
        fill_rounded(d, (295, cy_bar - 18, 485, cy_bar + 18), 14, BORDER_LIGHT, OUTLINE, 5.0)
        fill_rounded(d, (315, cy_bar - 10, 465, cy_bar - 3), 3, (238, 228, 214, 180), None, 0)

    return img


def generate_arenas() -> None:
    W, H = 780, 1536
    base = build_arena_base()
    finish(base, W, H).save(SPRITES / "arena_1.png")

    # Варианты арен (лесная, подземелье, драконья) — тот же чистый остров с тематическими деталями по бортам.
    themes = {
        "arena_forest": (
            (54, 178, 86, 40),
            "forest",
        ),
        "arena_dungeon": (
            (72, 92, 165, 50),
            "dungeon",
        ),
        "arena_dragon": (
            (240, 96, 42, 42),
            "dragon",
        ),
    }

    base_alpha = base.split()[3]
    for name, (tint_rgba, kind) in themes.items():
        variant = base.copy()
        tint_layer = Image.new("RGBA", variant.size, tint_rgba)
        # Тонируем только непрозрачную часть острова!
        variant = Image.alpha_composite(variant, Image.composite(tint_layer, Image.new("RGBA", variant.size, TRANSPARENT), base_alpha))
        d = ImageDraw.Draw(variant)
        if kind == "forest":
            # Аккуратные зелёные листики на внешних углах борта.
            for lx, ly, ang in [(88, 220, -35), (692, 220, 35), (88, 1270, 35), (692, 1270, -35)]:
                for dx, dy in [(0, 0), (16, -10), (-14, 10)]:
                    fill_ellipse(d, (lx + dx - 13, ly + dy - 8, lx + dx + 13, ly + dy + 8), (64, 194, 96, 255), OUTLINE, 3.5)
        elif kind == "dungeon":
            # Горящие факелы-кристаллы на углах борта.
            for lx, ly in [(84, 240), (696, 240), (84, 1255), (696, 1255)]:
                fill_ellipse(d, (lx - 18, ly - 18, lx + 18, ly + 18), (44, 54, 82, 255), OUTLINE, 4)
                fill_ellipse(d, (lx - 9, ly - 9, lx + 9, ly + 9), (98, 214, 255, 255), OUTLINE, 2.5)
        elif kind == "dragon":
            # Огненные руны-кристаллы на углах борта.
            for lx, ly in [(84, 240), (696, 240), (84, 1255), (696, 1255)]:
                fill_ellipse(d, (lx - 18, ly - 18, lx + 18, ly + 18), (58, 32, 36, 255), OUTLINE, 4)
                fill_ellipse(d, (lx - 9, ly - 9, lx + 9, ly + 9), (255, 162, 46, 255), OUTLINE, 2.5)

        out = finish(variant, W, H)
        out.save(SPRITES / f"{name}.png")

    # Превью арен для карточки выбора мира (на фоне неба #3EA8FF).
    for idx, fname in enumerate(["arena_1.png", "arena_forest.png", "arena_dungeon.png", "arena_dragon.png"], start=1):
        a = Image.open(SPRITES / fname).convert("RGBA")
        sky_bg = Image.new("RGBA", a.size, SKY)
        comp = Image.alpha_composite(sky_bg, a)
        preview = comp.convert("RGB").crop((40, 440, 740, 860)).resize((216, 96), Image.Resampling.LANCZOS)
        preview.save(SPRITES / f"preview_arena_{idx}.png")
    print("arenas ok")


# ---------------------------------------------------------------------------
# Фишки, тень, живые глаза, прицел, облака, искры, HUD
# ---------------------------------------------------------------------------

def generate_chips_and_fx() -> None:
    # 1. Фишки команд (blue_platform / red_platform): яркий обод, блик, тёмная обводка #121826.
    for name, base_c, light_c, dark_c, inner_c in [
        ("blue_platform", BLUE, BLUE_LIGHT, BLUE_DARK, (32, 86, 204, 255)),
        ("red_platform", RED, RED_LIGHT, RED_DARK, (194, 38, 34, 255)),
    ]:
        img = canvas(128, 128)
        d = ImageDraw.Draw(img)
        fill_ellipse(d, (5, 5, 123, 123), base_c, OUTLINE, 6.0)
        # Нижняя тень обода.
        d.arc(sc((12, 12, 116, 116)), 18, 162, fill=dark_c, width=int(8 * S))
        # Верхний блик обода.
        d.arc(sc((12, 12, 116, 116)), 205, 335, fill=light_c, width=int(6 * S))
        # Внутренний круг под портрет (углублённый).
        fill_ellipse(d, (17, 17, 111, 111), inner_c, OUTLINE, 3.5)
        finish(img, 128, 128).save(SPRITES / f"{name}.png")

    # 2. Контактная тень (полупрозрачный тёмно-синий овал под фишкой).
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (14, 34, 114, 108), (18, 24, 38, 86), None, 0)
    img = img.filter(ImageFilter.GaussianBlur(3 * S))
    finish(img, 128, 128).save(SPRITES / "contact_shadow.png")

    # 3. Активное золотое свечение под фишкой (#F5B82E).
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (6, 6, 122, 122), (245, 184, 46, 85), None, 0)
    img = img.filter(ImageFilter.GaussianBlur(5 * S))
    d2 = ImageDraw.Draw(img)
    d2.ellipse(sc((11, 11, 117, 117)), outline=(245, 184, 46, 235), width=int(5 * S))
    finish(img, 128, 128).save(SPRITES / "path59.png")

    # 4. Аура уровня (очень деликатная, не мешает читаемости).
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    d.ellipse(sc((14, 14, 114, 114)), outline=(245, 184, 46, 110), width=int(3 * S))
    img = img.filter(ImageFilter.GaussianBlur(2.5 * S))
    finish(img, 128, 128).save(SPRITES / "level_aura.png")

    # 5. Живые глаза: белок, зрачок, эмоция удара X X.
    img = canvas(64, 64)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (10, 8, 54, 56), WHITE, OUTLINE, 5.0)
    finish(img, 64, 64).save(SPRITES / "eye_sclera.png")

    img = canvas(32, 32)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (4, 4, 28, 28), OUTLINE, None, 0)
    fill_ellipse(d, (8, 7, 14, 13), WHITE, None, 0)
    finish(img, 32, 32).save(SPRITES / "eye_pupil.png")

    img = canvas(64, 64)
    d = ImageDraw.Draw(img)
    stroke_poly(d, [(14, 14), (50, 50)], WHITE, 12, closed=False)
    stroke_poly(d, [(50, 14), (14, 50)], WHITE, 12, closed=False)
    stroke_poly(d, [(14, 14), (50, 50)], OUTLINE, 7, closed=False)
    stroke_poly(d, [(50, 14), (14, 50)], OUTLINE, 7, closed=False)
    finish(img, 64, 64).save(SPRITES / "eye_hit_x.png")

    # 6. Пунктирная точка траектории, наконечник стрелки, прицел-кольцо, искра.
    img = canvas(32, 32)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (4, 4, 28, 28), GOLD, OUTLINE, 3.2)
    finish(img, 32, 32).save(SPRITES / "aim_dot.png")

    img = canvas(48, 48)
    d = ImageDraw.Draw(img)
    fill_poly(d, [(42, 24), (10, 8), (16, 24), (10, 40)], GOLD, OUTLINE, 3.5)
    finish(img, 48, 48).save(SPRITES / "aim_arrow.png")

    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    d.ellipse(sc((12, 12, 116, 116)), outline=OUTLINE, width=int(7 * S))
    d.ellipse(sc((12, 12, 116, 116)), outline=GOLD, width=int(4 * S))
    fill_ellipse(d, (44, 44, 84, 84), (245, 184, 46, 70), GOLD, 3.0)
    finish(img, 128, 128).save(SPRITES / "aim_ghost.png")

    img = canvas(32, 32)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (5, 5, 27, 27), WHITE, OUTLINE, 2.5)
    finish(img, 32, 32).save(SPRITES / "spark.png")

    # 7. Векторное облако для фона (16:9 небо).
    img = canvas(240, 120)
    d = ImageDraw.Draw(img)
    fill_rounded(d, (22, 58, 218, 102), 22, (255, 255, 255, 210), None, 0)
    fill_ellipse(d, (44, 34, 120, 96), (255, 255, 255, 210), None, 0)
    fill_ellipse(d, (96, 16, 182, 96), (255, 255, 255, 210), None, 0)
    finish(img, 240, 120).save(SPRITES / "cloud.png")

    # 8. HUD-элементы.
    img = canvas(192, 96)
    d = ImageDraw.Draw(img)
    fill_rounded(d, (4, 4, 188, 92), 22, HUD_NAVY, OUTLINE, 4.5)
    fill_rounded(d, (9, 9, 183, 86), 18, HUD_NAVY_DARK, None, 0)
    fill_rounded(d, (22, 12, 170, 17), 2.5, HUD_NAVY_HIGH, None, 0)
    finish(img, 192, 96).save(SPRITES / "hud_bar.png")

    img = canvas(96, 96)
    d = ImageDraw.Draw(img)
    fill_rounded(d, (5, 5, 91, 91), 22, HUD_NAVY, OUTLINE, 5.0)
    fill_rounded(d, (11, 11, 85, 85), 18, HUD_NAVY_DARK, None, 0)
    fill_rounded(d, (29, 25, 42, 71), 4.5, WHITE, None, 0)
    fill_rounded(d, (54, 25, 67, 71), 4.5, WHITE, None, 0)
    finish(img, 96, 96).save(SPRITES / "pause_btn.png")

    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    fill_ellipse(d, (6, 6, 122, 122), WHITE, OUTLINE, 5.5)
    fill_ellipse(d, (16, 16, 112, 112), (235, 240, 248, 255), OUTLINE, 3.0)
    finish(img, 128, 128).save(SPRITES / "chip_ring.png")

    # Подсказка «потяни» — чистая векторная стрелка.
    img = canvas(111, 210)
    d = ImageDraw.Draw(img)
    pts = [(48, 165), (48, 56)]
    stroke_poly(d, pts, OUTLINE, 18, closed=False)
    stroke_poly(d, pts, GOLD, 10, closed=False)
    fill_poly(d, [(48, 24), (20, 68), (76, 68)], GOLD, OUTLINE, 4.5)
    fill_ellipse(d, (32, 152, 64, 184), GOLD, OUTLINE, 4.5)
    fill_ellipse(d, (40, 160, 56, 176), WHITE, None, 0)
    finish(img, 111, 210).save(SPRITES / "finger.png")

    # Фон меню (небо + облака).
    W, H = 1474, 1067
    img = Image.new("RGBA", (W, H), SKY)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(SKY[0] + (SKY_LIGHT[0] - SKY[0]) * (0.25 + 0.5 * t))
        g = int(SKY[1] + (SKY_LIGHT[1] - SKY[1]) * (0.25 + 0.5 * t))
        b = int(SKY[2] + (SKY_LIGHT[2] - SKY[2]) * (0.25 + 0.5 * t))
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))
    cl = Image.open(SPRITES / "cloud.png").convert("RGBA")
    for cx, cy, cw in [(120, 130, 320), (980, 170, 360), (540, 80, 240)]:
        ch = int(cw * 0.5)
        img.alpha_composite(cl.resize((cw, ch), Image.Resampling.LANCZOS), (cx, cy))
    img.save(SPRITES / "background.png")
    print("chips & fx ok")


# ---------------------------------------------------------------------------
# 10 векторных портретов героев (чистый 2D вектор под референс)
# ---------------------------------------------------------------------------

SKIN = (248, 204, 170, 255)
SKIN_SHADE = (224, 165, 130, 255)
STEEL = (178, 196, 218, 255)
STEEL_LIGHT = (218, 230, 244, 255)
STEEL_DARK = (118, 136, 162, 255)
GINGER = (240, 114, 38, 255)
GINGER_LIGHT = (255, 152, 68, 255)
GINGER_DARK = (188, 72, 24, 255)


def make_portrait_canvas() -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    return canvas(512, 512), None


def clip_portrait(img: Image.Image) -> Image.Image:
    # Круглая маска под внутреннюю область фишки (радиус 238 из 256 -> чистый отступ).
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    m = 18 * S
    md.ellipse((m, m, 512 * S - m, 512 * S - m), fill=255)
    out = Image.new("RGBA", img.size, TRANSPARENT)
    out.paste(img, (0, 0), mask)
    return finish(out, 256, 256)


def draw_vector_eyes(d: ImageDraw.ImageDraw, lx: float, rx: float, y: float,
                     eye_w: float = 38, eye_h: float = 42, pupil_r: float = 12.5,
                     sclera=WHITE, pupil=OUTLINE, brow_style: str = "neutral"):
    for ex in (lx, rx):
        fill_ellipse(d, (ex - eye_w / 2, y - eye_h / 2, ex + eye_w / 2, y + eye_h / 2), sclera, OUTLINE, 5.5)
        if pupil_r > 0:
            fill_ellipse(d, (ex - pupil_r, y - pupil_r, ex + pupil_r, y + pupil_r), pupil, None, 0)
            fill_ellipse(d, (ex - pupil_r * 0.62, y - pupil_r * 0.62, ex - pupil_r * 0.14, y - pupil_r * 0.14), WHITE, None, 0)
    # Брови слегка нависают над верхним краем глаза, чтобы взгляд был живым и уверенным.
    if brow_style == "angry":
        stroke_poly(d, [(lx - 26, y - 28), (lx + 22, y - 14)], OUTLINE, 8.0, closed=False)
        stroke_poly(d, [(rx + 26, y - 28), (rx - 22, y - 14)], OUTLINE, 8.0, closed=False)
    elif brow_style == "stern":
        stroke_poly(d, [(lx - 24, y - 23), (lx + 20, y - 18)], OUTLINE, 7.5, closed=False)
        stroke_poly(d, [(rx + 24, y - 23), (rx - 20, y - 18)], OUTLINE, 7.5, closed=False)
    elif brow_style == "smirk":
        stroke_poly(d, [(lx - 24, y - 22), (lx + 18, y - 14)], OUTLINE, 7.0, closed=False)
        stroke_poly(d, [(rx + 24, y - 28), (rx - 18, y - 16)], OUTLINE, 7.0, closed=False)


def portrait_paladin() -> Image.Image:
    # Рыцарь-паладин: открытый серебристо-золотой шлем с пышным гребнем и уверенным взглядом.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    # Плечи и наплечники.
    fill_rounded(d, (88, 368, 424, 520), 60, BLUE, OUTLINE, 7)
    fill_ellipse(d, (68, 366, 200, 480), STEEL, OUTLINE, 6)
    fill_ellipse(d, (312, 366, 444, 480), STEEL, OUTLINE, 6)
    fill_ellipse(d, (90, 384, 178, 456), GOLD, OUTLINE, 4)
    fill_ellipse(d, (334, 384, 422, 456), GOLD, OUTLINE, 4)

    # Шея и лицо.
    fill_rounded(d, (206, 336, 306, 420), 20, SKIN_SHADE, OUTLINE, 6)
    face = (
        cubic_bezier((152, 184), (152, 112), (360, 112), (360, 184))
        + cubic_bezier((360, 184), (364, 314), (324, 370), (256, 378))
        + cubic_bezier((256, 378), (188, 370), (148, 314), (152, 184))
    )
    fill_poly(d, face, SKIN, OUTLINE, 7)

    # Купол шлема.
    dome = (
        cubic_bezier((126, 230), (124, 76), (388, 76), (386, 230))
        + [(354, 214), (256, 202), (158, 214)]
    )
    fill_poly(d, dome, STEEL, OUTLINE, 7)
    # Изогнутый блик на куполе.
    hl = (
        cubic_bezier((156, 176), (176, 118), (222, 108), (234, 126))
        + cubic_bezier((234, 126), (206, 134), (178, 158), (168, 192))
    )
    fill_poly(d, hl, STEEL_LIGHT, None, 0)

    # Золотой гребень на шлеме.
    crest = cubic_bezier((232, 184), (218, 60), (294, 60), (280, 184))
    fill_poly(d, crest, GOLD, OUTLINE, 6)
    fill_rounded(d, (246, 82, 266, 152), 8, GOLD_LIGHT, None, 0)

    # Золотой козырёк + боковые нащёчники.
    brow_band = [(138, 208), (256, 186), (374, 208), (370, 240), (256, 218), (142, 240)]
    fill_poly(d, brow_band, GOLD, OUTLINE, 6)
    cheek_l = [(140, 224), (188, 236), (194, 354), (148, 330)]
    cheek_r = mirror_x(cheek_l)
    fill_poly(d, cheek_l, STEEL_DARK, OUTLINE, 6)
    fill_poly(d, cheek_r, STEEL_DARK, OUTLINE, 6)
    fill_poly(d, [(152, 238), (174, 246), (178, 342), (156, 324)], GOLD, OUTLINE, 3.5)
    fill_poly(d, mirror_x([(152, 238), (174, 246), (178, 342), (156, 324)]), GOLD, OUTLINE, 3.5)

    # Глаза, нос, уверенный рот.
    draw_vector_eyes(d, 216, 296, 266, eye_w=38, eye_h=40, pupil_r=11, brow_style="stern")
    stroke_poly(d, [(256, 270), (248, 306), (262, 308)], SKIN_SHADE, 5, closed=False)
    stroke_poly(d, [(234, 336), (256, 342), (278, 334)], OUTLINE, 5.5, closed=False)

    return clip_portrait(img)


def portrait_berserker() -> Image.Image:
    # Рыжий викинг-берсерк: изогнутые светлые рога, пышная шевелюра и густая борода.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    # Плечи/мех.
    fill_rounded(d, (88, 376, 424, 520), 58, (128, 68, 46, 255), OUTLINE, 7)

    # Пышная рыжая грива сзади.
    hair_back = (
        cubic_bezier((106, 248), (82, 128), (156, 62), (256, 58))
        + cubic_bezier((256, 58), (356, 62), (430, 128), (406, 248))
        + [(382, 314), (130, 314)]
    )
    fill_poly(d, hair_back, GINGER_DARK, OUTLINE, 7)

    # Голова.
    face = (
        cubic_bezier((152, 192), (152, 122), (360, 122), (360, 192))
        + cubic_bezier((360, 192), (364, 320), (318, 374), (256, 378))
        + cubic_bezier((256, 378), (194, 374), (148, 320), (152, 192))
    )
    fill_poly(d, face, SKIN, OUTLINE, 7)

    # Крупные светлые рога викинга (хорошо читаются на любом фоне).
    for side in (-1, 1):
        bx = 162 if side < 0 else 350
        horn = cubic_bezier((bx, 188), (bx + side * 62, 168), (bx + side * 72, 110), (bx + side * 38, 76))
        horn += cubic_bezier((bx + side * 38, 76), (bx + side * 34, 124), (bx + side * 16, 146), (bx - side * 6, 158))
        fill_poly(d, horn, (246, 232, 198, 255), OUTLINE, 6)
        fill_ellipse(d, (bx - 12 if side < 0 else bx - 4, 150, bx + 4 if side < 0 else bx + 12, 188), GOLD, OUTLINE, 4)

    # Вихры рыжих волос сверху.
    tufts = (
        cubic_bezier((136, 200), (132, 124), (192, 92), (228, 124))
        + cubic_bezier((228, 124), (242, 74), (288, 74), (300, 124))
        + cubic_bezier((300, 124), (336, 92), (384, 130), (376, 200))
        + cubic_bezier((376, 200), (322, 156), (256, 174), (136, 200))
    )
    fill_poly(d, tufts, GINGER, OUTLINE, 6.5)

    # Глаза и густые рыжие брови.
    draw_vector_eyes(d, 212, 300, 238, eye_w=38, eye_h=40, pupil_r=11.5, brow_style="angry")
    fill_rounded(d, (176, 198, 240, 218), 8, GINGER, OUTLINE, 4)
    fill_rounded(d, (272, 198, 336, 218), 8, GINGER, OUTLINE, 4)

    # Пышная борода.
    beard = (
        cubic_bezier((136, 258), (114, 356), (154, 444), (256, 468))
        + cubic_bezier((256, 468), (358, 444), (398, 356), (376, 258))
        + cubic_bezier((376, 258), (344, 306), (296, 300), (256, 308))
        + cubic_bezier((256, 308), (216, 300), (168, 306), (136, 258))
    )
    fill_poly(d, beard, GINGER, OUTLINE, 7)
    fill_poly(d, cubic_bezier((190, 396), (230, 434), (282, 434), (322, 396)) + cubic_bezier((322, 396), (280, 412), (232, 412), (190, 396)), GINGER_LIGHT, None, 0)

    # Усы и зубастый боевой клич.
    stache = (
        cubic_bezier((172, 308), (206, 272), (248, 284), (256, 302))
        + cubic_bezier((256, 302), (264, 284), (306, 272), (340, 308))
        + cubic_bezier((340, 308), (300, 326), (266, 318), (256, 314))
        + cubic_bezier((256, 314), (246, 318), (212, 326), (172, 308))
    )
    fill_poly(d, stache, GINGER_LIGHT, OUTLINE, 5.5)
    fill_rounded(d, (224, 320, 288, 352), 10, (86, 28, 34, 255), OUTLINE, 4.5)
    fill_rounded(d, (232, 322, 280, 332), 3, WHITE, None, 0)
    fill_rounded(d, (236, 340, 276, 349), 3, WHITE, None, 0)

    # Нос.
    fill_ellipse(d, (238, 252, 274, 286), SKIN_SHADE, OUTLINE, 4.5)

    return clip_portrait(img)


def portrait_tank() -> Image.Image:
    # Тяжёлый бронированный джаггернаут: массивные стальные наплечники и глухой шлем.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    # Массивные наплечники.
    fill_ellipse(d, (56, 310, 224, 496), STEEL_DARK, OUTLINE, 7)
    fill_ellipse(d, (288, 310, 456, 496), STEEL_DARK, OUTLINE, 7)
    fill_ellipse(d, (76, 326, 206, 456), STEEL, OUTLINE, 5)
    fill_ellipse(d, (306, 326, 436, 456), STEEL, OUTLINE, 5)
    fill_rounded(d, (130, 360, 382, 510), 48, STEEL_DARK, OUTLINE, 7)
    fill_rounded(d, (164, 326, 348, 396), 24, STEEL, OUTLINE, 6)

    # Купол шлема.
    helm = (
        cubic_bezier((130, 290), (118, 102), (394, 102), (382, 290))
        + cubic_bezier((382, 290), (360, 358), (298, 376), (256, 376))
        + cubic_bezier((256, 376), (214, 376), (152, 358), (130, 290))
    )
    fill_poly(d, helm, STEEL, OUTLINE, 7)
    # Изогнутый блик на куполе шлема.
    hl = (
        cubic_bezier((150, 198), (168, 132), (212, 120), (222, 140))
        + cubic_bezier((222, 140), (194, 150), (172, 174), (164, 204))
    )
    fill_poly(d, hl, STEEL_LIGHT, None, 0)

    # Золотой щиток и Т-визор.
    fill_rounded(d, (236, 108, 276, 356), 12, GOLD, OUTLINE, 5.5)
    fill_rounded(d, (152, 220, 360, 274), 16, (22, 29, 46, 255), OUTLINE, 6)
    fill_rounded(d, (144, 206, 368, 232), 10, GOLD, OUTLINE, 5)

    # Янтарно-золотые глаза в щели визора.
    fill_ellipse(d, (180, 232, 232, 264), GOLD_LIGHT, OUTLINE, 3.5)
    fill_ellipse(d, (280, 232, 332, 264), GOLD_LIGHT, OUTLINE, 3.5)

    for x in (200, 224, 288, 312):
        fill_rounded(d, (x - 5, 300, x + 5, 336), 4, (34, 42, 60, 255), None, 0)

    return clip_portrait(img)


def portrait_reaper() -> Image.Image:
    # Светящийся мятно-голубой череп в тёмном капюшоне.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    hood = (
        cubic_bezier((92, 396), (84, 118), (174, 60), (256, 60))
        + cubic_bezier((256, 60), (338, 60), (428, 118), (420, 396))
        + [(440, 512), (72, 512)]
    )
    fill_poly(d, hood, (34, 44, 70, 255), OUTLINE, 7)
    fill_ellipse(d, (130, 100, 382, 396), (18, 24, 38, 255), None, 0)

    glow = canvas(512, 512)
    gd = ImageDraw.Draw(glow)
    fill_ellipse(gd, (148, 124, 364, 372), (82, 245, 224, 150), None, 0)
    glow = glow.filter(ImageFilter.GaussianBlur(14 * S))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)

    cranium = (
        cubic_bezier((154, 246), (150, 122), (362, 122), (358, 246))
        + cubic_bezier((358, 246), (358, 294), (322, 308), (316, 332))
        + [(308, 382), (204, 382), (196, 332)]
        + cubic_bezier((196, 332), (190, 308), (154, 294), (154, 246))
    )
    fill_poly(d, cranium, (194, 250, 240, 255), OUTLINE, 7)
    fill_ellipse(d, (186, 150, 326, 212), (232, 255, 252, 255), None, 0)

    fill_ellipse(d, (180, 218, 238, 276), OUTLINE, None, 0)
    fill_ellipse(d, (274, 218, 332, 276), OUTLINE, None, 0)
    fill_ellipse(d, (196, 234, 222, 260), (94, 255, 230, 255), None, 0)
    fill_ellipse(d, (290, 234, 316, 260), (94, 255, 230, 255), None, 0)

    fill_poly(d, [(256, 274), (236, 314), (276, 314)], OUTLINE, None, 0)
    stroke_poly(d, [(210, 344), (302, 344)], OUTLINE, 5.5, closed=False)
    for zx in (224, 245, 267, 288):
        stroke_poly(d, [(zx, 330), (zx, 370)], OUTLINE, 4.5, closed=False)

    return clip_portrait(img)


def portrait_ice_mage() -> Image.Image:
    # Ледяной маг: голубой заострённый капюшон, глубокая тень, острые светящиеся глаза.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    fill_rounded(d, (88, 360, 424, 520), 60, (54, 148, 238, 255), OUTLINE, 7)

    hood = (
        cubic_bezier((112, 356), (92, 220), (156, 122), (256, 62))
        + cubic_bezier((256, 62), (356, 122), (420, 220), (400, 356))
        + cubic_bezier((400, 356), (344, 404), (168, 404), (112, 356))
    )
    fill_poly(d, hood, (108, 196, 255, 255), OUTLINE, 7)

    rim = (
        cubic_bezier((138, 340), (120, 226), (176, 144), (256, 98))
        + cubic_bezier((256, 98), (336, 144), (392, 226), (374, 340))
        + cubic_bezier((374, 340), (326, 376), (186, 376), (138, 340))
    )
    fill_poly(d, rim, (164, 226, 255, 255), OUTLINE, 5.5)

    inner_hood = (
        cubic_bezier((158, 326), (144, 234), (192, 166), (256, 130))
        + cubic_bezier((256, 130), (320, 166), (368, 234), (354, 326))
        + cubic_bezier((354, 326), (314, 358), (198, 358), (158, 326))
    )
    fill_poly(d, inner_hood, (18, 28, 54, 255), OUTLINE, 5)

    # Острые светящиеся глаза под лёгким наклоном.
    for side in (-1, 1):
        cx = 256 + side * 42
        dy = side * -6
        eye = cubic_bezier((cx - 26, 254 + dy), (cx - 10, 238), (cx + 12, 240), (cx + 26, 256 - dy))
        eye += cubic_bezier((cx + 26, 256 - dy), (cx + 10, 274), (cx - 12, 274), (cx - 26, 254 + dy))
        fill_poly(d, eye, WHITE, None, 0)
        fill_ellipse(d, (cx - 10, 246, cx + 10, 266), (152, 236, 255, 255), None, 0)

    fill_poly(d, [(172, 366), (256, 412), (340, 366), (308, 434), (256, 456), (204, 434)], (176, 236, 255, 255), OUTLINE, 5.5)

    return clip_portrait(img)


def portrait_bomber() -> Image.Image:
    # Гоблин-подрывник в оранжевом шлеме и золотых очках-гогглах с бомбочкой в углу.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    fill_rounded(d, (92, 374, 420, 520), 56, (108, 66, 48, 255), OUTLINE, 7)
    fill_rounded(d, (132, 392, 380, 520), 40, (226, 122, 42, 255), OUTLINE, 6)

    ear_l = [(158, 244), (72, 206), (92, 268), (156, 288)]
    ear_r = mirror_x(ear_l)
    fill_poly(d, ear_l, (102, 198, 78, 255), OUTLINE, 6.5)
    fill_poly(d, ear_r, (102, 198, 78, 255), OUTLINE, 6.5)

    face = (
        cubic_bezier((150, 210), (150, 120), (362, 120), (362, 210))
        + cubic_bezier((362, 210), (364, 326), (318, 376), (256, 380))
        + cubic_bezier((256, 380), (194, 376), (148, 326), (150, 210))
    )
    fill_poly(d, face, (112, 212, 86, 255), OUTLINE, 7)

    cap = (
        cubic_bezier((144, 214), (138, 102), (374, 102), (368, 214))
        + cubic_bezier((368, 214), (312, 192), (200, 192), (144, 214))
    )
    fill_poly(d, cap, GINGER, OUTLINE, 6.5)

    for gx in (206, 306):
        fill_ellipse(d, (gx - 48, 178, gx + 48, 266), GOLD, OUTLINE, 6)
        fill_ellipse(d, (gx - 34, 192, gx + 34, 252), WHITE, OUTLINE, 4.5)
        fill_ellipse(d, (gx - 12, 210, gx + 12, 234), OUTLINE, None, 0)
        fill_ellipse(d, (gx - 9, 212, gx - 1, 220), WHITE, None, 0)
    fill_rounded(d, (242, 214, 270, 232), 4, GOLD_DARK, OUTLINE, 3.5)

    fill_ellipse(d, (238, 264, 274, 296), (86, 176, 66, 255), OUTLINE, 4.5)
    mouth_p = (
        cubic_bezier((192, 306), (224, 318), (288, 318), (320, 306))
        + cubic_bezier((320, 306), (306, 360), (206, 360), (192, 306))
    )
    fill_poly(d, mouth_p, (82, 32, 38, 255), OUTLINE, 5.5)
    fill_poly(d, [(206, 310), (224, 314), (215, 336)], WHITE, OUTLINE, 2.5)
    fill_poly(d, [(288, 314), (306, 310), (297, 336)], WHITE, OUTLINE, 2.5)

    # Маленькая зажжённая бомбочка справа внизу.
    fill_ellipse(d, (338, 386, 424, 472), (42, 48, 66, 255), OUTLINE, 5.5)
    fill_ellipse(d, (354, 400, 376, 422), (120, 134, 162, 255), None, 0)
    stroke_poly(d, [(386, 386), (398, 360), (414, 354)], GOLD, 5, closed=False)
    fill_ellipse(d, (404, 342, 426, 364), GOLD_LIGHT, OUTLINE, 2.5)

    return clip_portrait(img)


def portrait_monk() -> Image.Image:
    # Монах-целитель: спокойный уверенный взгляд, золотая точка мудрости, чётки.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    fill_rounded(d, (90, 370, 422, 520), 60, (230, 146, 52, 255), OUTLINE, 7)
    fill_poly(d, [(180, 370), (256, 444), (332, 370), (312, 460), (200, 460)], (248, 240, 220, 255), OUTLINE, 5.5)

    fill_ellipse(d, (124, 224, 172, 294), SKIN, OUTLINE, 6)
    fill_ellipse(d, (340, 224, 388, 294), SKIN, OUTLINE, 6)

    head = (
        cubic_bezier((152, 206), (152, 92), (360, 92), (360, 206))
        + cubic_bezier((360, 206), (360, 326), (316, 378), (256, 382))
        + cubic_bezier((256, 382), (196, 378), (152, 326), (152, 206))
    )
    fill_poly(d, head, SKIN, OUTLINE, 7)
    fill_ellipse(d, (202, 114, 286, 152), (255, 232, 212, 210), None, 0)

    draw_vector_eyes(d, 212, 300, 246, eye_w=38, eye_h=38, pupil_r=11, brow_style="stern")
    fill_ellipse(d, (245, 176, 267, 198), GOLD, OUTLINE, 3.5)
    stroke_poly(d, [(256, 256), (250, 290), (262, 292)], SKIN_SHADE, 5, closed=False)
    stroke_poly(d, [(228, 326), (256, 338), (284, 326)], OUTLINE, 5.5, closed=False)

    for i in range(9):
        ang = math.radians(196 + i * 18.5)
        bx = 256 + math.cos(ang) * 102
        by = 418 + math.sin(ang) * 32
        fill_ellipse(d, (bx - 13, by - 13, bx + 13, by + 13), GREEN if i % 2 == 0 else GOLD, OUTLINE, 3.5)

    return clip_portrait(img)


def portrait_vampire() -> Image.Image:
    # Вампир: бледная кожа, мыс волос, высокий воротник с алой подкладкой, клыкастая ухмылка.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    PALE_LAV = (224, 218, 240, 255)
    collar = [(76, 480), (96, 294), (176, 334), (336, 334), (416, 294), (436, 480)]
    fill_poly(d, collar, (36, 32, 56, 255), OUTLINE, 7)
    fill_poly(d, [(106, 314), (174, 348), (156, 460), (96, 460)], RED_DARK, OUTLINE, 4)
    fill_poly(d, mirror_x([(106, 314), (174, 348), (156, 460), (96, 460)]), RED_DARK, OUTLINE, 4)
    fill_poly(d, [(140, 412), (372, 412), (402, 516), (110, 516)], RED, OUTLINE, 6)

    ear_l = [(154, 224), (90, 178), (124, 260), (158, 274)]
    fill_poly(d, ear_l, PALE_LAV, OUTLINE, 6)
    fill_poly(d, mirror_x(ear_l), PALE_LAV, OUTLINE, 6)

    face = (
        cubic_bezier((156, 200), (156, 122), (356, 122), (356, 200))
        + cubic_bezier((356, 200), (356, 312), (308, 370), (256, 380))
        + cubic_bezier((256, 380), (204, 370), (156, 312), (156, 200))
    )
    fill_poly(d, face, PALE_LAV, OUTLINE, 7)

    hair = (
        cubic_bezier((142, 214), (136, 98), (218, 76), (256, 94))
        + cubic_bezier((256, 94), (294, 76), (376, 98), (370, 214))
        + [(344, 186), (304, 152), (256, 204), (208, 152), (168, 186)]
    )
    fill_poly(d, hair, (26, 28, 48, 255), OUTLINE, 6.5)

    draw_vector_eyes(d, 214, 298, 248, eye_w=38, eye_h=38, pupil_r=11, brow_style="smirk")

    stroke_poly(d, [(256, 256), (249, 288), (262, 292)], (188, 180, 208, 255), 4.5, closed=False)
    smile = (
        cubic_bezier((212, 314), (236, 326), (276, 326), (300, 314))
        + cubic_bezier((300, 314), (288, 344), (224, 344), (212, 314))
    )
    fill_poly(d, smile, (84, 30, 42, 255), OUTLINE, 5)
    fill_poly(d, [(224, 318), (238, 319), (231, 338)], WHITE, OUTLINE, 2.2)
    fill_poly(d, [(274, 319), (288, 318), (281, 338)], WHITE, OUTLINE, 2.2)

    return clip_portrait(img)


def portrait_golem() -> Image.Image:
    # Каменный голем: угловатая гранитная голова, светящиеся голубые руны и золотые вставки.
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    # Каменные наплечники.
    fill_poly(d, [(70, 520), (104, 360), (256, 330), (408, 360), (442, 520)], (126, 138, 156, 255), OUTLINE, 7)

    # Массивная гранёная каменная голова.
    head = [(164, 114), (348, 114), (386, 216), (362, 344), (294, 392), (218, 392), (150, 344), (126, 216)]
    fill_poly(d, head, (164, 178, 196, 255), OUTLINE, 7)
    # Светлый скос сверху.
    fill_poly(d, [(172, 122), (340, 122), (356, 176), (156, 176)], (194, 206, 222, 255), None, 0)

    # Голубые рунические трещины + тёмные сколы.
    for pts in [
        [(160, 156), (206, 198), (194, 232)],
        [(352, 156), (306, 198), (318, 232)],
        [(256, 122), (256, 170)],
    ]:
        stroke_poly(d, pts, (88, 220, 255, 255), 5.5, closed=False)

    # Высеченные брови и светящиеся голубые/золотые глаза.
    fill_rounded(d, (168, 214, 238, 256), 10, (24, 32, 48, 255), OUTLINE, 4.5)
    fill_rounded(d, (274, 214, 344, 256), 10, (24, 32, 48, 255), OUTLINE, 4.5)
    fill_ellipse(d, (186, 222, 222, 248), (112, 232, 255, 255), None, 0)
    fill_ellipse(d, (290, 222, 326, 248), (112, 232, 255, 255), None, 0)

    # Мощная нижняя челюсть.
    fill_poly(d, [(194, 316), (318, 316), (304, 362), (208, 362)], (72, 84, 102, 255), OUTLINE, 5.5)
    stroke_poly(d, [(256, 318), (256, 360)], OUTLINE, 4.5, closed=False)

    # Немного зелёного мха на камне.
    fill_ellipse(d, (132, 296, 178, 326), (82, 182, 98, 255), OUTLINE, 3.5)
    fill_ellipse(d, (336, 146, 378, 176), (82, 182, 98, 255), OUTLINE, 3.5)

    return clip_portrait(img)


def portrait_wraith() -> Image.Image:
    # Как фиолетовый призрак/теневой маг на референсе (справа вверху): фиолетовый капюшон и ярко-жёлтые горящие глаза в кромешной тени!
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)

    VIOLET = (108, 76, 182, 255)
    VIOLET_DARK = (62, 42, 114, 255)
    VIOLET_LIGHT = (146, 112, 224, 255)

    # Мантия.
    fill_rounded(d, (88, 356, 424, 520), 60, VIOLET_DARK, OUTLINE, 7)

    # Острый изогнутый капюшон.
    hood = (
        cubic_bezier((104, 356), (86, 206), (154, 108), (268, 62))
        + cubic_bezier((268, 62), (242, 102), (398, 166), (408, 356))
        + cubic_bezier((408, 356), (344, 404), (168, 404), (104, 356))
    )
    fill_poly(d, hood, VIOLET, OUTLINE, 7)

    # Светлая фиолетовая кайма капюшона.
    rim = (
        cubic_bezier((132, 344), (118, 220), (176, 144), (256, 102))
        + cubic_bezier((256, 102), (336, 144), (394, 220), (380, 344))
        + cubic_bezier((380, 344), (324, 380), (188, 380), (132, 344))
    )
    fill_poly(d, rim, VIOLET_LIGHT, OUTLINE, 5.5)

    # Кромешная тень внутри капюшона.
    void = (
        cubic_bezier((152, 330), (140, 230), (190, 164), (256, 134))
        + cubic_bezier((256, 134), (322, 164), (372, 230), (360, 330))
        + cubic_bezier((360, 330), (310, 360), (202, 360), (152, 330))
    )
    fill_poly(d, void, (20, 16, 36, 255), OUTLINE, 5)

    # Горящие жёлто-золотые глаза (как на референсе!).
    for side in (-1, 1):
        cx = 256 + side * 42
        tilt = side * -12
        eye = cubic_bezier((cx - 26, 248 + tilt * 0.5), (cx - 10, 230), (cx + 12, 234), (cx + 26, 254 - tilt * 0.5))
        eye += cubic_bezier((cx + 26, 254 - tilt * 0.5), (cx + 10, 272), (cx - 12, 270), (cx - 26, 248 + tilt * 0.5))
        fill_poly(d, eye, GOLD, None, 0)
        fill_ellipse(d, (cx - 10, 242, cx + 10, 260), GOLD_LIGHT, None, 0)

    return clip_portrait(img)


PORTRAITS = {
    "paladin": portrait_paladin,
    "berserker": portrait_berserker,
    "tank": portrait_tank,
    "reaper": portrait_reaper,
    "ice_mage": portrait_ice_mage,
    "bomber": portrait_bomber,
    "monk": portrait_monk,
    "vampire": portrait_vampire,
    "golem": portrait_golem,
    "wraith": portrait_wraith,
}


def generate_portraits() -> None:
    UNITS.mkdir(parents=True, exist_ok=True)
    for name, fn in PORTRAITS.items():
        img = fn()
        img.save(UNITS / f"{name}.png", format="PNG", optimize=True)

    # Превью-таблица: сырые портреты + внутри синей/красной фишки!
    blue_chip = Image.open(SPRITES / "blue_platform.png").convert("RGBA")
    red_chip = Image.open(SPRITES / "red_platform.png").convert("RGBA")
    sheet = Image.new("RGBA", (5 * 260, 4 * 260), FLOOR)
    for i, name in enumerate(PORTRAITS.keys()):
        p = Image.open(UNITS / f"{name}.png").convert("RGBA")
        col, row = i % 5, i // 5
        sheet.alpha_composite(p, (col * 260 + 2, row * 260 + 2))
        chip = (blue_chip if i % 2 == 0 else red_chip).resize((256, 256), Image.Resampling.LANCZOS)
        tok = p.resize((198, 198), Image.Resampling.LANCZOS)
        cell = chip.copy()
        cell.alpha_composite(tok, (29, 29))
        sheet.alpha_composite(cell, (col * 260 + 2, (row + 2) * 260 + 2))
    sheet.save(ROOT / "art" / "portraits_preview.png")
    print("portraits ok")


if __name__ == "__main__":
    SPRITES.mkdir(parents=True, exist_ok=True)
    generate_arenas()
    generate_chips_and_fx()
    generate_portraits()

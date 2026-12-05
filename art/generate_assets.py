#!/usr/bin/env python3
"""Генератор векторных ассетов Smash Arena.

Рисует плоские 2D-ассеты в палитре из арт-библии:
- арена-восьмиугольник на голубом небе;
- фишки команд;
- портреты 10 героев;
- HUD-панели, кнопка паузы, кольца HP/уровня.

Запуск из корня репозитория:
    python art/generate_assets.py
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "Smash Arena" / "assets"
SPRITES = ASSETS / "sprites"
UNITS = SPRITES / "units"

OUTLINE = (18, 24, 38, 255)          # #121826
INK = (18, 24, 38, 255)
SKY = (62, 168, 255, 255)            # #3EA8FF
SKY_LIGHT = (124, 204, 255, 255)
FLOOR = (236, 229, 216, 255)         # #ECE5D8
FLOOR_DARK = (213, 203, 184, 255)    # #D5CBB8
BORDER = (199, 184, 165, 255)        # #C7B8A5
GOLD = (245, 184, 46, 255)           # #F5B82E
BLUE = (45, 112, 246, 255)           # #2D70F6
BLUE_LIGHT = (99, 164, 255, 255)     # #63A4FF
RED = (246, 58, 45, 255)             # #F63A2D
RED_LIGHT = (255, 120, 110, 255)     # #FF786E
GREEN = (55, 214, 91, 255)           # #37D65B
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

S = 4  # supersampling


def canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w * S, h * S), TRANSPARENT)


def finish(img: Image.Image, w: int, h: int) -> Image.Image:
    return img.resize((w, h), Image.LANCZOS)


def scaled(values):
    return tuple(int(v * S) for v in values)


def ellipse(draw: ImageDraw.ImageDraw, box, fill, outline=None, width=3):
    draw.ellipse(scaled(box), fill=fill, outline=outline, width=int(width * S))


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=3):
    draw.rounded_rectangle(scaled(box), radius=int(radius * S), fill=fill,
                           outline=outline, width=int(width * S))


def polygon(draw: ImageDraw.ImageDraw, points, fill, outline=None, width=3):
    draw.polygon([(int(x * S), int(y * S)) for x, y in points], fill=fill)
    if outline:
        draw.line([(int(x * S), int(y * S)) for x, y in points + [points[0]]],
                  fill=outline, width=int(width * S), joint="curve")


def line(draw: ImageDraw.ImageDraw, points, fill, width=3):
    draw.line([(int(x * S), int(y * S)) for x, y in points], fill=fill,
              width=int(width * S), joint="curve")


def soft_shadow(size, offset=(0, 14), blur=18, alpha=55):
    w, h = size
    layer = Image.new("RGBA", (w * S, h * S), TRANSPARENT)
    d = ImageDraw.Draw(layer)
    d.ellipse(scaled((w * 0.10, h * 0.14, w * 0.90, h * 0.88)), fill=(0, 0, 0, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S // 4))
    out = Image.new("RGBA", (w * S, h * S), TRANSPARENT)
    out.alpha_composite(layer, (offset[0] * S, offset[1] * S))
    return out


# ---------------------------------------------------------------------------
# Arena
# ---------------------------------------------------------------------------

def draw_cloud(draw, cx, cy, scale, alpha):
    color = (255, 255, 255, alpha)
    for dx, dy, rx, ry in [
        (-0.9, 0.15, 0.95, 0.46), (-0.25, -0.18, 1.10, 0.62),
        (0.55, 0.05, 0.86, 0.48), (0.05, 0.24, 1.35, 0.40),
    ]:
        ellipse(draw, (cx + dx * scale - rx * scale, cy + dy * scale - ry * scale,
                       cx + dx * scale + rx * scale, cy + dy * scale + ry * scale),
                color)


def generate_arena() -> None:
    W, H = 768, 1365
    # Фон прозрачный: небо и облака рисует отдельный слой entities/sky.
    img = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    d = ImageDraw.Draw(img)

    # Тень под ареной.
    shadow = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    sd = ImageDraw.Draw(shadow)
    sd.polygon([(160 * S, 205 * S), (608 * S, 205 * S), (716 * S, 305 * S),
                (716 * S, 1085 * S), (608 * S, 1185 * S), (160 * S, 1185 * S),
                (52 * S, 1085 * S), (52 * S, 305 * S)], fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18 * S))
    img.alpha_composite(shadow, (0, 16 * S))

    # Внешний контур и каменный борт.
    outer = [(150, 192), (618, 192), (726, 296), (726, 1072),
             (618, 1176), (150, 1176), (42, 1072), (42, 296)]
    inner = [(168, 222), (600, 222), (694, 310), (694, 1056),
             (600, 1146), (168, 1146), (74, 1056), (74, 310)]
    floor = [(186, 250), (582, 250), (664, 326), (664, 1040),
             (582, 1122), (186, 1122), (104, 1040), (104, 326)]

    d = ImageDraw.Draw(img)
    polygon(d, outer, OUTLINE, OUTLINE, 5)
    polygon(d, [(x - 6, y - 6) for x, y in outer], BORDER, None)
    polygon(d, inner, BORDER, OUTLINE, 5)
    polygon(d, [(x + 6, y + 6) for x, y in inner], BORDER, None)

    # Мягкая внутренняя тень по краю пола.
    floor_layer = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    fd = ImageDraw.Draw(floor_layer)
    polygon(fd, floor, FLOOR, None)
    img.alpha_composite(floor_layer)

    inner_shadow = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    isd = ImageDraw.Draw(inner_shadow)
    polygon(isd, floor, (0, 0, 0, 70), None)
    inner_shadow = inner_shadow.filter(ImageFilter.GaussianBlur(12 * S))
    mask = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(int(x * S), int(y * S)) for x, y in floor], fill=255)
    md.polygon([(int((x + 14) * S), int((y + 14) * S)) for x, y in floor], fill=0)
    img.paste(inner_shadow, (0, 0), Image.composite(inner_shadow.split()[3], Image.new("L", img.size, 0), mask))

    # Каменные плиты и крапины.
    random.seed(7)
    detail = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    dd = ImageDraw.Draw(detail)
    for _ in range(46):
        x = random.uniform(135, 655)
        y = random.uniform(300, 1070)
        rx = random.uniform(10, 34)
        ry = random.uniform(5, 17)
        c = random.choice([(255, 255, 255, 26), (190, 176, 153, 30), (250, 244, 234, 40)])
        dd.ellipse(scaled((x - rx, y - ry, x + rx, y + ry)), fill=c)
    for _ in range(12):
        x = random.uniform(150, 640)
        y = random.uniform(310, 1080)
        pts = [(x, y)]
        for _ in range(3):
            x += random.uniform(-30, 30)
            y += random.uniform(-18, 18)
            pts.append((x, y))
        line(dd, pts, (190, 178, 158, 45), 2)
    img.alpha_composite(detail)

    # Центральный геометрический знак.
    cx, cy = 384, 682
    mark = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    md = ImageDraw.Draw(mark)
    md.ellipse(scaled((cx - 188, cy - 188, cx + 188, cy + 188)), outline=(205, 193, 174, 180), width=4 * S)
    md.ellipse(scaled((cx - 154, cy - 154, cx + 154, cy + 154)), outline=(213, 203, 184, 120), width=2 * S)
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 176 if i % 2 == 0 else 72
        star.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    md.line([(int(x * S), int(y * S)) for x, y in star + [star[0]]], fill=(205, 193, 174, 120), width=3 * S)
    md.ellipse(scaled((cx - 44, cy - 44, cx + 44, cy + 44)), outline=(205, 193, 174, 140), width=3 * S)
    img.alpha_composite(mark)

    # Боковые колонны/борта.
    for side in (0, 1):
        for y in (370, 640, 910):
            x = 44 if side == 0 else 724
            box = (x - 14, y - 26, x + 14, y + 26)
            ellipse(d, scaled(box), BORDER, OUTLINE, 4)
            ellipse(d, scaled((box[0] + 5, box[1] + 5, box[2] - 5, box[3] - 12)),
                    (222, 211, 194, 255), None)

    # Пара камешков у арены.
    for x, y, r in [(110, 1188, 15), (650, 1180, 11), (92, 330, 9)]:
        ellipse(d, scaled((x - r, y - r, x + r, y + r)), (199, 184, 165, 255), OUTLINE, 3)

    finish(img, W, H).save(SPRITES / "arena_1.png")
    print("arena_1.png")


# ---------------------------------------------------------------------------
# Chips / platform / rings
# ---------------------------------------------------------------------------

def generate_platforms() -> None:
    for name, color, light in [
        ("blue_platform", BLUE, BLUE_LIGHT),
        ("red_platform", RED, RED_LIGHT),
    ]:
        img = canvas(128, 128)
        d = ImageDraw.Draw(img)
        ellipse(d, (6, 6, 122, 122), OUTLINE, None)
        ellipse(d, (12, 12, 116, 116), color, OUTLINE, 4)
        # Внутренняя тень и верхний блик.
        ellipse(d, (20, 22, 108, 110), light, None)
        # Полупрозрачный верхний блик, а не «дырка» в центре фишки.
        ellipse(d, (26, 28, 102, 76), (255, 255, 255, 55), None)
        d.arc(scaled((26, 26, 102, 102)), 205, 335, fill=(255, 255, 255, 120), width=int(5 * S))
        d.arc(scaled((24, 24, 104, 104)), 205, 335, fill=(255, 255, 255, 80), width=int(3 * S))
        # Тёмный нижний край для объёма.
        d.arc(scaled((18, 18, 110, 110)), 20, 160, fill=(0, 0, 0, 55), width=int(4 * S))
        finish(img, 128, 128).save(SPRITES / f"{name}.png")
        print(f"{name}.png")


def generate_rings() -> None:
    # Активная аура (белая, тонируется в коде).
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    for inset, alpha, width in [(8, 40, 5), (13, 90, 3)]:
        d.ellipse(scaled((inset, inset, 128 - inset, 128 - inset)),
                  outline=(255, 255, 255, alpha), width=int(width * S))
    glow = img.filter(ImageFilter.GaussianBlur(4 * S))
    finish(glow, 128, 128).save(SPRITES / "path59.png")

    # Золотая аура уровня.
    img = Image.new("RGBA", (128 * S, 128 * S), TRANSPARENT)
    d = ImageDraw.Draw(img)
    d.ellipse(scaled((10, 10, 118, 118)), fill=(255, 214, 92, 30))
    d.ellipse(scaled((16, 16, 112, 112)), outline=(255, 214, 92, 120), width=5 * S)
    img = img.filter(ImageFilter.GaussianBlur(3 * S))
    finish(img, 128, 128).save(SPRITES / "level_aura.png")

    # Кольцо для GUI-очереди: белое, чтобы тонировать в синий/красный.
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    ellipse(d, (6, 6, 122, 122), WHITE, OUTLINE, 5)
    ellipse(d, (14, 14, 114, 114), (235, 239, 247, 255), None)
    d.arc(scaled((22, 22, 106, 106)), 205, 335, fill=(255, 255, 255, 190), width=int(6 * S))
    finish(img, 128, 128).save(SPRITES / "chip_ring.png")
    print("rings")


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

def generate_hud() -> None:
    # Тёмная скруглённая панель для верхней/нижней полосы.
    img = canvas(192, 96)
    d = ImageDraw.Draw(img)
    rounded(d, (4, 4, 188, 92), 26, (25, 34, 54, 255), OUTLINE, 4)
    rounded(d, (10, 9, 182, 87), 22, (34, 46, 72, 255), None)
    line(d, [(28, 14), (164, 14)], (78, 100, 146, 190), 3)
    finish(img, 192, 96).save(SPRITES / "hud_bar.png")

    # Кнопка паузы.
    img = canvas(96, 96)
    d = ImageDraw.Draw(img)
    rounded(d, (5, 5, 91, 91), 22, (25, 34, 54, 255), OUTLINE, 4)
    rounded(d, (11, 11, 85, 85), 18, (36, 49, 78, 255), None)
    rounded(d, (29, 24, 41, 72), 4, WHITE, None)
    rounded(d, (55, 24, 67, 72), 4, WHITE, None)
    finish(img, 96, 96).save(SPRITES / "pause_btn.png")

    # Пресет-фон меню: небо + облака + силуэт арены.
    W, H = 1474, 1067
    img = Image.new("RGBA", (W * S, H * S), (59, 157, 242, 255))
    d = ImageDraw.Draw(img)
    for y in range(H * S):
        t = y / (H * S)
        d.line([(0, y), (W * S, y)],
               fill=(int(59 + 40 * t), int(157 + 35 * t), int(242 + 10 * t), 255))
    cloud_layer = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    cd = ImageDraw.Draw(cloud_layer)
    for cx, cy, sc, a in [(180, 160, 110, 140), (1180, 200, 130, 120), (700, 120, 80, 100)]:
        draw_cloud(cd, cx, cy, sc, a)
    cloud_layer = cloud_layer.filter(ImageFilter.GaussianBlur(10 * S))
    img.alpha_composite(cloud_layer)
    # Тёмная виньетка снизу.
    vign = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    vd = ImageDraw.Draw(vign)
    vd.rectangle(scaled((0, H - 260, W, H)), fill=(15, 22, 38, 80))
    vign = vign.filter(ImageFilter.GaussianBlur(30 * S))
    img.alpha_composite(vign)
    finish(img, W, H).save(SPRITES / "background.png")
    print("hud")


# ---------------------------------------------------------------------------
# Hero portraits
# ---------------------------------------------------------------------------

SKIN = (246, 201, 168, 255)
SKIN_SHADE = (224, 165, 127, 255)
SKIN_DARK = (141, 90, 59, 255)
PALE = (232, 227, 242, 255)
IRON = (176, 192, 214, 255)
IRON_DARK = (120, 139, 164, 255)
HAIR = (72, 45, 35, 255)
BEARD_ORANGE = (232, 117, 43, 255)
BEARD_BROWN = (139, 74, 47, 255)
HOOD_BLUE = (45, 112, 246, 255)
HOOD_DARK = (34, 52, 88, 255)
PURPLE = (107, 75, 255, 255)
RED_EYE = (255, 71, 87, 255)
CYAN = (127, 232, 255, 255)
STONE = (160, 174, 193, 255)


def head_base(d, fill=SKIN, shade=SKIN_SHADE, ears=True):
    # Плечи.
    rounded(d, (104, 382, 408, 520), 60, HOOD_DARK, OUTLINE, 4)
    ellipse(d, (190, 350, 322, 458), fill, OUTLINE, 5)
    # Голова.
    ellipse(d, (142, 94, 370, 390), fill, OUTLINE, 6)
    # Тень на щеке.
    d.arc(scaled((160, 150, 354, 390)), 20, 160, fill=shade, width=int(10 * S))
    if ears:
        ellipse(d, (122, 220, 172, 292), fill, OUTLINE, 5)
        ellipse(d, (340, 220, 390, 292), fill, OUTLINE, 5)
        d.arc(scaled((136, 238, 158, 274)), 90, 270, fill=shade, width=4 * S)
        d.arc(scaled((354, 238, 376, 274)), 90, 270, fill=shade, width=4 * S)


def eyes(d, left=(204, 226), right=(290, 226), eye=(255, 255, 255, 255),
         pupil=(18, 24, 38, 255), angry=False, glow=None, size=1.0):
    for ex in (left[0], right[0]):
        w, h = 38 * size, 30 * size
        ellipse(d, (ex - w / 2, left[1] - h / 2, ex + w / 2, left[1] + h / 2), eye, OUTLINE, 3)
        pr = 12 * size
        ellipse(d, (ex - pr, left[1] - pr, ex + pr, left[1] + pr), glow or pupil, None)
        if glow:
            ellipse(d, (ex - pr * 0.55, left[1] - pr * 0.55, ex + pr * 0.55, left[1] + pr * 0.55), WHITE, None)
        else:
            ellipse(d, (ex - pr * 0.35, left[1] - pr * 0.35, ex + pr * 0.35, left[1] + pr * 0.35),
                    (255, 255, 255, 230), None)
    if angry:
        line(d, [(left[0] - 22, left[1] - 30), (left[0] + 22, left[1] - 18)], OUTLINE, 5)
        line(d, [(right[0] + 22, right[1] - 30), (right[0] - 22, right[1] - 18)], OUTLINE, 5)


def mouth(d, y=320, w=60, open=False, color=(80, 40, 40, 255)):
    if open:
        ellipse(d, (256 - w / 2, y - 10, 256 + w / 2, y + 20), color, OUTLINE, 3)
    else:
        d.arc(scaled((256 - w / 2, y - 8, 256 + w / 2, y + 18)), 20, 160, fill=OUTLINE, width=5 * S)


def portrait_paladin():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    # Плащ/плечи.
    rounded(d, (92, 374, 420, 520), 58, (33, 78, 166, 255), OUTLINE, 5)
    polygon(d, [(104, 420), (408, 420), (430, 520), (82, 520)], BLUE, OUTLINE, 4)
    # Шея и лицо.
    ellipse(d, (198, 332, 314, 430), SKIN, OUTLINE, 5)
    ellipse(d, (146, 112, 366, 382), SKIN, OUTLINE, 6)
    # Шлем-купол.
    d.pieslice(scaled((130, 80, 382, 340)), 180, 360, fill=IRON, outline=OUTLINE, width=6 * S)
    rounded(d, (150, 230, 362, 292), 18, IRON, OUTLINE, 5)
    # Видимая часть лица.
    polygon(d, [(180, 230), (332, 230), (310, 330), (256, 356), (202, 330)], SKIN, OUTLINE, 4)
    # Плюмаж.
    for i, x in enumerate(range(228, 300, 18)):
        ellipse(d, (x - 14, 46 + abs(i - 1) * 4, x + 18, 124), BLUE if i % 2 == 0 else BLUE_LIGHT, OUTLINE, 3)
    # Глаза.
    eyes(d, (214, 262), (298, 262), size=0.76)
    # Нос и рот.
    line(d, [(256, 268), (248, 310), (266, 312)], SKIN_SHADE, 5)
    mouth(d, 326, 34)
    # Золотые заклёпки и крест на груди.
    for x, y in [(174, 245), (338, 245), (256, 196)]:
        ellipse(d, (x - 10, y - 10, x + 10, y + 10), GOLD, OUTLINE, 3)
    rounded(d, (386, 434, 454, 474), 8, GOLD, OUTLINE, 4)
    rounded(d, (410, 414, 430, 494), 5, GOLD, OUTLINE, 4)
    return finish(img, 256, 256)


def portrait_berserker():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    rounded(d, (100, 380, 412, 520), 58, (118, 57, 43, 255), OUTLINE, 5)
    polygon(d, [(106, 434), (406, 434), (436, 520), (76, 520)], BEARD_ORANGE, OUTLINE, 4)
    ellipse(d, (150, 100, 362, 386), SKIN, OUTLINE, 6)
    # Борода.
    polygon(d, [(150, 260), (362, 260), (348, 420), (256, 468), (164, 420)], BEARD_ORANGE, OUTLINE, 5)
    d.arc(scaled((180, 290, 332, 430)), 20, 160, fill=(255, 196, 120, 180), width=8 * S)
    # Усы.
    ellipse(d, (198, 300, 258, 348), BEARD_ORANGE, OUTLINE, 4)
    ellipse(d, (254, 300, 314, 348), BEARD_ORANGE, OUTLINE, 4)
    # Рогатый шлем.
    d.pieslice(scaled((144, 82, 368, 300)), 180, 360, fill=(118, 79, 56, 255), outline=OUTLINE, width=6 * S)
    rounded(d, (158, 220, 354, 264), 16, (94, 62, 47, 255), OUTLINE, 4)
    for side in (-1, 1):
        base_x = 158 if side < 0 else 354
        tip_x = base_x + side * 72
        polygon(d, [(base_x, 190), (tip_x, 118), (base_x + side * 18, 230)],
                (238, 226, 198, 255), OUTLINE, 5)
    # Глаза и брови.
    eyes(d, (214, 250), (298, 250), size=0.9, angry=True)
    mouth(d, 352, 40, open=True)
    # Металлические заклёпки.
    for x in (180, 332):
        ellipse(d, (x - 9, 238 - 9, x + 9, 238 + 9), GOLD, OUTLINE, 3)
    return finish(img, 256, 256)


def portrait_tank():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    rounded(d, (86, 372, 426, 520), 60, (70, 59, 54, 255), OUTLINE, 5)
    ellipse(d, (134, 92, 378, 388), SKIN, OUTLINE, 6)
    # Огромная борода.
    polygon(d, [(138, 238), (374, 238), (358, 444), (256, 492), (154, 444)], BEARD_BROWN, OUTLINE, 6)
    d.arc(scaled((176, 286, 336, 440)), 20, 160, fill=(196, 128, 88, 150), width=10 * S)
    # Шлем.
    d.pieslice(scaled((128, 72, 384, 300)), 180, 360, fill=IRON_DARK, outline=OUTLINE, width=6 * S)
    rounded(d, (144, 206, 368, 260), 18, IRON, OUTLINE, 5)
    # Рога.
    for side in (-1, 1):
        bx = 152 if side < 0 else 360
        polygon(d, [(bx, 190), (bx + side * 86, 96), (bx + side * 18, 238)],
                (236, 226, 202, 255), OUTLINE, 6)
    # Глаза.
    eyes(d, (210, 236), (302, 236), size=0.78, angry=True)
    mouth(d, 382, 52, open=True)
    # Заклёпки.
    for x in (174, 338):
        ellipse(d, (x - 10, 224 - 10, x + 10, 224 + 10), GOLD, OUTLINE, 3)
    return finish(img, 256, 256)


def portrait_reaper():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    # Плащ.
    polygon(d, [(86, 520), (116, 330), (396, 330), (426, 520)], (31, 40, 61, 255), OUTLINE, 5)
    # Капюшон.
    ellipse(d, (112, 52, 400, 412), (27, 35, 54, 255), OUTLINE, 6)
    ellipse(d, (150, 98, 362, 382), (19, 25, 38, 255), None)
    # Череп.
    ellipse(d, (164, 132, 348, 346), (221, 230, 228, 255), OUTLINE, 5)
    rounded(d, (198, 300, 314, 386), 32, (221, 230, 228, 255), OUTLINE, 5)
    # Глазницы и свечение.
    ellipse(d, (194, 214, 242, 266), (12, 16, 24, 255), None)
    ellipse(d, (270, 214, 318, 266), (12, 16, 24, 255), None)
    ellipse(d, (208, 228, 230, 250), (124, 255, 107, 255), None)
    ellipse(d, (284, 228, 306, 250), (124, 255, 107, 255), None)
    # Нос и зубы.
    polygon(d, [(256, 270), (238, 306), (274, 306)], (25, 32, 46, 255), None)
    line(d, [(220, 330), (292, 330)], OUTLINE, 4)
    for x in range(226, 290, 16):
        line(d, [(x, 330), (x, 350)], OUTLINE, 3)
    # Костяные руки на плечах.
    for side in (-1, 1):
        bx = 120 if side < 0 else 392
        rounded(d, (bx - 24, 430, bx + 24, 500), 12, (221, 230, 228, 255), OUTLINE, 4)
    return finish(img, 256, 256)


def portrait_ice_mage():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    polygon(d, [(78, 520), (120, 356), (392, 356), (434, 520)], (38, 84, 166, 255), OUTLINE, 5)
    # Капюшон.
    ellipse(d, (100, 50, 412, 430), HOOD_BLUE, OUTLINE, 6)
    ellipse(d, (146, 96, 366, 400), (17, 37, 74, 255), None)
    # Лицо в тени.
    ellipse(d, (174, 142, 338, 364), (205, 225, 245, 255), OUTLINE, 5)
    # Ледяная корона.
    for i, (x, h) in enumerate([(170, 70), (214, 100), (256, 118), (298, 100), (342, 70)]):
        polygon(d, [(x - 18, 110), (x, 110 - h), (x + 18, 110)], CYAN, OUTLINE, 4)
    # Глаза-огоньки.
    eyes(d, (214, 238), (298, 238), eye=(13, 24, 46, 255), glow=CYAN, size=0.9)
    # Рот.
    mouth(d, 316, 32)
    # Снежинки на плечах.
    for x, y in [(132, 430), (380, 438), (256, 472)]:
        for ang in range(0, 360, 60):
            dx = math.cos(math.radians(ang)) * 14
            dy = math.sin(math.radians(ang)) * 14
            line(d, [(x, y), (x + dx, y + dy)], (200, 248, 255, 230), 3)
    return finish(img, 256, 256)


def portrait_bomber():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    rounded(d, (96, 378, 416, 520), 56, (80, 48, 42, 255), OUTLINE, 5)
    ellipse(d, (148, 96, 364, 384), SKIN, OUTLINE, 6)
    # Красная бандана.
    polygon(d, [(142, 198), (370, 198), (352, 118), (160, 118)], RED, OUTLINE, 5)
    polygon(d, [(352, 150), (430, 190), (356, 214)], RED, OUTLINE, 4)
    # Очки-гогглы.
    for x in (206, 306):
        ellipse(d, (x - 52, 210, x + 52, 292), (40, 48, 62, 255), OUTLINE, 5)
        ellipse(d, (x - 38, 222, x + 38, 280), GOLD, None)
        ellipse(d, (x - 24, 234, x + 24, 268), (255, 240, 180, 255), None)
        line(d, [(x - 22, 240), (x + 14, 250)], WHITE, 4)
    line(d, [(256, 246), (256, 250)], OUTLINE, 8)
    # Улыбка и щетина.
    mouth(d, 340, 54, open=True)
    for x in range(200, 320, 14):
        line(d, [(x, 368), (x + 4, 380)], (80, 54, 48, 180), 3)
    # Искры/сажа.
    for x, y in [(180, 330), (332, 340), (160, 280)]:
        ellipse(d, (x - 6, y - 6, x + 6, y + 6), (60, 60, 70, 160), None)
    return finish(img, 256, 256)


def portrait_monk():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    rounded(d, (92, 380, 420, 520), 58, (214, 126, 38, 255), OUTLINE, 5)
    ellipse(d, (148, 92, 364, 386), SKIN, OUTLINE, 6)
    # Лысина и блик.
    d.arc(scaled((172, 108, 340, 240)), 200, 340, fill=(255, 232, 205, 220), width=16 * S)
    # Уши.
    ellipse(d, (126, 228, 170, 292), SKIN, OUTLINE, 4)
    ellipse(d, (342, 228, 386, 292), SKIN, OUTLINE, 4)
    # Спокойные глаза.
    for x in (210, 302):
        d.arc(scaled((x - 24, 230, x + 24, 266)), 20, 160, fill=OUTLINE, width=5 * S)
    mouth(d, 318, 38)
    # Чётки.
    for i in range(9):
        ang = math.radians(200 + i * 18)
        x = 256 + math.cos(ang) * 108
        y = 420 + math.sin(ang) * 34
        ellipse(d, (x - 10, y - 10, x + 10, y + 10), GOLD, OUTLINE, 3)
    # Точка на лбу.
    ellipse(d, (246, 190, 266, 210), (214, 126, 38, 255), None)
    return finish(img, 256, 256)


def portrait_vampire():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    # Высокий воротник.
    polygon(d, [(70, 520), (96, 330), (150, 360), (362, 360), (416, 330), (442, 520)],
            (38, 28, 56, 255), OUTLINE, 5)
    polygon(d, [(86, 460), (426, 460), (450, 520), (62, 520)], (126, 24, 46, 255), OUTLINE, 4)
    ellipse(d, (148, 96, 364, 384), PALE, OUTLINE, 6)
    # Волосы с мысом.
    polygon(d, [(146, 190), (160, 92), (352, 92), (366, 190), (312, 136), (256, 210), (200, 136)],
            (26, 22, 38, 255), OUTLINE, 5)
    # Красные глаза и брови.
    eyes(d, (210, 248), (302, 248), eye=(255, 235, 235, 255), glow=RED_EYE, size=0.86)
    line(d, [(188, 220), (232, 210)], OUTLINE, 5)
    line(d, [(324, 220), (280, 210)], OUTLINE, 5)
    # Ухмылка и клыки.
    d.arc(scaled((214, 300, 298, 350)), 20, 160, fill=OUTLINE, width=5 * S)
    polygon(d, [(230, 330), (242, 366), (254, 330)], WHITE, OUTLINE, 2)
    polygon(d, [(258, 330), (270, 366), (282, 330)], WHITE, OUTLINE, 2)
    return finish(img, 256, 256)


def portrait_golem():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    polygon(d, [(92, 520), (116, 370), (256, 330), (396, 370), (420, 520)],
            (118, 132, 154, 255), OUTLINE, 5)
    # Каменная голова.
    polygon(d, [(150, 110), (362, 110), (392, 250), (352, 374), (256, 410), (160, 374), (120, 250)],
            STONE, OUTLINE, 6)
    # Трещины.
    for pts in [
        [(170, 170), (216, 220), (200, 270), (232, 310)],
        [(356, 160), (320, 220), (344, 280), (318, 330)],
        [(220, 380), (256, 344), (290, 386)],
    ]:
        line(d, pts, (101, 116, 136, 255), 4)
    # Глаза.
    eyes(d, (208, 232), (304, 232), eye=(16, 24, 38, 255), glow=(255, 214, 92, 255), size=0.82)
    # Рот-расщелина.
    polygon(d, [(216, 330), (296, 330), (278, 360), (234, 360)], (55, 66, 84, 255), OUTLINE, 3)
    # Мох.
    for x, y in [(150, 150), (370, 320), (146, 340)]:
        ellipse(d, (x - 18, y - 10, x + 18, y + 10), (76, 160, 92, 255), None)
    return finish(img, 256, 256)


def portrait_wraith():
    img = canvas(512, 512)
    d = ImageDraw.Draw(img)
    # Рваный плащ.
    polygon(d, [(64, 520), (96, 330), (150, 360), (362, 360), (416, 330), (448, 520)],
            (44, 32, 94, 255), OUTLINE, 5)
    # Капюшон.
    ellipse(d, (102, 46, 410, 430), PURPLE, OUTLINE, 6)
    ellipse(d, (152, 102, 360, 398), (16, 12, 32, 255), None)
    # Пустота и глаза.
    ellipse(d, (178, 150, 334, 350), (10, 8, 20, 255), None)
    eyes(d, (216, 240), (296, 240), eye=(20, 16, 36, 255), glow=(210, 224, 255, 255), size=0.92)
    # Дымные пряди.
    for x, y, r in [(136, 150, 22), (376, 150, 22), (118, 250, 18), (394, 250, 18)]:
        ellipse(d, (x - r, y - r, x + r, y + r), (150, 120, 255, 120), None)
    # Свечение рта.
    d.arc(scaled((222, 300, 290, 338)), 20, 160, fill=(180, 160, 255, 220), width=4 * S)
    return finish(img, 256, 256)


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
        img.save(UNITS / f"{name}.png")
        print(f"units/{name}.png")


def make_arena_preview(arena: Image.Image) -> Image.Image:
    bg_big = Image.new("RGBA", (608 * S, 300 * S), SKY)
    bd = ImageDraw.Draw(bg_big)
    for cx, cy, sc, a in [(80, 70, 38, 120), (500, 220, 46, 95), (300, 45, 28, 70)]:
        draw_cloud(bd, cx, cy, sc, a)
    bg = bg_big.resize((608, 300), Image.LANCZOS)
    bg.alpha_composite(arena.crop((80, 500, 688, 800)))
    return bg.convert("RGB").resize((216, 96), Image.LANCZOS)


def generate_arena_variants() -> None:
    base = Image.open(SPRITES / "arena_1.png").convert("RGBA")
    W, H = base.size
    variants = {
        "arena_forest": ((46, 158, 92), 0.16),
        "arena_dungeon": ((48, 58, 130), 0.26),
        "arena_dragon": ((255, 96, 38), 0.20),
    }
    for name, (color, alpha) in variants.items():
        solid = Image.new("RGBA", base.size, color + (255,))
        blended = Image.blend(base, solid, alpha)
        out = Image.composite(blended, base, base.split()[3])
        d = ImageDraw.Draw(out)
        if name == "arena_forest":
            for x, y in [(120, 300), (640, 340), (116, 1080), (650, 1070)]:
                for i in range(4):
                    ellipse(d, (x - 18 + i * 8, y - 8, x + 10 + i * 8, y + 10),
                            (62, 168, 96, 210), (18, 24, 38, 255), 2)
        elif name == "arena_dungeon":
            for x in (100, 668):
                for y in (380, 650, 920):
                    ellipse(d, (x - 20, y - 20, x + 20, y + 20), (255, 152, 64, 70), None)
                    ellipse(d, (x - 7, y - 9, x + 7, y + 9), (255, 210, 110, 255), None)
        elif name == "arena_dragon":
            for pts in [
                [(150, 980), (230, 940), (280, 1000), (360, 960)],
                [(430, 1020), (500, 980), (560, 1030), (640, 990)],
            ]:
                line(d, pts, (255, 118, 40, 210), 4)
        out.save(SPRITES / f"{name}.png")
        print(f"{name}.png")

        preview_name = {
            "arena_forest": "preview_arena_2.png",
            "arena_dungeon": "preview_arena_3.png",
            "arena_dragon": "preview_arena_4.png",
        }[name]
        preview = make_arena_preview(out)
        preview.save(SPRITES / preview_name)

    # preview_arena_1 из базовой арены
    make_arena_preview(base).save(SPRITES / "preview_arena_1.png")


def generate_finger() -> None:
    # Нейтральная подсказка-стрелка вместо руки: читается как «потяни».
    img = canvas(111, 210)
    d = ImageDraw.Draw(img)
    pts = [(24, 154), (26, 116), (42, 84), (62, 54), (78, 28)]
    line(d, pts, (255, 255, 255, 70), 14)
    line(d, pts, GOLD, 8)
    # Наконечник.
    polygon(d, [(78, 28), (54, 34), (68, 52)], GOLD, OUTLINE, 4)
    # Точка старта.
    ellipse(d, (12, 142, 46, 176), GOLD, OUTLINE, 4)
    ellipse(d, (20, 150, 38, 168), WHITE, None)
    finish(img, 111, 210).save(SPRITES / "finger.png")
    print("finger.png")


def generate_aim_ghost() -> None:
    img = canvas(128, 128)
    d = ImageDraw.Draw(img)
    # Золотой прицел-маркер вместо стандартного круга Druid.
    d.ellipse(scaled((10, 10, 118, 118)), outline=(255, 255, 255, 90), width=7 * S)
    d.ellipse(scaled((12, 12, 116, 116)), outline=GOLD, width=4 * S)
    d.ellipse(scaled((46, 46, 82, 82)), fill=(255, 255, 255, 55), outline=GOLD, width=3 * S)
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        x1 = 64 + math.cos(rad) * 38
        y1 = 64 + math.sin(rad) * 38
        x2 = 64 + math.cos(rad) * 52
        y2 = 64 + math.sin(rad) * 52
        line(d, [(x1, y1), (x2, y2)], GOLD, 4)
    finish(img, 128, 128).save(SPRITES / "aim_ghost.png")
    print("aim_ghost.png")


def save_icon(img: Image.Image, name: str, size: int = 256) -> None:
    """Обрезает прозрачные поля и вписывает иконку в квадрат."""
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    w, h = img.size
    side = max(w, h)
    square = Image.new("RGBA", (side, side), TRANSPARENT)
    square.alpha_composite(img, ((side - w) // 2, (side - h) // 2))
    square = square.resize((size, size), Image.LANCZOS)
    square.save(SPRITES / name)
    print(name)


def generate_ui_icons() -> None:
    # Монета.
    img = canvas(169, 256)
    d = ImageDraw.Draw(img)
    ellipse(d, (24, 86, 144, 206), (255, 214, 92, 255), OUTLINE, 6)
    ellipse(d, (34, 96, 134, 196), GOLD, OUTLINE, 3)
    d.arc(scaled((42, 104, 126, 188)), 205, 335, fill=(255, 245, 190, 220), width=7 * S)
    polygon(d, [(84, 120), (93, 144), (119, 144), (98, 159), (106, 184), (84, 169),
                (62, 184), (70, 159), (49, 144), (75, 144)], (255, 246, 200, 255), OUTLINE, 3)
    save_icon(finish(img, 169, 256), "coin.png")

    # Алмаз.
    img = canvas(247, 256)
    d = ImageDraw.Draw(img)
    polygon(d, [(124, 20), (224, 96), (184, 228), (64, 228), (24, 96)], (99, 164, 255, 255), OUTLINE, 7)
    polygon(d, [(124, 20), (174, 96), (124, 128), (74, 96)], (166, 214, 255, 255), OUTLINE, 4)
    polygon(d, [(24, 96), (74, 96), (124, 128), (64, 228)], (45, 112, 246, 255), OUTLINE, 4)
    polygon(d, [(224, 96), (174, 96), (124, 128), (184, 228)], (45, 112, 246, 255), OUTLINE, 4)
    line(d, [(174, 96), (184, 228)], (99, 164, 255, 255), 4)
    line(d, [(74, 96), (64, 228)], (99, 164, 255, 255), 4)
    save_icon(finish(img, 247, 256), "almaz.png")

    # Престиж: звезда-медаль.
    img = canvas(238, 256)
    d = ImageDraw.Draw(img)
    polygon(d, [(80, 18), (88, 120), (150, 120), (158, 18), (119, 52)], (246, 58, 45, 255), OUTLINE, 5)
    polygon(d, [(158, 18), (150, 120), (212, 140), (196, 40), (119, 52)], (190, 38, 34, 255), OUTLINE, 5)
    ellipse(d, (36, 106, 202, 238), GOLD, OUTLINE, 7)
    ellipse(d, (52, 122, 186, 222), (255, 210, 80, 255), OUTLINE, 3)
    polygon(d, [(119, 136), (132, 170), (169, 170), (139, 190), (151, 226), (119, 204),
                (87, 226), (99, 190), (69, 170), (106, 170)], (255, 246, 200, 255), OUTLINE, 3)
    save_icon(finish(img, 238, 256), "prestige.png")

    # Сундук.
    img = canvas(256, 247)
    d = ImageDraw.Draw(img)
    rounded(d, (22, 78, 234, 220), 18, (126, 76, 48, 255), OUTLINE, 7)
    d.pieslice(scaled((22, 30, 234, 156)), 180, 360, fill=(150, 90, 54, 255), outline=OUTLINE, width=7 * S)
    rounded(d, (34, 70, 222, 92), 12, GOLD, OUTLINE, 4)
    for x in (54, 202):
        rounded(d, (x - 10, 82, x + 10, 220), 6, GOLD, OUTLINE, 4)
    rounded(d, (108, 104, 148, 164), 10, GOLD, OUTLINE, 5)
    ellipse(d, (120, 116, 136, 136), (18, 24, 38, 255), None)
    rounded(d, (124, 132, 132, 150), 4, (18, 24, 38, 255), None)
    line(d, [(40, 60), (216, 60)], (255, 214, 120, 160), 4)
    save_icon(finish(img, 256, 247), "chest.png")

    # Настройки: шестерёнка.
    img = canvas(241, 256)
    d = ImageDraw.Draw(img)
    cx, cy, r = 120, 128, 74
    teeth = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        rr = 104 if i % 2 == 0 else 84
        teeth.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    polygon(d, teeth, (232, 238, 248, 255), OUTLINE, 6)
    ellipse(d, (70, 78, 170, 178), (232, 238, 248, 255), OUTLINE, 5)
    ellipse(d, (98, 106, 142, 150), (45, 112, 246, 255), OUTLINE, 4)
    save_icon(finish(img, 241, 256), "settings.png")

    # Магазин: сумка.
    img = canvas(254, 256)
    d = ImageDraw.Draw(img)
    rounded(d, (40, 82, 214, 226), 22, (255, 255, 255, 255), OUTLINE, 7)
    d.arc(scaled((78, 32, 176, 132)), 180, 360, fill=GOLD, width=10 * S)
    line(d, [(78, 42), (78, 96)], GOLD, 8)
    line(d, [(176, 42), (176, 96)], GOLD, 8)
    polygon(d, [(96, 138), (158, 138), (144, 192), (110, 192)], GOLD, OUTLINE, 4)
    save_icon(finish(img, 254, 256), "store.png")

    # Бой: скрещённые мечи.
    img = canvas(256, 240)
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        x0 = 44 if side < 0 else 212
        line(d, [(x0, 208), (222 if side < 0 else 34, 38)], (232, 238, 248, 255), 13)
        line(d, [(x0, 208), (222 if side < 0 else 34, 38)], OUTLINE, 3)
        line(d, [(x0 - 18 * side, 186), (x0 + 4 * side, 208)], GOLD, 12)
    ellipse(d, (108, 90, 148, 130), GOLD, OUTLINE, 4)
    save_icon(finish(img, 256, 240), "battle.png")

    # Иконка колеса.
    img = canvas(64, 64)
    d = ImageDraw.Draw(img)
    ellipse(d, (6, 6, 58, 58), GOLD, OUTLINE, 4)
    for i in range(8):
        ang = math.pi * 2 * i / 8
        line(d, [(32, 32), (32 + math.cos(ang) * 22, 32 + math.sin(ang) * 22)], WHITE, 3)
    ellipse(d, (24, 24, 40, 40), OUTLINE, None)
    save_icon(finish(img, 64, 64), "wheel_icon.png", 64)
    print("ui icons")


def generate_wheel() -> None:
    img = canvas(320, 320)
    d = ImageDraw.Draw(img)
    cx, cy, r = 160, 160, 148
    # В нулевом повороте сектор 7 (x20 Cards) смотрит вверх — именно на это
    # рассчитана формула wheel_target_rot = 90 + (sector-1)*45 в GUI.
    # Сопоставляем физические позиции секторов на диске с индексами наград.
    physical_reward = { 0: 1, 1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2 }
    reward_type = { 1: "gold", 2: "cards", 3: "gold", 4: "gems",
                    5: "cards", 6: "gold", 7: "cards", 8: "chest" }
    color_for = { "gold": GOLD, "cards": BLUE, "gems": CYAN, "chest": (31, 40, 61, 255) }
    for i in range(8):
        center = -i * 45
        a0 = center - 22.5
        a1 = center + 22.5
        d.pieslice(scaled((cx - r, cy - r, cx + r, cy + r)), a0, a1,
                   fill=color_for[reward_type[physical_reward[i]]])
    # Контур и границы секторов.
    d.ellipse(scaled((cx - r, cy - r, cx + r, cy + r)), outline=OUTLINE, width=7 * S)
    for i in range(8):
        ang = math.radians(-90 + i * 45)
        line(d, [(cx, cy), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)], (255, 255, 255, 110), 3)
    # Иконки наград в секторах.
    icon_for = { "gold": "coin", "cards": "cards", "gems": "gem", "chest": "chest" }
    for i in range(8):
        icon_type = icon_for[reward_type[physical_reward[i]]]
        ang = math.radians(-i * 45)
        ix = cx + math.cos(ang) * 102
        iy = cy + math.sin(ang) * 102
        if icon_type == "coin":
            ellipse(d, (ix - 15, iy - 15, ix + 15, iy + 15), (255, 235, 150, 255), OUTLINE, 3)
            ellipse(d, (ix - 8, iy - 8, ix + 8, iy + 8), GOLD, None)
        elif icon_type == "gem":
            polygon(d, [(ix, iy - 16), (ix + 15, iy - 4), (ix + 10, iy + 15),
                        (ix - 10, iy + 15), (ix - 15, iy - 4)], CYAN, OUTLINE, 3)
        elif icon_type == "cards":
            rounded(d, (ix - 16, iy - 14, ix + 8, iy + 14), 4, WHITE, OUTLINE, 3)
            rounded(d, (ix - 6, iy - 16, ix + 18, iy + 12), 4, (99, 164, 255, 255), OUTLINE, 3)
        else:
            rounded(d, (ix - 16, iy - 12, ix + 16, iy + 15), 5, (126, 76, 48, 255), OUTLINE, 3)
            rounded(d, (ix - 16, iy - 12, ix + 16, iy - 2), 4, GOLD, OUTLINE, 2)

    # Золотой обод.
    d.ellipse(scaled((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8)), outline=GOLD, width=6 * S)
    # Центральный хаб.
    d.ellipse(scaled((cx - 42, cy - 42, cx + 42, cy + 42)), fill=GOLD, outline=OUTLINE, width=6 * S)
    d.ellipse(scaled((cx - 28, cy - 28, cx + 28, cy + 28)), fill=(255, 232, 150, 255), outline=OUTLINE, width=3 * S)
    finish(img, 320, 320).save(SPRITES / "wheel_disk.png")

    img = canvas(40, 50)
    d = ImageDraw.Draw(img)
    polygon(d, [(20, 46), (4, 8), (36, 8)], GOLD, OUTLINE, 5)
    line(d, [(13, 16), (20, 34)], (255, 246, 200, 180), 3)
    finish(img, 40, 50).save(SPRITES / "wheel_pointer.png")
    print("wheel")


def chip_image(team: str, hero: str, size: int) -> Image.Image:
    platform = Image.open(SPRITES / f"{team}_platform.png").convert("RGBA")
    face = Image.open(SPRITES / "units" / f"{hero}.png").convert("RGBA")
    aura = Image.open(SPRITES / "level_aura.png").convert("RGBA")
    canvas = Image.new("RGBA", (size, size), TRANSPARENT)
    canvas.alpha_composite(aura.resize((int(size * 1.15), int(size * 1.15))),
                           (-int(size * 0.075), -int(size * 0.075)))
    canvas.alpha_composite(platform.resize((size, size)))
    face_size = int(size * 0.84)
    canvas.alpha_composite(face.resize((face_size, face_size)),
                           ((size - face_size) // 2, (size - face_size) // 2))
    return canvas


def dotted_path(draw, points, color, radius, gap=22):
    # Собираем точки вдоль ломаной.
    dots = []
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / gap))
        for s in range(steps):
            t = s / steps
            dots.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    dots.append(points[-1])
    for x, y in dots:
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)


def generate_storefront() -> None:
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), SKY)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(62 + 42 * t), int(168 + 30 * t), 255, 255))

    clouds = Image.new("RGBA", (W * S, H * S), TRANSPARENT)
    cd = ImageDraw.Draw(clouds)
    for cx, cy, sc, a in [(150, 180, 120, 120), (860, 140, 100, 100), (760, 760, 90, 70)]:
        draw_cloud(cd, cx, cy, sc, a)
    clouds = clouds.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(clouds)

    # Каменный пол-остров.
    d.polygon([(110, 700), (914, 700), (820, 1010), (204, 1010)], fill=(199, 184, 165, 255), outline=OUTLINE, width=8)
    d.polygon([(150, 730), (874, 730), (790, 970), (234, 970)], fill=FLOOR, outline=OUTLINE, width=4)
    d.ellipse((330, 800, 694, 940), outline=(205, 193, 174, 160), width=6)

    blue = chip_image("blue", "paladin", 390).rotate(-14, resample=Image.BICUBIC, expand=True)
    red = chip_image("red", "berserker", 390).rotate(12, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(blue, (70, 560))
    img.alpha_composite(red, (560, 420))

    # Траектория с рикошетом.
    dots_layer = Image.new("RGBA", (W, H), TRANSPARENT)
    dd = ImageDraw.Draw(dots_layer)
    dotted_path(dd, [(300, 760), (120, 470), (520, 370), (650, 500)], GOLD, 9, 28)
    img.alpha_composite(dots_layer)

    # Удар: звезда-вспышка, золотое кольцо и искры.
    impact = (650, 500)
    star = []
    for i in range(16):
        ang = -math.pi / 2 + i * math.pi / 8
        rr = 138 if i % 2 == 0 else 58
        star.append((impact[0] + math.cos(ang) * rr, impact[1] + math.sin(ang) * rr))
    d.polygon(star, fill=(255, 255, 255, 245))
    d.line(star + [star[0]], fill=GOLD, width=7, joint="curve")
    d.ellipse((impact[0] - 58, impact[1] - 58, impact[0] + 58, impact[1] + 58),
              outline=GOLD, width=8)
    for i in range(12):
        ang = math.radians(i * 30 + 7)
        rr = 165 + (i % 4) * 20
        x = impact[0] + math.cos(ang) * rr
        y = impact[1] + math.sin(ang) * rr
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GOLD if i % 2 else WHITE,
                  outline=OUTLINE, width=3)

    img.convert("RGB").save(ROOT / "art" / "storefront_icon_1024.png")
    img.convert("RGB").save(ASSETS / "icon_1024x1024_v3.png")
    icon = img.convert("RGB").resize((512, 512), Image.LANCZOS)
    icon.save(ASSETS / "result_result_icon.png")
    icon.save(ASSETS / "icon_512x512_v3.png")
    cover = Image.new("RGBA", (800, 470), SKY)
    cd = ImageDraw.Draw(cover)
    for y in range(470):
        t = y / 470
        cd.line([(0, y), (800, y)], fill=(int(62 + 42 * t), int(168 + 30 * t), 255, 255))
    scene = img.convert("RGBA").resize((470, 470), Image.LANCZOS)
    cover.alpha_composite(scene, (165, 0))
    cover.convert("RGB").save(ASSETS / "cover_800x470_v3.png")
    print("storefront")


def generate_contact_sheet() -> None:
    names = list(PORTRAITS.keys())
    sheet = Image.new("RGBA", (5 * 256, 2 * 256), (236, 229, 216, 255))
    for i, name in enumerate(names):
        img = Image.open(UNITS / f"{name}.png").convert("RGBA")
        sheet.alpha_composite(img, ((i % 5) * 256, (i // 5) * 256))
    sheet.save(ROOT / "art" / "portraits_preview.png")
    print("art/portraits_preview.png")


if __name__ == "__main__":
    # Основной векторный арт (арены, фишки, глаза, прицел, HUD, портреты)
    # генерирует art/generate_vector_assets.py. Этот скрипт дополняет его
    # иконками валют, колесом и витриной и не должен перезаписывать общие ассеты.
    SPRITES.mkdir(parents=True, exist_ok=True)
    generate_ui_icons()
    generate_wheel()
    generate_storefront()
    print("UI + storefront assets generated")

#!/usr/bin/env python3
"""Генератор фонового неба для боевой сцены Smash Arena.

Рисует портретный фон 1080x1920 в стиле остальных ассетов:
градиентное небо, мягкое солнце, облака, парящие острова и частицы.
Фон растягивается скриптом entities/sky/background.script под любой
аспект экрана (cover), поэтому композиция держится и в портрете,
и в ландшафте.

Запуск из корня репозитория:
    python art/generate_battle_background.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SPRITES = ROOT / "Smash Arena" / "assets" / "sprites"

OUTLINE = (18, 24, 38, 255)
SKY_TOP = (39, 121, 214)
SKY_BOTTOM = (131, 207, 255)
SKY_HAZE = (196, 232, 255)
WHITE = (255, 255, 255, 255)

S = 2  # supersampling


def sc(value: float) -> int:
    return int(round(value * S))


def box(values):
    return tuple(sc(v) for v in values)


def cloud_layer(w: int, h: int, color, alpha: int) -> Image.Image:
    """Мягкое облако из перекрывающихся эллипсов."""
    layer = Image.new("RGBA", (sc(w), sc(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    parts = [
        (0.50, 0.62, 0.46, 0.34),
        (0.28, 0.58, 0.30, 0.26),
        (0.72, 0.58, 0.30, 0.26),
        (0.38, 0.38, 0.24, 0.26),
        (0.62, 0.34, 0.22, 0.24),
        (0.50, 0.78, 0.40, 0.18),
    ]
    r, g, b = color[:3]
    for cx, cy, rx, ry in parts:
        d.ellipse(box((w * (cx - rx), h * (cy - ry), w * (cx + rx), h * (cy + ry))),
                  fill=(r, g, b, alpha))
    return layer


def paste_cloud(img: Image.Image, cx: int, cy: int, w: int, h: int,
                alpha: int = 210, blur: float = 1.6, color=(255, 255, 255, 255)):
    layer = cloud_layer(w, h, color, alpha)
    if blur > 0:
        layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
    img.alpha_composite(layer, (sc(cx - w / 2), sc(cy - h / 2)))


def radial_glow(img: Image.Image, cx: int, cy: int, radius: int,
                color, strength: float = 1.0, steps: int = 26):
    """Мягкое радиальное свечение без numpy."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r, g, b = color[:3]
    for i in range(steps):
        t = i / max(1, steps - 1)
        rad = radius * (1.0 - t * 0.92)
        a = int(255 * strength * (t ** 2.2) * 0.30)
        if a <= 0:
            continue
        d.ellipse((sc(cx - rad), sc(cy - rad), sc(cx + rad), sc(cy + rad)),
                  fill=(r, g, b, a))
    layer = layer.filter(ImageFilter.GaussianBlur(10 * S))
    img.alpha_composite(layer)


def draw_island(img: Image.Image, cx: int, top_y: int, w: int, h: int,
                alpha: int = 220, grass=(124, 176, 92, 255),
                rock=(104, 133, 162, 255), rock_dark=(78, 104, 132, 255),
                outline_alpha: int = 210):
    """Небольшой парящий остров с травой и парой деревьев."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    left = cx - w / 2
    right = cx + w / 2
    lip = top_y + h * 0.30
    tip = top_y + h

    # Каменная часть.
    rock_pts = [
        (left + w * 0.06, top_y + h * 0.20),
        (right - w * 0.05, top_y + h * 0.20),
        (right - w * 0.14, lip + h * 0.34),
        (cx + w * 0.10, tip),
        (cx - w * 0.06, tip - h * 0.06),
        (left + w * 0.16, lip + h * 0.24),
    ]
    d.polygon([(sc(x), sc(y)) for x, y in rock_pts], fill=rock_dark[:3] + (alpha,))
    # Светлая грань.
    d.polygon([(sc(left + w * 0.10), sc(top_y + h * 0.24)),
               (sc(cx - w * 0.02), sc(top_y + h * 0.24)),
               (sc(cx - w * 0.03), sc(tip - h * 0.05)),
               (sc(left + w * 0.20), sc(lip + h * 0.22))],
              fill=rock[:3] + (alpha,))

    # Травяная шапка.
    d.ellipse(box((left, top_y + h * 0.06, right, lip + h * 0.10)),
              fill=grass[:3] + (alpha,), outline=OUTLINE[:3] + (outline_alpha,), width=sc(2.0))
    d.ellipse(box((left + w * 0.05, top_y + h * 0.16, right - w * 0.05, lip + h * 0.04)),
              fill=(min(255, grass[0] + 26), min(255, grass[1] + 20), min(255, grass[2] + 14), alpha))

    # Пара деревьев.
    for tx, scale in ((cx - w * 0.22, 0.85), (cx + w * 0.18, 0.65)):
        trunk_h = h * 0.30 * scale
        d.line([(sc(tx), sc(top_y + h * 0.20)), (sc(tx), sc(top_y + h * 0.20 - trunk_h))],
               fill=(72, 53, 42, alpha), width=sc(2.2 * scale))
        crown_y = top_y + h * 0.20 - trunk_h
        crown_r = w * 0.075 * scale
        d.ellipse(box((tx - crown_r, crown_y - crown_r * 1.15,
                       tx + crown_r, crown_y + crown_r * 0.8)),
                  fill=(70, 118, 74, alpha))
        d.ellipse(box((tx - crown_r * 0.55, crown_y - crown_r * 1.45,
                       tx + crown_r * 0.9, crown_y + crown_r * 0.1)),
                  fill=(86, 140, 84, alpha))

    # Свисающие лианы.
    for i, vx in enumerate((left + w * 0.14, right - w * 0.16)):
        d.line([(sc(vx), sc(lip + h * 0.02)), (sc(vx - w * 0.02), sc(lip + h * 0.36))],
               fill=(70, 110, 70, alpha), width=sc(1.6))
        d.ellipse(box((vx - w * 0.035, lip + h * 0.30, vx + w * 0.005, lip + h * 0.38)),
                  fill=(92, 142, 88, alpha))

    # Контур острова.
    for pts in (rock_pts,):
        d.line([(sc(x), sc(y)) for x, y in pts + [pts[0]]],
               fill=OUTLINE[:3] + (outline_alpha,), width=sc(2.0), joint="curve")

    img.alpha_composite(layer)


def draw_birds(img: Image.Image):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for cx, cy, s in ((690, 760, 13), (735, 720, 10), (780, 785, 8)):
        d.arc(box((cx - s, cy - s * 0.45, cx, cy + s * 0.55)), 200, 340,
              fill=(27, 44, 72, 120), width=sc(2.0))
        d.arc(box((cx, cy - s * 0.45, cx + s, cy + s * 0.55)), 200, 340,
              fill=(27, 44, 72, 120), width=sc(2.0))
    img.alpha_composite(layer)


def draw_sparkles(img: Image.Image):
    random.seed(21)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(46):
        x = random.uniform(40, 1040)
        y = random.uniform(180, 1780)
        # Не сыпем частицы в центральную зону, её закроет арена.
        if 300 < x < 780 and 500 < y < 1400 and random.random() < 0.65:
            continue
        r = random.uniform(1.4, 4.0)
        a = random.randint(45, 150)
        d.ellipse(box((x - r, y - r, x + r, y + r)), fill=WHITE[:3] + (a,))
        if r > 2.6:
            d.line([(sc(x - r * 1.9), sc(y)), (sc(x + r * 1.9), sc(y))],
                   fill=WHITE[:3] + (int(a * 0.55),), width=sc(1.0))
            d.line([(sc(x), sc(y - r * 1.9)), (sc(x), sc(y + r * 1.9))],
                   fill=WHITE[:3] + (int(a * 0.55),), width=sc(1.0))
    img.alpha_composite(layer)


def draw_vignette(img: Image.Image):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w = img.width // S
    h = img.height // S

    # Тёмные края.
    for i in range(sc(150)):
        t = 1.0 - i / max(1, sc(150))
        a = int(48 * (t ** 1.7))
        if a <= 0:
            continue
        d.line([(0, i), (img.width, i)], fill=(12, 24, 46, a))
        d.line([(0, img.height - 1 - i), (img.width, img.height - 1 - i)], fill=(12, 24, 46, a + 18))
    for i in range(sc(120)):
        t = 1.0 - i / max(1, sc(120))
        a = int(40 * (t ** 1.7))
        if a <= 0:
            continue
        d.line([(i, 0), (i, img.height)], fill=(12, 24, 46, a))
        d.line([(img.width - 1 - i, 0), (img.width - 1 - i, img.height)], fill=(12, 24, 46, a))

    layer = layer.filter(ImageFilter.GaussianBlur(8 * S))
    img.alpha_composite(layer)


def main():
    W, H = 1080, 1920
    img = Image.new("RGBA", (sc(W), sc(H)), SKY_TOP + (255,))
    d = ImageDraw.Draw(img)

    # Градиент неба.
    for y in range(sc(H)):
        t = y / max(1, sc(H) - 1)
        c = (
            int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * t),
            int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * t),
            int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * t),
            255,
        )
        d.line([(0, y), (img.width, y)], fill=c)

    # Тёплое солнце справа: в портрете выглядывает из-за правого края арены.
    radial_glow(img, 935, 640, 330, (255, 244, 196), strength=0.95, steps=30)
    radial_glow(img, 935, 640, 120, (255, 252, 230), strength=1.0, steps=18)
    d = ImageDraw.Draw(img)
    d.ellipse(box((935 - 58, 640 - 58, 935 + 58, 640 + 58)),
              fill=(255, 249, 222, 230))

    # Дальние размытые облака.
    paste_cloud(img, 140, 390, 430, 215, alpha=62, blur=9.0, color=(226, 244, 255, 255))
    paste_cloud(img, 900, 310, 470, 235, alpha=55, blur=10.0, color=(226, 244, 255, 255))
    paste_cloud(img, 560, 1600, 520, 260, alpha=50, blur=12.0, color=(206, 236, 255, 255))
    paste_cloud(img, 220, 1480, 420, 210, alpha=48, blur=11.0, color=(206, 236, 255, 255))

    # Средние облака.
    paste_cloud(img, 120, 760, 360, 180, alpha=175, blur=2.2)
    paste_cloud(img, 970, 990, 330, 165, alpha=160, blur=2.4)
    paste_cloud(img, 860, 520, 380, 190, alpha=135, blur=2.0)
    paste_cloud(img, 250, 250, 280, 140, alpha=120, blur=2.2)

    # Облака у нижних краёв, чтобы смягчить стык с ареной.
    paste_cloud(img, 120, 1700, 420, 210, alpha=120, blur=4.0)
    paste_cloud(img, 980, 1780, 400, 200, alpha=115, blur=4.5)

    # Парящие острова по краям.
    draw_island(img, 170, 1000, 300, 190, alpha=225,
                grass=(122, 173, 93, 255), rock=(106, 137, 168, 255),
                rock_dark=(79, 106, 136, 255))
    draw_island(img, 930, 1080, 340, 215, alpha=215,
                grass=(112, 162, 90, 255), rock=(98, 129, 160, 255),
                rock_dark=(72, 99, 129, 255))
    draw_island(img, 300, 1580, 160, 110, alpha=120,
                grass=(118, 166, 102, 255), rock=(110, 140, 168, 255),
                rock_dark=(88, 114, 140, 255), outline_alpha=100)
    draw_island(img, 780, 1690, 140, 96, alpha=100,
                grass=(114, 158, 98, 255), rock=(106, 134, 160, 255),
                rock_dark=(86, 111, 136, 255), outline_alpha=90)

    # Чайки и блики.
    draw_birds(img)
    draw_sparkles(img)

    # Лёгкая дымка у горизонта.
    haze = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(haze)
    for i in range(sc(260)):
        t = i / max(1, sc(260))
        a = int(55 * (1.0 - t) ** 1.6)
        hd.line([(0, sc(1420) + i), (img.width, sc(1420) + i)],
                fill=SKY_HAZE + (a,))
    haze = haze.filter(ImageFilter.GaussianBlur(18 * S))
    img.alpha_composite(haze)

    draw_vignette(img)

    # Финальный даунсемпл.
    out = img.resize((W, H), Image.LANCZOS)
    SPRITES.mkdir(parents=True, exist_ok=True)
    out.save(SPRITES / "battle_sky.png")
    print("battle_sky.png:", out.size)


if __name__ == "__main__":
    main()

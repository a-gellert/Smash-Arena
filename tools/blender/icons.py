"""blender -b --factory-startup --python tools/blender/icons.py -- [names] [--sheet=file.png]
Pictures for the interface made of small models -> Smash Arena/art/ui/icons/*.png, transparent, 160 x 160."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from things import *  # noqa: E402,F403
import bpy  # noqa: E402
import look  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in args if a.startswith("--"))
only = [a for a in args if not a.startswith("--")]
OUT = os.path.join(ROOT, "art", "ui", "icons")
os.makedirs(OUT, exist_ok=True)
GOLD_ = rgb("ffc52a")


def flat_(pts, d, c, code=PAINT, bevel=0.06):
    return plate(pts, d, c, code, bevel)


def coin_(r=1.0):
    g = lathe([(0.0, -0.16), (0.86, -0.16), (1.0, -0.06), (1.0, 0.06), (0.86, 0.16), (0.78, 0.10), (0.0, 0.10)], 40, GOLD_, METAL) + torus((0, 0.12, 0), 0.86, 0.07, 40, 6, rgb("ffe58a"), METAL)
    return (g + star5(0.52, 0.09, rgb("fff0a8"), METAL).rot(rx=-90).move(0, 0.12, 0)).scale(r, r, r)


def gold():
    return coin_().rot(rx=62, ry=0).rot(ry=-18)


def pile(n, seed=1):
    g = Geo()
    rnd = np.random.default_rng(seed)
    k = 0
    for lay in range(4):
        m = max(1, n - lay * (n // 3 + 1))
        for i in range(m):
            a = i * 2 * math.pi / m + lay * 0.7
            r = (0.95 - lay * 0.26) * (1 if m > 1 else 0) * (n / 7) ** 0.4
            g += coin_(0.46).rot(rx=rnd.uniform(-22, 22), rz=rnd.uniform(-22, 22)).move(math.sin(a) * r, -0.7 + lay * 0.30, math.cos(a) * r * 0.8)
            k += 1
    return g


def gold2():
    return pile(7) + coin_(0.60).rot(rx=62, ry=-14).move(0.1, 0.42, 0.65)


def gold3():
    g, lid = [q[0] for q in chest(3)]
    return (g + lid.rot(rx=-72, pivot=(0, 0.68, -0.7))).scale(0.78, 0.78, 0.78).move(0, -0.8, 0) + pile(8, 5).scale(0.72, 0.6, 0.55).move(0, 0.20, 0.0) + coin_(0.40).rot(rx=60).move(-0.95, -0.55, 0.9) + coin_(0.40).rot(rx=50, ry=20).move(0.9, -0.6, 0.95)


def gem_(c=rgb("3fe08a")):
    n = 8
    f = lambda r, y, o=0: ring(0, y, 0, r, r, n, o * math.pi / n)
    g = loft([f(0.52, 0.52), f(0.98, 0.16, 1), f(0.002, -0.98, 1)], c, GLASS, cap0=True)
    g.v and None
    return g.oriented()


def gem():
    return gem_(rgb("2fe0a0")).rot(rx=16, rz=-12)


def gem2():
    return gem_(rgb("2fe0a0")).scale(0.62, 0.62, 0.62).move(-0.48, -0.32, 0.1) + gem_(rgb("3ab8ff")).scale(0.55, 0.55, 0.55).rot(rz=14).move(0.52, -0.42, 0.25) + gem_(rgb("ff5ad0")).scale(0.62, 0.62, 0.62).rot(rz=-8).move(0.08, 0.46, -0.1)


def gem3():
    g = ellipsoid((0, -0.35, 0), (0.92, 0.72, 0.78), 26, 16, rgb("9a5cff"), SKIN) + lathe([(0.42, 0.18), (0.36, 0.34), (0.62, 0.66), (0.56, 0.68), (0.30, 0.38)], 22, rgb("8a4af0"), SKIN) + torus((0, 0.30, 0), 0.40, 0.08, 22, 7, GOLD_, METAL)
    for x, y, z, s, c in ((-0.25, 0.86, 0.1, 0.34, "2fe0a0"), (0.28, 0.82, 0.12, 0.32, "3ab8ff"), (0.02, 1.02, -0.1, 0.36, "ff5ad0"), (-0.95, -0.75, 0.6, 0.30, "2fe0a0"), (0.95, -0.78, 0.55, 0.28, "ff5ad0")):
        g += gem_(rgb(c)).scale(s, s, s).rot(rz=x * 30).move(x, y, z)
    return g + star5(0.30, 0.07, GOLD_, METAL).move(0, -0.30, 0.76)


def trophy():
    g = lathe([(0.0, -0.95), (0.62, -0.95), (0.62, -0.72), (0.0, -0.70)], 28, rgb("5a3a8a"), PAINT) + lathe([(0.0, -0.72), (0.40, -0.72), (0.30, -0.60), (0.12, -0.48), (0.10, -0.22), (0.30, -0.06), (0.60, 0.20), (0.72, 0.60), (0.76, 0.88), (0.68, 0.88), (0.62, 0.55), (0.0, 0.10)], 32, GOLD_, METAL)
    g += torus((0, 0.88, 0), 0.72, 0.06, 32, 7, rgb("ffe58a"), METAL)
    for s in (-1, 1):
        g += tube([(s * 0.70, 0.66, 0), (s * 1.06, 0.62, 0), (s * 1.02, 0.22, 0), (s * 0.55, 0.06, 0)], 0.075, 9, GOLD_, METAL)
    return g + star5(0.30, 0.07, rgb("ff5a4a"), PAINT).move(0, 0.42, 0.70)


def medal(c, c2, rib):
    def f():
        g = lathe([(0.0, -0.14), (0.66, -0.14), (0.78, -0.05), (0.78, 0.05), (0.66, 0.14), (0.58, 0.08), (0.0, 0.08)], 40, c, METAL).rot(rx=90) + torus((0, 0, 0.12), 0.64, 0.06, 40, 7, c2, METAL).rot(rx=0)
        g = lathe([(0.0, -0.14), (0.66, -0.14), (0.78, -0.05), (0.78, 0.05), (0.66, 0.14), (0.58, 0.08), (0.0, 0.08)], 40, c, METAL) + torus((0, 0.12, 0), 0.64, 0.06, 40, 7, c2, METAL)
        g = (g + star5(0.44, 0.10, c2, METAL).rot(rx=-90).move(0, 0.10, 0)).rot(rx=90).move(0, -0.26, 0)
        for s in (-1, 1):
            g += rbox((s * 0.30, 0.70, -0.10), (0.44, 0.95, 0.10), 0.03, rib, SKIN).rot(rz=s * -18, pivot=(s * 0.30, 0.3, 0)) + rbox((s * 0.30, 0.70, -0.09), (0.14, 0.95, 0.11), 0.03, W_, SKIN).rot(rz=s * -18, pivot=(s * 0.30, 0.3, 0))
        return g
    return f


def fist():
    c = rgb("ff5a2a")
    g = rbox((0, -0.05, 0), (1.25, 1.05, 0.90), 0.28, c, PAINT) + rbox((0, -0.80, 0), (0.95, 0.42, 0.75), 0.12, GOLD_, METAL)
    for i in range(4):
        g += rbox((-0.47 + i * 0.315, 0.12, 0.42), (0.30, 0.62, 0.36), 0.12, c, PAINT) + ellipsoid((-0.47 + i * 0.315, 0.46, 0.44), (0.12, 0.10, 0.12), 10, 7, GOLD_, METAL)
    return g + rbox((-0.30, -0.28, 0.52), (0.78, 0.30, 0.30), 0.13, c, PAINT).rot(rz=-10)


def star():
    return star5(1.0, 0.26, rgb("ffd22e"), PAINT, 0.5) + star5(0.62, 0.36, rgb("ffe98a"), PAINT, 0.5)


def gift():
    g = rbox((0, -0.28, 0), (1.45, 1.05, 1.25), 0.08, rgb("ff4a7a"), PAINT) + rbox((0, 0.36, 0), (1.62, 0.34, 1.42), 0.08, rgb("ff6a94"), PAINT) + rbox((0, -0.28, 0), (0.34, 1.08, 1.29), 0.03, GOLD_, METAL) + rbox((0, 0.37, 0), (0.38, 0.37, 1.46), 0.03, GOLD_, METAL)
    for s in (-1, 1):
        g += torus((0, 0, 0), 0.27, 0.10, 20, 8, GOLD_, METAL).scale(1.25, 1, 0.8).rot(rx=90).rot(rz=s * 28).move(s * 0.34, 0.72, 0)
    return g + ball((0, 0.60, 0.05), 0.14, GOLD_, METAL)


def scroll():
    g = rbox((0, 0, 0), (1.25, 1.45, 0.08), 0.03, rgb("ffeec8"), SKIN)
    for s in (-1, 1):
        g += tube([(-0.80, s * 0.78, 0), (0.80, s * 0.78, 0)], 0.17, 14, rgb("ffe0a0"), SKIN) + tube([(-0.95, s * 0.78, 0), (0.95, s * 0.78, 0)], 0.09, 10, rgb("d8432f"), PAINT)
    for i in range(3):
        y = 0.40 - i * 0.40
        g += rbox((0.16, y, 0.05), (0.66, 0.10, 0.03), 0.01, rgb("b08858"), SKIN) + tube([(-0.44, y, 0.07), (-0.36, y - 0.09, 0.07), (-0.22, y + 0.11, 0.07)], 0.045, 7, rgb("2fb84a"), PAINT)
    return g


def bag():
    g = ellipsoid((0, -0.25, 0), (0.92, 0.78, 0.74), 28, 18, rgb("ff8a2a"), SKIN) + lathe([(0.40, 0.34), (0.33, 0.48), (0.60, 0.80), (0.54, 0.82), (0.28, 0.52)], 24, rgb("f0761a"), SKIN) + torus((0, 0.45, 0), 0.37, 0.08, 24, 7, rgb("5a3a8a"), PAINT)
    return g + coin_(0.40).rot(rx=90).move(0, -0.22, 0.74)


def tower():
    c = rgb("b8a8f0")
    g = lathe([(0.0, -0.95), (0.72, -0.95), (0.60, -0.70), (0.52, 0.30), (0.74, 0.42), (0.74, 0.68), (0.0, 0.68)], 18, c, SKIN)
    for i in range(8):
        a = i * math.pi / 4
        g += rbox((math.sin(a) * 0.66, 0.78, math.cos(a) * 0.66), (0.26, 0.26, 0.18), 0.03, c, SKIN).rot(ry=0)
    g += lathe([(0.58, 0.72), (0.0, 1.30)], 18, rgb("ff4a5e"), PAINT) + rbox((0, -0.68, 0.60), (0.38, 0.52, 0.12), 0.05, rgb("5a3a28"), SKIN)
    for y in (-0.10, 0.18):
        g += ellipsoid((0, y, 0.54), (0.09, 0.13, 0.04), 12, 7, rgb("ffd84a"), GLOW)
    return g + torus((0, 0.42, 0), 0.70, 0.05, 20, 5, GOLD_, METAL)


def swords():
    a = sword(1.35, 0.12, gw=0.34)
    return a.scale(1.15, 1.15, 1.15).move(0, -0.6, 0).rot(rz=-42) + sword(1.35, 0.12, gw=0.34).scale(1.15, 1.15, 1.15).move(0, -0.6, 0).rot(rz=42).move(0, 0, 0.16)


def helmet():
    g = lathe([(0.80, -0.62), (0.86, -0.50), (0.86, 0.05), (0.74, 0.48), (0.42, 0.78), (0.0, 0.88)], 30, rgb("3f8cff"), PAINT) + torus((0, -0.56, 0), 0.84, 0.08, 30, 7, GOLD_, METAL)
    g += rbox((0, -0.18, 0.80), (0.13, 0.72, 0.20), 0.04, GOLD_, METAL) + torus((0, 0.12, 0), 0.86, 0.06, 30, 6, GOLD_, METAL)
    for s in (-1, 1):
        g += ellipsoid((s * 0.33, -0.10, 0.76), (0.20, 0.12, 0.10), 14, 8, rgb("1a1440"), SKIN) + tube([(s * 0.80, 0.22, 0), (s * 1.12, 0.40, 0), (s * 1.16, 0.80, 0)], [0.15, 0.11, 0.01], 10, BONE, SKIN)
    return g + ellipsoid((0, 0.98, -0.05), (0.13, 0.34, 0.52), 14, 9, rgb("ff4a5e"), SKIN)


def flag_():
    g = tube([(-0.55, -1.0, 0), (-0.55, 1.0, 0)], 0.07, 9, GOLD_, METAL) + ball((-0.55, 1.05, 0), 0.12, GOLD_, METAL)
    f = [[V(-0.5 + 0.22 * i, 0.88 - 0.03 * i, 0.10 * math.sin(i * 1.1)), V(-0.5 + 0.22 * i, 0.02 - 0.03 * i, 0.10 * math.sin(i * 1.1 + 0.3))] for i in range(7)]
    return g + loft(f, rgb("ff4a5e"), PAINT, closed=False) + loft(f, rgb("ff4a5e"), PAINT, closed=False, flip=True) + star5(0.24, 0.04, rgb("ffe58a"), METAL).move(0.12, 0.42, 0.16) + lathe([(0.0, -1.05), (0.42, -1.05), (0.34, -0.90), (0.0, -0.88)], 18, rgb("8a6a4a"), SKIN).move(-0.55, 0, 0)


def ticket():
    g = flat_([(-1.0, -0.55), (1.0, -0.55), (1.0, -0.15), (0.88, 0), (1.0, 0.15), (1.0, 0.55), (-1.0, 0.55), (-1.0, 0.15), (-0.88, 0), (-1.0, -0.15)], 0.10, rgb("ffb52a"), PAINT, 0.05)
    g += flat_([(-0.82, -0.40), (0.82, -0.40), (0.82, 0.40), (-0.82, 0.40)], 0.13, rgb("ffd86a"), PAINT, 0.03) + star5(0.34, 0.06, rgb("ff4a7a"), PAINT).move(0, 0, 0.14)
    return g.rot(rz=14)


def clock():
    g = lathe([(0.0, -0.18), (0.88, -0.18), (0.96, -0.06), (0.96, 0.10), (0.84, 0.18), (0.78, 0.10), (0.0, 0.10)], 40, rgb("3f8cff"), PAINT) + lathe([(0.0, 0.11), (0.78, 0.11)], 40, W_, SKIN)
    g = g.rot(rx=90) + tube([(0, 0, 0.16), (0, 0.52, 0.16)], 0.055, 8, INK, SKIN) + tube([(0, 0, 0.16), (0.36, -0.14, 0.16)], 0.055, 8, INK, SKIN) + ball((0, 0, 0.16), 0.09, R_, PAINT) + ball((0, 1.02, 0), 0.14, GOLD_, METAL)
    return g


def cards():
    g = Geo()
    for i, c in enumerate(("3f8cff", "9a5cff", "ffb52a")):
        q = flat_([(-0.46, -0.66), (0.46, -0.66), (0.46, 0.66), (-0.46, 0.66)], 0.05, W_, PAINT, 0.03) + flat_([(-0.38, -0.58), (0.38, -0.58), (0.38, 0.58), (-0.38, 0.58)], 0.07, rgb(c), PAINT, 0.02) + star5(0.24, 0.05, rgb("fff0b0"), PAINT).move(0, 0, 0.08)
        g += q.rot(rz=26 - i * 26, pivot=(0, -0.8, 0)).move(0, 0, i * 0.18)
    return g


def heart():
    g = Geo()
    n = 40
    f = [(0.062 * 16 * math.sin(t) ** 3, 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.10) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    for s in (1, -1):
        g += loft([[V(x * k, y * k, s * z) for x, y in f] for k, z in ((1, 0), (0.94, 0.16), (0.74, 0.28), (0.40, 0.36), (0.01, 0.38))], rgb("ff3f5f"), PAINT)
    return g.oriented()


def globe():
    g = ball((0, 0, 0), 0.92, rgb("3fa8ff"), PAINT, 30, 20)
    rnd = np.random.default_rng(4)
    for _ in range(9):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-0.9, 0.9)
        g += ellipsoid((0.80 * math.cos(b) * math.sin(a), 0.80 * math.sin(b), 0.80 * math.cos(b) * math.cos(a)), (0.32, 0.26, 0.32), 14, 9, rgb("5fd84a"), PAINT)
    return g


def crown_():
    return crown()[0][0].scale(1.9, 1.9, 1.9).move(0, -0.45, 0)


def chest_(k):
    return lambda: (lambda p: (p[0][0] + p[1][0]).scale(0.92, 0.92, 0.92).move(0, -0.62, 0))(chest(k))


def open_(k):
    return lambda: (lambda p: (p[0][0] + p[1][0].rot(rx=-78, pivot=(0, 0.68, -0.7))).scale(0.86, 0.86, 0.86).move(0, -0.78, 0))(chest(k))


NAMES = [("gold", gold, 0, 0), ("gold2", gold2, 0, 26), ("gold3", gold3, -14, 22), ("gem", gem, 0, 8), ("gem2", gem2, 0, 8), ("gem3", gem3, 0, 12), ("trophy", trophy, -8, 8), ("fist", fist, -20, 14), ("star", star, -10, 4),
         ("gift", gift, -24, 20), ("scroll", scroll, -12, 6), ("bag", bag, -10, 12), ("tower", tower, -12, 16), ("swords", swords, 0, 0), ("helmet", helmet, -20, 8), ("flag", flag_, -8, 6), ("ticket", ticket, -14, 8),
         ("clock", clock, -16, 8), ("cards", cards, -10, 6), ("heart", heart, -14, 6), ("globe", globe, 0, 12), ("crown", crown_, -14, 16),
         ("lg1", medal(rgb("d8854a"), rgb("ffb888"), rgb("8a5a3a")), -10, 4), ("lg2", medal(rgb("b8c4dc"), rgb("f0f4ff"), rgb("6a7aa0")), -10, 4), ("lg3", medal(rgb("ffc02a"), rgb("ffec9a"), rgb("d8432f")), -10, 4),
         ("lg4", medal(rgb("5ae0d0"), rgb("d0fff8"), rgb("1a8a98")), -10, 4), ("lg5", medal(rgb("6a9aff"), rgb("d8e8ff"), rgb("3a3ad8")), -10, 4), ("lg6", medal(rgb("d85aff"), rgb("ffd8ff"), rgb("6a1ac8")), -10, 4),
         ("chest1", chest_(1), -24, 20), ("chest2", chest_(2), -24, 20), ("chest3", chest_(3), -24, 20), ("chest4", chest_(4), -24, 20), ("open1", open_(1), -24, 24), ("open2", open_(2), -24, 24), ("open3", open_(3), -24, 24), ("open4", open_(4), -24, 24)]
PX = 160
for name, fn, yaw, tilt in NAMES:
    if only and name not in only:
        continue
    g = fn().oriented()
    a = tagged(arrays(g, 52, ao_with(g, bvh_of([g]), 0.35, 0.5, -99)), 0)
    sc = look.scene(PX * 2, PX * 2, 48, transparent=True, sun=(-0.55, 0.7, 0.7), power=3.5)
    m = mat(0, 0, 0, yaw)
    look.obj(name, a, look.material(), m)
    p = a["pos"] @ m[:3, :3].T
    t = math.radians(tilt)
    u, v = p[:, 0], p[:, 1] * math.cos(t) - p[:, 2] * math.sin(t)
    cx, cy = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
    size = max(np.ptp(u), np.ptp(v)) * 1.05
    tg = V(cx, cy * math.cos(t), -cy * math.sin(t))
    look.camera(sc, tuple(tg + V(0, math.sin(t), math.cos(t)) * 20), tuple(tg), ortho=size)
    path = os.path.join(OUT, "i_" + name + ".png")
    look.render(sc, path)
    im = bpy.data.images.load(path)
    im.scale(PX, PX)
    im.save(filepath=path)
    print("ICON", name, flush=True)

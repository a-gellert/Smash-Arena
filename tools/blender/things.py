"""Moving and breaking things of the arenas, things that heroes leave and throw, chests. Sizes are those of src/data/arenas_db.lua."""
from figure import *  # noqa: F403
from heroes_a import bomb

W_ = (1.0, 1.0, 1.0)
R_, B_, Y_, GR_, PK_, VI_, OR_, CY_ = rgb("ff3f55"), rgb("3f8cff"), rgb("ffd23a"), rgb("5fd84a"), rgb("ff6fb8"), rgb("9a5cff"), rgb("ff8f2a"), rgb("4af0ff")


def wedges(g, n, cols, off=0.0):
    g.f = [(i, cols[int(math.floor((math.atan2(g.fc(i).x, g.fc(i).z) + off) / (2 * math.pi) * n)) % len(cols)], k) for i, _, k in g.f]
    return g


def bumper():
    """The big drum in the middle of the training yard. Part 1 is squeezed by a blow."""
    r = 1.55
    b = lathe([(0.0, 0.0), (r * 0.98, 0.0), (r, 0.06), (r, 0.18), (r * 0.93, 0.22)], 36, rgb("6a4630"), SKIN)
    t = wedges(lathe([(r * 0.90, 0.20), (r * 0.98, 0.32), (r, 0.55), (r * 0.98, 0.78), (r * 0.88, 0.92)], 40, R_, PAINT), 20, [R_, W_])
    t += torus((0, 0.92, 0), r * 0.87, 0.085, 40, 7, Y_, METAL) + torus((0, 0.22, 0), r * 0.93, 0.07, 40, 6, Y_, METAL)
    t += lathe([(r * 0.86, 0.90), (r * 0.60, 1.00), (0.0, 1.05)], 36, rgb("fff4dc"), SKIN)
    t += plate([((0.92 if i % 2 == 0 else 0.44) * math.sin(i * math.pi / 5), (0.92 if i % 2 == 0 else 0.44) * math.cos(i * math.pi / 5)) for i in range(10)], 0.05, R_, PAINT, 0.10).rot(rx=-90).move(0, 1.05, 0)
    t += ellipsoid((0, 1.10, 0), (0.25, 0.13, 0.25), 16, 7, Y_, GLOW)
    return [(b, 0, (0, 0, 0)), (t, 1, (0, 0.2, 0))]


def shroom():
    g = lathe([(0.0, 0.0), (0.62, 0.0), (0.66, 0.10), (0.52, 0.30), (0.50, 0.46)], 18, rgb("fff0d8"), SKIN)
    t = lathe([(0.0, 0.42), (0.80, 0.42), (0.98, 0.50), (1.0, 0.62), (0.90, 0.84), (0.62, 1.02), (0.30, 1.10), (0.0, 1.12)], 26, R_, PAINT) + lathe([(0.0, 0.40), (0.84, 0.40), (0.84, 0.44)], 22, rgb("ffe8d0"), SKIN)
    for i in range(6):
        a = i * math.pi / 3
        t += ellipsoid((math.sin(a) * 0.68, 0.93, math.cos(a) * 0.68), (0.17, 0.07, 0.17), 12, 6, W_, SKIN).rot(rx=0)
    t += ellipsoid((0, 1.10, 0), (0.24, 0.07, 0.24), 14, 6, W_, SKIN)
    for s in (-1, 1):  # a face under the cap
        g += ellipsoid((s * 0.17, 0.24, 0.52), (0.06, 0.08, 0.04), 9, 6, INK, SKIN) + ellipsoid((s * 0.30, 0.16, 0.50), (0.06, 0.035, 0.03), 8, 5, rgb("ffa8a0"), SKIN)
    return [(g, 0, (0, 0, 0)), (t, 1, (0, 0.3, 0))]


def donut():
    r = 1.15
    t = torus((0, 0.42, 0), r * 0.62, r * 0.38, 34, 14, rgb("e8a455"), SKIN)
    n, m = 60, 9  # the icing runs down in drops
    rows = []
    for j in range(m + 1):
        k = j / m * 2 - 1
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n
            lim = math.radians(82 + 13 * math.sin(a * 7 + 0.5 * (k > 0)) + 7 * math.sin(a * 4 + 1 + 2 * (k > 0)))
            f = k * lim
            q = r * (0.418 - 0.035 * abs(k) ** 6)
            row.append(V(math.sin(a) * (r * 0.62 + math.sin(f) * q), 0.42 + math.cos(f) * q, math.cos(a) * (r * 0.62 + math.sin(f) * q)))
        rows.append(row)
    ic = loft(rows, PK_, PAINT, flip=False)
    if ic.f and (lambda i: (ic.v[i[1]] - ic.v[i[0]]).cross(ic.v[i[2]] - ic.v[i[0]]).y)(ic.f[len(ic.f) // 2][0]) < 0:
        ic.f = [turned_over(f) for f in ic.f]
    t += ic
    rnd = np.random.default_rng(3)
    for i in range(34):
        a, q = i * 2.4, rnd.uniform(-0.6, 0.6)
        rr = r * 0.62 + math.sin(q) * r * 0.40
        t += tube([(-0.07, 0, 0), (0.07, 0, 0)], 0.032, 6, (W_, Y_, CY_, GR_, VI_)[i % 5], SKIN).rot(ry=rnd.uniform(0, 180)).move(math.sin(a) * rr, 0.45 + math.cos(q) * r * 0.405, math.cos(a) * rr)
    return [(t, 1, (0, 0, 0))]


def pinball():
    b = lathe([(0.0, 0.0), (0.98, 0.0), (1.0, 0.06), (0.92, 0.14)], 28, rgb("2f2a78"), PAINT) + torus((0, 0.12, 0), 0.93, 0.05, 28, 5, CY_, GLOW)
    t = lathe([(0.70, 0.12), (0.72, 0.62)], 26, rgb("5a4ae0"), PAINT) + lathe([(0.70, 0.60), (0.98, 0.66), (1.0, 0.76), (0.90, 0.86), (0.55, 0.96), (0.0, 1.0)], 28, rgb("ff3fa8"), PAINT)
    t += torus((0, 0.72, 0), 0.99, 0.055, 30, 6, Y_, GLOW) + plate([((0.52 if i % 2 == 0 else 0.25) * math.sin(i * math.pi / 5), (0.52 if i % 2 == 0 else 0.25) * math.cos(i * math.pi / 5)) for i in range(10)], 0.05, Y_, GLOW).rot(rx=-90).move(0, 0.97, 0)
    return [(b, 0, (0, 0, 0)), (t, 1, (0, 0.1, 0))]


def tombpillar():
    c, c2 = rgb("97a2d6"), rgb("7682ba")
    g = lathe([(0.0, 0.0), (0.80, 0.0), (0.80, 0.20), (0.70, 0.28), (0.60, 0.34), (0.56, 1.00), (0.66, 1.08), (0.78, 1.14), (0.78, 1.30), (0.0, 1.32)], 8, c, SKIN, phase=math.pi / 8)
    g += torus((0, 0.68, 0), 0.60, 0.06, 16, 5, c2, SKIN) + skull(1.7, BONE, rgb("6affc0"), True).move(0, 1.62, 0.0)
    return [(g, 0, (0, 0, 0))]


def mast():
    g = lathe([(0.0, 0.0), (0.75, 0.0), (0.75, 0.16), (0.62, 0.24), (0.42, 0.28), (0.38, 1.9), (0.0, 1.9)], 18, rgb("a8683a"), SKIN)
    for y in (0.55, 0.72, 0.89):
        g += torus((0, y, 0), 0.41, 0.075, 18, 6, rgb("f0dcae"), SKIN)
    g += torus((0, 0.26, 0), 0.50, 0.08, 18, 6, GOLD, METAL) + lathe([(0.36, 1.55), (0.66, 1.70), (0.70, 2.05), (0.62, 2.05), (0.58, 1.78), (0.0, 1.74)], 16, rgb("8a5230"), SKIN) + torus((0, 2.05, 0), 0.66, 0.05, 18, 5, GOLD, METAL)
    g += tube([(0, 1.7, 0), (0, 3.0, 0)], 0.055, 8, rgb("6a4028"), SKIN) + skull(0.01, BONE)
    f = [[V(0.05 + 0.24 * i, 2.98 - 0.02 * i, 0.10 * math.sin(i * 1.1)), V(0.05 + 0.24 * i, 2.30 - 0.02 * i, 0.10 * math.sin(i * 1.1 + 0.4))] for i in range(6)]
    fl = loft(f, INK, SKIN, closed=False) + loft(f, INK, SKIN, closed=False, flip=True) + skull(0.95, W_).scale(1, 1, 0.35).move(0.62, 2.66, 0.10)
    return [(g, 0, (0, 0, 0)), (fl, 6, (0, 2.6, 0))]


def pipe():
    g = lathe([(0.0, 0.0), (0.70, 0.0), (0.70, 0.14), (0.56, 0.18), (0.50, 0.24), (0.50, 0.95), (0.62, 1.0), (0.66, 1.06), (0.66, 1.26), (0.58, 1.30), (0.48, 1.30), (0.46, 1.10), (0.0, 1.10)], 20, rgb("e87a3a"), METAL)
    for i in range(8):
        a = i * math.pi / 4
        g += lathe([(0.0, 0.14), (0.055, 0.14), (0.045, 0.20), (0.0, 0.205)], 6, STEEL, METAL).move(math.sin(a) * 0.62, 0, math.cos(a) * 0.62)
    w = torus((0, 0, 0), 0.20, 0.04, 14, 5, R_, SKIN).rot(rx=90) + tube([(-0.2, 0, 0), (0.2, 0, 0)], 0.03, 5, R_, SKIN) + tube([(0, -0.2, 0), (0, 0.2, 0)], 0.03, 5, R_, SKIN) + tube([(0, 0, -0.14), (0, 0, 0.03)], 0.05, 6, STEEL, METAL)
    return [(g + w.move(0, 0.60, 0.62), 0, (0, 0, 0))]


def coil():
    g = lathe([(0.0, 0.0), (0.95, 0.0), (0.95, 0.16), (0.80, 0.26), (0.58, 0.32), (0.44, 0.40), (0.36, 1.35), (0.0, 1.35)], 20, rgb("e4e8fa"), SKIN) + torus((0, 0.20, 0), 0.90, 0.06, 24, 5, GOLD, METAL)
    for i in range(5):
        g += torus((0, 0.52 + i * 0.17, 0), 0.46 - i * 0.025, 0.06, 18, 6, rgb("d8783a"), METAL)
    t = ellipsoid((0, 1.66, 0), (0.44, 0.40, 0.44), 20, 12, GOLD, METAL) + torus((0, 1.66, 0), 0.50, 0.06, 20, 6, rgb("9adcff"), GLOW)
    return [(g + t, 0, (0, 0, 0))]


def obelisk():
    c = rgb("e8c484")
    g = rbox((0, 0.12, 0), (1.1, 0.24, 1.1), 0.05, rgb("d8ae68"), SKIN)
    g += loft([ring(0, 0.22, 0, 0.60, 0.60, 4, math.pi / 4), ring(0, 1.30, 0, 0.44, 0.44, 4, math.pi / 4)], c, SKIN, cap0=True, cap1=True) + loft([ring(0, 1.28, 0, 0.48, 0.48, 4, math.pi / 4), ring(0, 1.68, 0, 0.004, 0.004, 4, math.pi / 4)], Y_, METAL, cap0=True)
    for a in range(0, 360, 90):
        g += (rbox((0, 0.55, 0.36), (0.30, 0.09, 0.05), 0.015, rgb("35a8b8"), SKIN) + ellipsoid((0, 0.88, 0.325), (0.12, 0.10, 0.04), 12, 6, rgb("35a8b8"), GLOW)).rot(ry=a)
    return [(g, 0, (0, 0, 0))]


def ice():
    g = rbox((0, 0.62, 0), (1.52, 1.24, 1.52), 0.22, rgb("8fe0ff"), GLASS)
    for (x, y, z, s) in ((0.30, 1.28, 0.1, 0.5), (-0.36, 1.20, -0.2, 0.42)):
        g += rbox((x, y, z), (s, s * 0.8, s), 0.09, rgb("b8f0ff"), GLASS).rot(ry=30 * x * 3, pivot=(x, y, z))
    g += lathe([(0.0, 1.22), (0.70, 1.20), (0.76, 1.26), (0.62, 1.36), (0.0, 1.40)], 14, rgb("f8fcff"), SKIN).rot(ry=8)
    g += tube([(-0.5, 0.9, 0.765), (-0.25, 0.65, 0.77), (-0.35, 0.35, 0.765)], 0.022, 5, W_, SKIN) + tube([(0.45, 1.0, 0.765), (0.55, 0.7, 0.765)], 0.022, 5, W_, SKIN)
    return [(g, 0, (0, 0, 0))]


def cupcake():
    g = lathe([(0.0, 0.0), (0.46, 0.0), (0.64, 0.55), (0.0, 0.56)], 24, rgb("ff5a9a"), SKIN)
    wedges(g, 24, [rgb("ff5a9a"), rgb("ffd8ea")])
    for i, (r, y) in enumerate(((0.62, 0.62), (0.48, 0.82), (0.30, 0.99))):
        g += torus((0, y, 0), r * 0.62, r * 0.42, 22, 8, (rgb("fff4e8"), rgb("ffd0e4"), rgb("fff4e8"))[i], SKIN)
    g += ellipsoid((0, 1.18, 0), (0.17, 0.17, 0.17), 14, 9, R_, PAINT) + tube([(0, 1.3, 0), (0.05, 1.46, 0), (0.16, 1.52, 0)], 0.018, 5, rgb("4a8a2a"), SKIN)
    for i in range(12):
        a = i * 2.4
        g += ellipsoid((math.sin(a) * 0.46, 0.80, math.cos(a) * 0.46), (0.045, 0.045, 0.045), 7, 5, (CY_, Y_, GR_)[i % 3], SKIN)
    return [(g, 0, (0, 0, 0))]


def barrel():
    g = lathe([(0.0, 0.0), (0.54, 0.0), (0.66, 0.30), (0.70, 0.55), (0.66, 0.80), (0.54, 1.08), (0.48, 1.08), (0.46, 1.02), (0.0, 1.02)], 22, rgb("e8432f"), SKIN)
    wedges(g, 22, [rgb("e8432f"), rgb("d8381f")])
    for y, r in ((0.20, 0.635), (0.90, 0.635)):
        g += torus((0, y, 0), r, 0.05, 22, 5, rgb("3a3a48"), METAL)
    g += skull(1.15, W_).scale(1, 1, 0.45).move(0, 0.58, 0.66) + tube([(0, 1.0, 0), (0.04, 1.26, 0.02), (0.16, 1.38, 0.04)], 0.035, 7, rgb("e8d8b0"), SKIN) + ellipsoid((0.17, 1.41, 0.04), (0.07, 0.07, 0.07), 8, 6, rgb("ffb02a"), GLOW)
    g += lathe([(0.0, 1.025), (0.40, 1.025), (0.0, 1.04)], 18, rgb("2a2028"), SKIN)
    return [(g, 0, (0, 0, 0))]


def spikes():
    """Part 1 goes up and down."""
    g = Geo()
    for i in range(4):
        for j in range(4):
            x, z = (i - 1.5) * 2.6 / 4.5, (j - 1.5) * 2.4 / 4.5
            g += lathe([(0.14, -0.2), (0.135, 0.08), (0.10, 0.34), (0.045, 0.62), (0.0, 0.80)], 8, rgb("dfe6f6"), METAL).move(x, 0, z)
            g += torus((x, 0.12, z), 0.12, 0.02, 8, 4, rgb("ff5a4a"), SKIN)
    return [(g, 1, (0, 0, 0))]


def saw():
    n = 14
    p = []
    for i in range(n):
        a = 2 * math.pi * i / n
        p += [(0.95 * math.sin(a), 0.95 * math.cos(a)), (0.74 * math.sin(a + 0.10), 0.74 * math.cos(a + 0.10)), (0.76 * math.sin(a + 0.30), 0.76 * math.cos(a + 0.30))]
    g = plate(p, 0.05, rgb("e4eaf8"), METAL, 0.0, (0, 0)).rot(rx=-90).move(0, 0.42, 0)
    g += lathe([(0.0, 0.30), (0.40, 0.30), (0.40, 0.54), (0.30, 0.62), (0.0, 0.64)], 18, R_, PAINT) + lathe([(0.0, 0.60), (0.15, 0.60), (0.13, 0.72), (0.0, 0.73)], 6, STEEL, METAL)
    g += lathe([(0.50, 0.485), (0.60, 0.485)], 24, rgb("9aa4bc"), METAL)
    b = lathe([(0.0, 0.0), (0.30, 0.0), (0.30, 0.34), (0.0, 0.34)], 12, rgb("4a5470"), METAL)
    return [(b, 0, (0, 0, 0)), (g, 1, (0, 0.4, 0))]


def spinner():
    L, w = 4.6, 0.5
    g = rbox((0, 0.50, 0), (L, 0.34, w * 0.86), 0.15, rgb("4a3fd0"), PAINT)
    for s in (-1, 1):
        g += lathe([(0.0, 0.22), (0.34, 0.22), (0.40, 0.32), (0.40, 0.68), (0.32, 0.80), (0.0, 0.82)], 18, rgb("ff3fa8"), PAINT).move(s * L / 2, 0, 0) + torus((s * L / 2, 0.50, 0), 0.41, 0.05, 18, 5, Y_, GLOW)
        for k in range(3):
            g += plate([(-0.12, -0.12), (0.06, -0.12), (0.20, 0), (0.06, 0.12), (-0.12, 0.12), (0.02, 0)], 0.02, CY_, GLOW, 0, (0.05, 0)).rot(rx=-90, ry=0 if s > 0 else 180).move(s * (0.75 + k * 0.42), 0.68, 0)
    g += lathe([(0.0, 0.0), (0.62, 0.0), (0.62, 0.12), (0.48, 0.20), (0.48, 0.78), (0.36, 0.90), (0.0, 0.94)], 22, rgb("5a4ae0"), PAINT) + torus((0, 0.80, 0), 0.44, 0.05, 20, 5, CY_, GLOW) + ellipsoid((0, 0.94, 0), (0.2, 0.1, 0.2), 14, 6, Y_, GLOW)
    return [(g, 0, (0, 0, 0))]


def dragonhead():
    """Breathes along +X."""
    c, d = rgb("7a5a78"), rgb("4e3a50")
    g = rbox((0, 0.42, 0), (0.9, 0.84, 1.25), 0.16, d, SKIN)
    m = ellipsoid((0.0, 0.98, 0), (0.56, 0.44, 0.52), 20, 12, c, SKIN) + rbox((0.55, 0.99, 0), (0.72, 0.25, 0.62), 0.11, c, SKIN) + ellipsoid((0.80, 1.06, 0), (0.20, 0.13, 0.30), 14, 9, c, SKIN)
    for s in (-1, 1):
        m += tube([(-0.10, 1.26, s * 0.26), (0.30, 1.30, s * 0.32), (0.56, 1.20, s * 0.26)], [0.10, 0.12, 0.05], 9, c, SKIN)  # brows
        m += torus((0, 0, 0), 0.06, 0.035, 12, 6, d, SKIN).rot(rx=s * 40, rz=-50).move(0.93, 1.13, s * 0.16)
    h = fuse(m, 900, 0.032, 2, 1) + fuse(rbox((0.46, 0.64, 0), (0.70, 0.16, 0.52), 0.075, c, SKIN) + ellipsoid((0.0, 0.70, 0), (0.34, 0.20, 0.44), 16, 9, c, SKIN), 300, 0.032, 2)
    h += ellipsoid((0.46, 0.79, 0), (0.36, 0.09, 0.24), 14, 7, rgb("ff8a2a"), GLOW)
    for s in (-1, 1):
        h += ellipsoid((0.42, 1.17, s * 0.34), (0.13, 0.085, 0.085), 14, 8, rgb("ffd23a"), GLOW) + ellipsoid((0.47, 1.17, s * 0.405), (0.030, 0.075, 0.03), 9, 6, INK, SKIN)
        h += horn(1, [(-0.12, 1.24, s * 0.26), (-0.42, 1.50, s * 0.46), (-0.56, 1.78, s * 0.46), (-0.44, 2.02, s * 0.36)], 0.15, BONE, GOLD)
        for x, L in ((0.42, 0.14), (0.58, 0.17), (0.74, 0.20), (0.88, 0.17)):
            h += cone((x, 0.89, s * 0.25), (x + 0.02, 0.89 - L, s * 0.26), 0.050, 7, BONE, SKIN)
        for x in (0.50, 0.68):
            h += cone((x, 0.70, s * 0.20), (x, 0.84, s * 0.21), 0.042, 7, BONE, SKIN)
    for i in range(4):
        h += cone((-0.02 - i * 0.14, 1.36 - i * 0.09, 0), (-0.14 - i * 0.16, 1.60 - i * 0.13, 0), 0.09, 7, d, SKIN)
    return [(g, 0, (0, 0, 0)), (h, 2, (0, 0.8, 0))]


def cannon():
    """Shoots along +X."""
    g = rbox((-0.10, 0.22, 0), (1.15, 0.22, 0.80), 0.06, rgb("a8683a"), SKIN)
    for s in (-1, 1):
        g += rbox((-0.1, 0.44, s * 0.34), (0.90, 0.34, 0.12), 0.04, rgb("8a5230"), SKIN)
        for x in (-0.45, 0.30):
            g += lathe([(0.0, -0.06), (0.20, -0.06), (0.20, 0.06), (0.0, 0.06)], 14, rgb("6a3f24"), SKIN).rot(rx=90).move(x, 0.18, s * 0.46) + ellipsoid((x, 0.18, s * 0.53), (0.06, 0.06, 0.03), 8, 5, GOLD, METAL)
    b = lathe([(0.0, -0.62), (0.18, -0.60), (0.30, -0.48), (0.32, -0.20), (0.26, 0.10), (0.24, 0.55), (0.31, 0.60), (0.31, 0.74), (0.20, 0.76), (0.18, 0.45), (0.0, 0.45)], 18, rgb("3a3f52"), METAL)
    b += torus((0, -0.20, 0), 0.32, 0.04, 18, 5, GOLD, METAL) + torus((0, 0.30, 0), 0.26, 0.035, 18, 5, GOLD, METAL) + ellipsoid((0, -0.70, 0), (0.09, 0.10, 0.09), 9, 6, rgb("3a3f52"), METAL)
    return [(g, 0, (0, 0, 0)), (b.rot(rz=-90).move(0, 0.70, 0), 2, (-0.1, 0.7, 0))]


def portal():
    """A standing ring lying on the floor: paint1 is its colour."""
    g = Geo()
    for i in range(6):
        g += torus((0, 0.16, 0), 0.98, 0.10, 40, 7, STEEL, METAL, arc=(i * 60 + 5, i * 60 + 45))
        a = math.radians(i * 60 - 5)
        g += rbox((0, 0.17, 0.98), (0.26, 0.24, 0.30), 0.06, W_, TGLOW).rot(ry=i * 60 - 5)
    return [(g, 0, (0, 0, 0))]


def turret():
    g = lathe([(0.0, 0.0), (0.42, 0.0), (0.44, 0.10), (0.30, 0.18), (0.16, 0.24), (0.16, 0.44), (0.0, 0.44)], 14, rgb("5a6480"), METAL) + torus((0, 0.09, 0), 0.43, 0.04, 18, 5, W_, TGLOW)
    h = rbox((0, 0.62, 0), (0.46, 0.36, 0.44), 0.10, rgb("ffb52a"), SKIN) + ellipsoid((0, 0.68, 0.22), (0.10, 0.10, 0.05), 10, 6, CY_, GLOW)
    for s in (-1, 1):
        h += tube([(s * 0.17, 0.56, 0.10), (s * 0.17, 0.56, 0.56)], [0.075, 0.065], 9, STEEL, METAL) + tube([(s * 0.17, 0.56, 0.50), (s * 0.17, 0.56, 0.62)], 0.09, 9, INK, METAL)
    return [(g, 0, (0, 0, 0)), (h, 2, (0, 0.5, 0))]


def trap():
    g = torus((0, 0.06, 0), 0.48, 0.05, 20, 5, STEEL, METAL) + lathe([(0.0, 0.03), (0.20, 0.03), (0.22, 0.07), (0.0, 0.09)], 14, W_, TEAM)
    for i in range(12):
        a = i * math.pi / 6
        g += cone((math.sin(a) * 0.48, 0.06, math.cos(a) * 0.48), (math.sin(a) * 0.40, 0.34, math.cos(a) * 0.40), 0.06, 5, STEEL, METAL)
    return [(g, 0, (0, 0, 0))]


def cake():
    g = lathe([(0.0, 0.0), (0.58, 0.0), (0.62, 0.03), (0.0, 0.05)], 20, W_, METAL) + lathe([(0.0, 0.05), (0.44, 0.05), (0.44, 0.40), (0.0, 0.42)], 20, rgb("ffd8a0"), SKIN) + torus((0, 0.22, 0), 0.44, 0.04, 20, 5, rgb("ff6a9a"), SKIN) + torus((0, 0.42, 0), 0.38, 0.08, 20, 6, W_, SKIN) + lathe([(0.0, 0.42), (0.40, 0.42), (0.38, 0.47), (0.0, 0.48)], 20, rgb("ff8ab8"), SKIN)
    for i in range(6):
        a = i * math.pi / 3
        g += ellipsoid((math.sin(a) * 0.38, 0.54, math.cos(a) * 0.38), (0.07, 0.07, 0.07), 8, 6, R_, PAINT)
    return [(g + tube([(0, 0.46, 0), (0, 0.74, 0)], 0.035, 7, CY_, SKIN) + ellipsoid((0, 0.82, 0), (0.05, 0.09, 0.05), 7, 6, rgb("ffd23a"), GLOW), 0, (0, 0, 0))]


def coin():
    g = lathe([(0.0, -0.045), (0.24, -0.045), (0.27, -0.02), (0.27, 0.02), (0.24, 0.045), (0.0, 0.045)], 20, rgb("ffc52a"), METAL) + torus((0, 0, 0), 0.245, 0.03, 20, 5, rgb("ffe27a"), METAL)
    return [((g + star5(0.14, 0.055, rgb("fff0a0"), METAL).rot(rx=90)).rot(rx=90), 0, (0, 0, 0))]


def arrow():
    """Missiles fly along +Z."""
    g = tube([(0, 0, -0.5), (0, 0, 0.4)], 0.035, 6, WOOD, SKIN) + cone((0, 0, 0.36), (0, 0, 0.66), 0.10, 6, STEEL, METAL)
    for a in range(0, 360, 120):
        g += rbox((0, 0.09, -0.40), (0.02, 0.14, 0.26), 0.005, R_, SKIN).rot(rz=a)
    return [(g, 0, (0, 0, 0))]


def ballshot():
    return [(ball((0, 0, 0), 0.24, rgb("34344a"), METAL, 16, 10) + ball((-0.09, 0.10, 0.14), (0.05, 0.04, 0.03), W_, SKIN, 7, 5), 0, (0, 0, 0))]


def orb():
    g = ball((0, 0, 0), 0.17, W_, TGLOW, 14, 9) + ball((0, 0, 0), 0.10, W_, GLOW, 10, 7)
    return [(g, 0, (0, 0, 0))]


def crown():
    f = Geo()
    rr = [[V(math.sin(a) * 0.40 * j, y if y else 0.24 + 0.22 * abs(math.cos(a * 2.5)) ** 1.5, math.cos(a) * 0.40 * j) for a in np.linspace(0, 2 * math.pi, 31)[:-1]] for j, y in ((1.0, 0.0001), (1.06, 0.16), (1.14, None))]
    f += loft(rr, GOLD, METAL) + loft([[p * 0.95 for p in r] for r in rr], rgb("d89a20"), METAL, flip=True) + torus((0, 0.02, 0), 0.40, 0.05, 24, 6, GOLD, METAL)
    for i in range(5):
        a = i * math.pi * 0.4
        f += ball((math.sin(a) * 0.46, 0.50, math.cos(a) * 0.46), 0.055, R_, PAINT, 9, 6) + ball((math.sin(a + 0.63) * 0.42, 0.10, math.cos(a + 0.63) * 0.42), 0.05, CY_, GLASS, 9, 6)
    return [(f, 0, (0, 0, 0))]


def stars():
    g = Geo()
    for i in range(3):
        a = i * math.pi * 2 / 3
        g += star5(0.17, 0.04, Y_, GLOW).rot(rx=-30).move(math.sin(a) * 0.52, 0, math.cos(a) * 0.52)
    return [(g, 0, (0, 0, 0))]


def icecap():
    """Ice on a slowed hero: a ring of crystals round the stand."""
    g = Geo()
    for i in range(9):
        a = i * 2 * math.pi / 9
        g += crystal(rgb("a8ecff"), 0.16, 0.62 + 0.2 * (i % 3)).move(0, 0.16, 0).rot(rx=26).rot(ry=math.degrees(a)).move(math.sin(a) * 0.86, 0.12, math.cos(a) * 0.86)
    return [(g, 0, (0, 0, 0))]


def treasure(kind):
    """A heap of coins with stones, up to 0.3 high."""
    rnd = np.random.default_rng(kind)
    hill = lambda x, z: 0.27 * max(0.0, 1 - (x / 0.92) ** 2) * max(0.0, 1 - (z / 0.66) ** 2)
    g = Geo()
    gold = [rgb("ffd84a"), rgb("ffe676"), rgb("ffc62e")]
    k = 0
    for iz in range(6): # rows from the back to the front, the coins lie like scales
        for ix in range(10):
            x = -0.76 + ix * 0.169 + (iz % 2) * 0.06 + float(rnd.uniform(-0.03, 0.03))
            z = -0.50 + iz * 0.195 + float(rnd.uniform(-0.03, 0.03))
            y = hill(x, z)
            c = lathe([(0.136, -0.024), (0.136, 0.018), (0.096, 0.020), (0.0, 0.010)], 9, gold[k % 3], PAINT)
            g += c.rot(rx=float(rnd.uniform(5, 34)) + z * 40, rz=-x * 26 + float(rnd.uniform(-16, 16))).move(x, y + 0.035, z)
            k += 1
    stones = ((rgb("3fe08a"), rgb("4fb8ff")), (rgb("28e0f0"), rgb("5a8cff"), rgb("3fe08a")), (rgb("ff4a6a"), rgb("3fe08a"), rgb("4fb8ff"), rgb("ffffff")), (rgb("ff5ae0"), rgb("b45aff"), rgb("28e0f0"), rgb("ff4a6a"), rgb("ffffff")))[kind - 1]
    for i, c in enumerate(stones):
        x, z = -0.55 + 1.1 * i / max(1, len(stones) - 1), 0.22 if i % 2 else -0.02
        g += crystal(c, 0.11, 0.26).rot(rx=30 - 50 * (i % 2), rz=35 * (1 if i % 3 else -1)).move(x, hill(x, z) + 0.12, z)
    return g


def chest(kind):
    """Part 2 is the lid (the hinge at the back)."""
    body, trim, gem = ((rgb("b8743c"), rgb("9aa4bc"), GR_), (rgb("7f92c8"), rgb("e4eaf8"), CY_), (rgb("e84a5a"), GOLD, rgb("ffe04a")), (rgb("7a3fd8"), GOLD, rgb("ff5ae0")))[kind - 1]
    w, d, h = 1.0, 0.70, 0.62
    code = SKIN if kind == 1 else PAINT
    g = Geo()
    if kind == 1:
        for i in range(4):
            g += rbox((0, 0.09 + i * 0.145, 0), (w * 2 * 0.96, 0.135, d * 2 * 0.96), 0.03, tuple(v * (0.92 + 0.08 * (i % 2)) for v in body), SKIN)
    else:
        g += rbox((0, h / 2, 0), (w * 2 * 0.96, h, d * 2 * 0.96), 0.08, body, code)
    for x in (-0.94, 0.94):
        for z in (-0.64, 0.64):
            g += rbox((x, h / 2 + 0.01, z), (0.17, h + 0.06, 0.17), 0.04, trim, METAL)
    g += rbox((0, 0.03, 0), (2.02, 0.12, 1.44), 0.04, trim, METAL) + rbox((0, h - 0.01, 0), (2.0, 0.10, 1.42), 0.03, trim, METAL)
    g += rbox((0, h + 0.05, 0), (1.80, 0.02, 1.24), 0.005, rgb("a8620c"), SKIN)
    for s in (-1, 1): # the edge that holds the gold
        g += rbox((0, h + 0.075, s * 0.655), (1.98, 0.07, 0.10), 0.02, trim, METAL) + rbox((s * 0.93, h + 0.075, 0), (0.12, 0.07, 1.36), 0.02, trim, METAL)
    g += treasure(kind).move(0, h + 0.05, 0)
    if kind >= 3:
        for s in (-1, 1):
            g += star5(0.17, 0.04, trim, METAL).move(s * 0.55, 0.32, 0.69)
    if kind == 4:
        for s in (-1, 1):
            g += tube([(s * 1.0, 0.36, 0), (s * 1.26, 0.55, 0), (s * 1.30, 0.86, 0.0)], [0.11, 0.09, 0.015], 8, GOLD, METAL)
    lid = Geo()
    n = 14
    prof = [(math.cos(math.pi * i / (n - 1)) * d, math.sin(math.pi * i / (n - 1)) * 0.46) for i in range(n)]
    def arch(x0, x1, k0, k1, c, cd): # a bent board: the lid is hollow
        q = Geo()
        for i in range(n - 1):
            (za, ya), (zb, yb) = prof[i], prof[i + 1]
            four = [(za * k0, ya * k0), (zb * k0, yb * k0), (zb * k1, yb * k1), (za * k1, ya * k1)]
            q += loft([[V(x0, y, z) for z, y in four], [V(x1, y, z) for z, y in four]], c, cd, cap0=True, cap1=True).oriented()
        return q
    dark = tuple(v * 0.36 + 0.03 for v in body)
    lid += arch(-0.96, 0.96, 1.0, 0.92, body, code) + arch(-0.90, 0.90, 0.92, 0.87, dark, SKIN)
    for x0, x1 in ((-1.02, -0.80), (0.80, 1.02), (-0.13, 0.13)):
        lid += arch(x0, x1, 1.07, 0.98, trim, METAL)
    for s in (-1, 1):
        for x0, x1, k, c, cd in ((s * 0.96, s * 0.93, 1.0, body, code), (s * 0.93, s * 0.89, 0.92, dark, SKIN)):
            lid += loft([[V(min(x0, x1), y * k, z * k) for z, y in prof], [V(max(x0, x1), y * k, z * k) for z, y in prof]], c, cd, cap0=True, cap1=True).oriented()
        lid += rbox((0, 0.02, s * 0.68), (2.02, 0.10, 0.10), 0.03, trim, METAL) + rbox((s * 0.96, 0.02, 0), (0.12, 0.10, 1.46), 0.03, trim, METAL)
        lid += arch(s * 0.47 - 0.05, s * 0.47 + 0.05, 0.87, 0.82, trim, METAL)
    lid += rbox((0, -0.04, d * 1.06), (0.42, 0.40, 0.14), 0.06, trim, METAL) + ellipsoid((0, -0.04, d * 1.06 + 0.08), (0.12, 0.13, 0.07), 14, 8, gem, GLOW)
    if kind == 4:
        lid += crystal(rgb("ff8af0"), 0.17, 0.5).move(0, 0.66, 0)
    if kind >= 3:
        for s in (-1, 1):
            lid += ball((s * 0.47, 0.44, 0.18), 0.09, gem, GLASS, 12, 8)
    lid.move(0, h + 0.06, 0)
    return [(g, 0, (0, 0, 0)), (lid, 2, (0, h + 0.06, -d))]


def podium():
    c, d = rgb("6a5ae8"), rgb("4a3cc0")
    g = lathe([(0.0, 0.0), (2.05, 0.0), (2.10, 0.06), (2.10, 0.26), (1.98, 0.34), (1.70, 0.36)], 48, d, PAINT) + lathe([(1.72, 0.30), (1.74, 0.62), (1.62, 0.72), (0.0, 0.74)], 48, c, PAINT)
    g += torus((0, 0.35, 0), 1.86, 0.055, 48, 6, GOLD, METAL) + torus((0, 0.70, 0), 1.64, 0.07, 48, 6, GOLD, METAL) + torus((0, 0.745, 0), 1.30, 0.03, 48, 5, CY_, GLOW)
    for i in range(16):
        a = i * math.pi / 8
        g += ball((math.sin(a) * 2.08, 0.16, math.cos(a) * 2.08), 0.075, Y_, GLOW, 8, 6)
    return [(g, 0, (0, 0, 0))]


def bubble():
    g = ball((0, 0, 0), 1.0, W_, SKIN, 28, 18)
    return [(g, 0, (0, 0, 0))]


LIST = [("bumper", bumper), ("shroom", shroom), ("donut", donut), ("pinball", pinball), ("tombpillar", tombpillar), ("mast", mast), ("pipe", pipe), ("coil", coil), ("obelisk", obelisk),
        ("ice", ice), ("cupcake", cupcake), ("barrel", barrel), ("spikes", spikes), ("saw", saw), ("spinner", spinner), ("dragonhead", dragonhead), ("cannon", cannon), ("portal", portal),
        ("turret", turret), ("trap", trap), ("cake", cake), ("coin", coin), ("arrow", arrow), ("ballshot", ballshot), ("orb", orb), ("crown", crown), ("stars", stars), ("icecap", icecap),
        ("chest1", lambda: chest(1)), ("chest2", lambda: chest(2)), ("chest3", lambda: chest(3)), ("chest4", lambda: chest(4)), ("podium", podium), ("bubble", bubble), ("bomb", lambda: [(bomb(), 0, (0, 0, 0))])]


def pack(parts):
    for g, _, _ in parts:
        g.oriented()
    solid = bvh_of([g for g, _, _ in parts])
    return join([tagged(arrays(g, 52, ao_with(g, solid, 0.35, 0.55, -0.01)), i, p) for g, i, p in parts])

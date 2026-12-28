"""Heroes 13-24."""
from figure import *  # noqa: F403


def boxer():
    f = Fig()
    rd, bl = rgb("ff3a48"), rgb("2f7fe8")
    f.legs(DARKSKIN, WHT).torso(DARKSKIN, w=1.10)
    f.add(1, lathe([(0.20, 0.50), (0.36, 0.52), (0.41, 0.62), (0.41, 0.74), (0.37, 0.75)], 20, bl, SKIN, 1.08, 0.86))
    f.add(1, lathe([(0.40, 0.71), (0.435, 0.72), (0.435, 0.80), (0.40, 0.81)], 20, WHT, SKIN, 1.06, 0.86))
    f.arms(DARKSKIN, DARKSKIN, right=(-0.44, 1.06, 0.52), left=(0.54, 0.94, 0.50), r=0.13)
    for s, p in ((-1, (-0.42, 1.08, 0.60)), (1, (0.54, 0.96, 0.58))):
        g = fuse(ball(p, (0.235, 0.225, 0.25), rd, SKIN, 20, 12, 2.3) + ball((p[0], p[1] + 0.02, p[2] + 0.07), (0.225, 0.20, 0.20), rd, SKIN, 18, 11, 2.4) + tube([(p[0] - s * 0.13, p[1] - 0.02, p[2] - 0.10), (p[0] - s * 0.21, p[1] + 0.05, p[2] + 0.02), (p[0] - s * 0.15, p[1] + 0.09, p[2] + 0.15)], [0.09, 0.10, 0.075], 10, rd, SKIN), 460, 0.030, 2, 0)
        g += torus((p[0], p[1] - 0.03, p[2] - 0.22), 0.14, 0.055, 18, 6, WHT, SKIN)
        for k in range(3):
            g += tube([(p[0] - 0.05, p[1] + 0.205 - k * 0.012, p[2] - 0.10 + k * 0.07), (p[0] + 0.05, p[1] + 0.205 - k * 0.012, p[2] - 0.07 + k * 0.07)], 0.014, 5, WHT, SKIN)
        f.add(3 if s < 0 else 4, g)
    f.head(DARKSKIN, chin=0.9)
    h = eyes(iris=rgb("3a2414"), r=0.105) + brows(INK, tilt=22, r=0.042, y=0.18) + nose(rgb("86502f"), 0.085) + mouth(0.24, -0.21, 0.44, teeth=True)
    h += shell((0, 0.02, -0.03), (0.560, 0.535, 0.535), rd, SKIN, 50, 27, 108, 0.05, INK, (0.040, shade(rd, 0.72), SKIN), square=3.0)
    h += torus((0, 0.27, -0.01), 0.515, 0.070, 30, 7, rd, SKIN, 1.0, 0.98) + crest(0.02, -0.03, (0, 0.545, 0.54), 0.045, -48, 100, WHT, SKIN)
    h += rbox((0, 0.27, 0.560), (0.30, 0.10, 0.05), 0.02, WHT, SKIN) + star5(0.045, 0.012, rd, SKIN).move(0, 0.27, 0.588)
    for s in (-1, 1):
        h += ball((s * 0.40, -0.12, 0.24), (0.13, 0.19, 0.15), rd, SKIN, 12, 8)
    f.h(h)
    f.add(1, lathe([(0.0, -0.03), (0.15, -0.03), (0.165, 0.0), (0.15, 0.03), (0.12, 0.03), (0.115, 0.015), (0.0, 0.015)], 22, GOLD, METAL).rot(rx=90).move(0, 0.76, 0.385) + star5(0.09, 0.016, rd, GLASS).move(0, 0.76, 0.405))
    return f


def cactus():
    f = Fig()
    gr, dk, pk = rgb("58c85a"), rgb("348f42"), rgb("ff6fae")

    def ribbed(c, r, h, n=9, **k):
        rings = []
        for i in range(11):
            t = i / 10
            q = r * max(0.0, 1 - abs(t * 2 - 1) ** 3.2) ** 0.5
            rings.append([V(c[0] + math.sin(a) * q * (1 + 0.07 * math.cos(a * n)), c[1] + (t - 0.5) * h, c[2] + math.cos(a) * q * (1 + 0.07 * math.cos(a * n)) * 0.92) for a in np.linspace(0, 2 * math.pi, n * 3 + 1)[:-1]])
        g = loft(rings, gr, SKIN)
        g.f = [(i, dk if math.cos(math.atan2(g.fc(i).x - c[0], g.fc(i).z - c[2]) * n) < -0.3 else col, k2) for i, col, k2 in g.f]
        return g
    f.legs(rgb("c8643a"), LEATHER)
    f.add(1, ribbed((0, 0.86, 0), 0.46, 0.92))
    f.add(1, lathe([(0.38, 0.52), (0.46, 0.55), (0.48, 0.70), (0.44, 0.72)], 20, rgb("e8a24a"), SKIN, 1.0, 0.92))
    for s in (-1, 1):
        a = tube([(s * 0.38, 0.92, 0.04), (s * 0.66, 0.86, 0.10), (s * 0.74, 1.04, 0.14), (s * 0.74, 1.26, 0.14)], [0.12, 0.135, 0.135, 0.10], 10, gr, SKIN)
        for y in (0.96, 1.12, 1.26):
            a += cone((s * 0.84, y, 0.18), (s * 0.95, y + 0.02, 0.22), 0.022, 5, WHT, SKIN)
        f.add(3 if s < 0 else 4, a)
    f.add(4, ball((0.74, 1.38, 0.14), 0.07, pk, SKIN, 10, 7))
    f.h(ribbed((0, -0.035, 0), 0.51, 0.95, 11))
    h = eyes(iris=rgb("5a2f14"), r=0.12, z=0.42) + brows(dk, tilt=18, y=0.21, z=0.45) + mouth(0.26, -0.18, 0.485, c=rgb("1d5a2a"), drop=0.06, r=0.022)
    for s in (-1, 1):
        h += ball((s * 0.33, -0.10, 0.40), (0.075, 0.05, 0.04), rgb("ff9a8a"), SKIN, 9, 5)
        for x, y, z in ((0.44, 0.02, 0.28), (0.50, -0.20, 0.10), (0.36, -0.30, 0.30)):
            h += cone((s * x, y, z), (s * (x + 0.12), y + 0.01, z + 0.07), 0.024, 5, WHT, SKIN)
    # sombrero
    st, rd = rgb("f2c25a"), rgb("e8482f")
    m = lathe([(0.0, 0.32), (0.55, 0.30), (0.76, 0.38), (0.80, 0.47), (0.74, 0.44), (0.52, 0.36), (0.34, 0.37), (0.31, 0.58), (0.20, 0.74), (0.0, 0.77)], 28, st, SKIN)
    m += torus((0, 0.42, 0), 0.345, 0.042, 24, 6, rd, SKIN) + torus((0, 0.465, 0), 0.785, 0.035, 28, 6, rd, SKIN)
    h += m.rot(rx=-8, pivot=(0, 0.35, 0))
    f.h(h)
    fl = Geo()
    for a in range(0, 360, 60):
        fl += ellipsoid((0, 0.09, 0), (0.055, 0.09, 0.03), 9, 6, pk, SKIN).rot(rz=a)
    fl += ball((0, 0, 0.03), 0.05, rgb("ffe24a"), SKIN, 8, 5)
    f.spring(fl.rot(rx=-20).move(0.26, 0.60, 0.26), (0.26, 0.5, 0.2))
    return f


def cook():
    f = Fig()
    rd = rgb("ff5a4a")
    f.legs(rgb("6a7aa0"), INK).torso(WHT, w=1.16, belly=1.12, d=0.95)
    for s in (-1, 1):
        for y in (0.72, 0.86, 1.0):
            f.add(1, ball((s * 0.10, y, 0.40 - abs(y - 0.80) * 0.22), 0.03, GOLD, METAL, 8, 5))
    f.add(1, torus((0, 1.12, 0.0), 0.25, 0.075, 18, 6, rd, SKIN, 1.05, 0.95) + plate([(-0.10, 0.0), (0.10, 0.0), (0.06, -0.2), (-0.06, -0.2)], 0.03, rd, SKIN).rot(rx=-20).move(0, 1.08, 0.31))
    f.arms(WHT, SKN, right=(-0.60, 0.92, 0.34), left=(0.60, 0.80, 0.38), r=0.13)
    l = tube([(0, -0.25, 0), (0, 0.55, 0)], 0.035, 7, WOOD, SKIN)
    l += ellipsoid((0, 0.66, 0.05), (0.18, 0.13, 0.18), 14, 6, STEEL, METAL, -90, 10) + torus((0, 0.67, 0.05), 0.175, 0.025, 14, 5, STEEL, METAL)
    f.add(3, l.rot(rx=14, rz=12).move(-0.62, 0.92, 0.38))
    p = lathe([(0.0, -0.02), (0.30, -0.02), (0.36, 0.06), (0.34, 0.07), (0.28, 0.01), (0.0, 0.01)], 20, rgb("4a4a5e"), METAL)
    p += tube([(0.32, 0.03, 0), (0.70, 0.08, 0)], 0.035, 7, INK, SKIN)
    p += ball((0.02, 0.05, 0), (0.20, 0.035, 0.18), WHT, SKIN, 14, 5) + ball((0.04, 0.09, 0.02), (0.085, 0.05, 0.085), rgb("ffb52a"), SKIN, 10, 6)
    f.add(4, p.rot(ry=140, rx=16).move(0.72, 0.86, 0.62))
    f.head(SKN, chin=1.1)
    h = eyes(iris=rgb("6a4020"), r=0.11) + brows(rgb("4a2c18"), tilt=-8, r=0.045) + nose(rgb("ff9a78"), 0.095) + moustache(rgb("4a2c18"), 0.36, up=0.12, r=0.08) + mouth(0.18, -0.27, 0.40, c=rgb("8a2a34"))
    h += hair_cap(rgb("4a2c18"), 0.515, 52, tris=520, hat=0.24)
    h += lathe([(0.0, 0.26), (0.44, 0.26), (0.475, 0.27), (0.48, 0.31), (0.465, 0.33), (0.455, 0.50), (0.0, 0.52)], 26, WHT, SKIN, 1.0, 0.96)
    f.h(h)
    q = ball((0, 0.66, 0), (0.44, 0.22, 0.42), WHT, SKIN, 18, 9)
    for i in range(6):
        a = math.radians(i * 60 + 10)
        q += ball((math.sin(a) * 0.32, 0.66 + 0.02 * (i % 2), math.cos(a) * 0.30), (0.24, 0.20, 0.24), WHT, SKIN, 12, 8)
    f.spring(fuse(q + ball((0.05, 0.80, 0), (0.26, 0.16, 0.26), WHT, SKIN, 12, 7), 800, 0.030, 2, 0), (0, 0.5, 0))
    return f


def bee(s=1.0):
    g = ball((0, 0, 0), (0.12, 0.11, 0.15), rgb("ffc61a"), SKIN, 12, 8)
    for z in (-0.05, 0.04):
        g += ball((0, 0, z), (0.123, 0.114, 0.022), INK, SKIN, 12, 6)
    for q in (-1, 1):
        g += ball((q * 0.045, 0.035, 0.125), 0.030, WHT, SKIN, 8, 5) + ball((q * 0.045, 0.035, 0.15), 0.016, INK, SKIN, 6, 4)
        g += ellipsoid((q * 0.11, 0.12, -0.02), (0.11, 0.022, 0.065), 10, 5, rgb("d8f4ff"), GLASS).rot(rz=q * 24, pivot=(q * 0.02, 0.1, 0))
    return g.scale(s)


def beekeeper():
    f = Fig()
    yl, cr = rgb("ffd23a"), rgb("fff2d0")
    f.legs(cr, rgb("e8a02a")).torso(cr, w=1.04, belt=rgb("e8a02a"))
    f.arms(cr, rgb("e8a02a"), right=(-0.56, 0.82, 0.34), left=(0.54, 0.90, 0.38), r=0.13, hr=0.13)
    hv = Geo()
    for i, r in enumerate((0.16, 0.25, 0.29, 0.27, 0.19)):
        hv += torus((0, i * 0.115, 0), r * 0.62, r * 0.62, 18, 7, yl if i % 2 else rgb("ffb52a"), SKIN, flat=0.42)
    hv += ball((0, 0.56, 0), (0.12, 0.07, 0.12), rgb("ffb52a"), SKIN, 10, 6) + ball((0, 0.16, 0.30), (0.075, 0.085, 0.04), rgb("4a2c10"), SKIN, 10, 6)
    f.add(4, hv.move(0.64, 0.86, 0.50))
    net = torus((0, 0, 0), 0.22, 0.028, 16, 5, WOOD, SKIN).rot(rx=90).move(0, 0.72, 0) + tube([(0, -0.30, 0), (0, 0.50, 0)], 0.032, 7, WOOD, SKIN)
    net += ellipsoid((0, 0.72, 0), (0.21, 0.21, 0.22), 14, 7, WHT, GLASS, -90, 90)
    f.add(3, net.rot(rx=10, rz=14).move(-0.58, 0.84, 0.38))
    f.head(SKN)
    h = eyes(iris=rgb("5a8f2a")) + brows(rgb("b8702a"), tilt=-6) + nose(SKN2) + mouth(0.24, drop=0.06)
    h += hair_cap(rgb("c87a2a"), 0.525, 46, hat=0.20)
    # hat with a rolled up veil
    q = lathe([(0.0, 0.24), (0.55, 0.20), (0.70, 0.24), (0.72, 0.28), (0.56, 0.29), (0.40, 0.31), (0.37, 0.52), (0.26, 0.60), (0.0, 0.61)], 28, yl, SKIN)
    q += torus((0, 0.35, 0), 0.405, 0.045, 24, 6, INK, SKIN) + torus((0, 0.19, -0.02), 0.56, 0.05, 26, 6, WHT, SKIN)
    h += q.rot(rx=-14, pivot=(0, 0.2, 0)).move(0, 0.06, -0.04)
    b = ellipsoid((0, 0.0, -0.06), (0.60, 0.56, 0.58), 22, 9, WHT, GLASS, -62, 22)
    b.f = [q for q in b.f if b.fc(q[0]).z < -0.02]
    h += b
    f.h(h)
    f.spring(bee(1.1).rot(ry=-30, rx=-20).move(-0.30, 0.80, 0.02) + bee(0.9).rot(ry=40, rx=10).move(0.62, 0.58, 0.10), (0, 0.4, 0))
    return f


def ninja():
    f = Fig()
    bl, dk, rd = rgb("4a4fa8"), rgb("2c2f66"), rgb("ff3a52")
    f.legs(dk, INK).torso(bl, w=0.94, belt=rd, buckle=None)
    for q in (1, -1):  # the crossed collar of the gi
        f.add(1, tube([(q * 0.22, 1.12, 0.10), (q * 0.13, 1.02, 0.285), (-q * 0.08, 0.86, 0.325)], [0.050, 0.055, 0.045], 8, dk if q > 0 else rgb("7a80e0"), SKIN))
    f.add(6, lock([(0.05, 0.75, -0.32), (0.18, 0.60, -0.56), (0.12, 0.46, -0.78)], 0.09, rd))
    f.piv[6] = (0, 0.76, -0.3)
    f.arms(bl, dk, right=(-0.58, 1.04, 0.30), left=(0.50, 0.84, 0.46), r=0.11, hr=0.12)
    f.add(1, sword(0.80, 0.055, guard=INK, grip=rd, gw=0.10).rot(rz=38).move(0.30, 0.74, -0.38))
    sh = star5(0.23, 0.022, STEEL, inner=0.36, n=4) + torus((0, 0, 0.024), 0.05, 0.02, 10, 5, INK, METAL).rot(rx=90)
    f.add(3, sh.rot(rx=-24, rz=20).move(-0.62, 1.20, 0.42))
    f.head(bl, ears=False)
    h = ball((0, 0.035, 0.05), (0.472, 0.150, 0.440), SKN, SKIN, 28, 10, 2.2)
    h += eyes(iris=rgb("5a5fff"), r=0.112, z=0.425, y=0.03) + brows(INK, tilt=24, r=0.034, y=0.155, z=0.455)
    h += torus((0, 0.245, -0.01), 0.475, 0.062, 26, 6, rd, SKIN, 1.02, 0.96) + rbox((0, 0.26, 0.475), (0.27, 0.125, 0.05), 0.02, STEEL, METAL)
    f.h(h)
    t = Geo()
    for s in (-1, 1):
        t += lock([(s * 0.03, 0.20, -0.47), (s * 0.20, 0.24, -0.74), (s * 0.26, 0.06, -1.02)], 0.085, rd)
    f.spring(t + ball((0, 0.2, -0.5), 0.085, rd, SKIN, 10, 7), (0, 0.2, -0.45))
    return f


def engineer():
    f = Fig()
    or_, bl, yl = rgb("ff8a2a"), rgb("3f74c8"), rgb("ffc61a")
    f.legs(bl, LEATHER, 1.05).torso(rgb("f2e6d0"), w=1.08, belly=1.04, belt=LEATHER)
    f.add(1, rbox((0, 0.80, 0.30), (0.42, 0.34, 0.12), 0.04, bl, SKIN) + rbox((0, 0.82, 0.37), (0.20, 0.13, 0.03), 0.012, rgb("2c5494"), SKIN))
    for s in (-1, 1):
        f.add(1, tube([(s * 0.18, 0.95, 0.33), (s * 0.22, 1.13, 0.18), (s * 0.18, 1.0, -0.26)], 0.045, 7, bl, SKIN) + ball((s * 0.17, 0.94, 0.36), 0.036, GOLD, METAL, 8, 5))
    f.add(1, rbox((0, 0.90, -0.42), (0.52, 0.50, 0.24), 0.05, rgb("c8502a"), METAL) + tube([(0.20, 1.10, -0.42), (0.20, 1.42, -0.46)], 0.05, 8, STEEL, METAL) + rbox((0, 0.90, -0.55), (0.30, 0.10, 0.04), 0.02, yl, GLOW))
    f.arms(rgb("f2e6d0"), LEATHER, right=(-0.60, 0.94, 0.34), left=(0.58, 0.80, 0.38), r=0.125, hr=0.14)
    w = tube([(0, -0.22, 0), (0, 0.42, 0)], 0.055, 8, STEEL, METAL)
    w += torus((0, 0, 0), 0.135, 0.058, 20, 7, STEEL, METAL, arc=(-142, 142)).rot(rx=90, rz=180).move(0, 0.52, 0) + torus((0, 0, 0), 0.075, 0.034, 16, 6, STEEL, METAL).rot(rx=90).move(0, -0.27, 0)
    w += rbox((0, 0.10, 0.045), (0.05, 0.36, 0.03), 0.01, rgb("ff8a2a"), SKIN)
    f.add(3, w.rot(rx=8, rz=14).move(-0.62, 0.95, 0.38))
    gr = Geo()
    for a in range(0, 360, 45):
        gr += rbox((0, 0.19, 0), (0.085, 0.10, 0.07), 0.015, yl, METAL).rot(rz=a)
    gr += torus((0, 0, 0), 0.13, 0.05, 16, 6, yl, METAL).rot(rx=90)
    f.add(4, gr.rot(rx=-20).move(0.62, 0.90, 0.54))
    f.head(SKN, chin=0.9)
    h = eyes(iris=rgb("2f7fc8"), r=0.105) + brows(or_, tilt=6, r=0.05) + nose(SKN2, 0.09) + beard(or_, 0.42, 0.34) + moustache(or_, 0.26, r=0.07, up=-0.05)
    h += ellipsoid((0, 0.16, -0.02), (0.56, 0.46, 0.54), 24, 7, yl, SKIN, 6, 90) + merge(*[crest(0.16, -0.02, (0, 0.46 - 0.02 * abs(q), 0.54), 0.042, -52, 84, rgb("ffe06a"), SKIN).move(q * 0.15, -0.025 * abs(q), 0) for q in (-1, 0, 1)])
    h += lathe([(0.0, 0.18), (0.62, 0.18), (0.63, 0.22), (0.55, 0.25)], 24, yl, SKIN, 1.0, 1.10)
    h += ball((0, 0.40, 0.50), (0.13, 0.13, 0.07), rgb("fff6b0"), GLOW, 14, 7) + torus((0, 0, 0), 0.14, 0.035, 14, 5, STEEL, METAL).rot(rx=80).move(0, 0.40, 0.49)
    f.h(h)
    return f


def pirate():
    f = Fig()
    rd, nv = rgb("d8303a"), rgb("2f3a70")
    f.legs(rgb("e8d8b8"), INK).torso(WHT, w=1.05, belly=1.02, belt=INK)
    for y in (0.62, 0.90, 0.99):
        r = 0.40 if y < 0.95 else 0.375
        f.add(1, lathe([(r - 0.02, y - 0.03), (r + 0.003, y - 0.025), (r, y + 0.025), (r - 0.03, y + 0.03)], 22, rgb("c84050"), SKIN, 1.05, 0.83))
    # an open coat with gold borders
    n, rows = 23, ((0.50, 0.42), (0.475, 0.56), (0.45, 0.74), (0.43, 0.90), (0.385, 1.06), (0.27, 1.17))
    aa = np.linspace(0.62, 2 * math.pi - 0.62, n)
    out = [[V(math.sin(a) * r * 1.06 * (1 + 0.05 * math.cos(a * 7) * smooth(0.8, 0.45, y)), y, math.cos(a) * r * 0.94 * (1 + 0.05 * math.cos(a * 7) * smooth(0.8, 0.45, y))) for a in aa] for r, y in rows]
    ins = [[V(p.x * 0.94, p.y, p.z * 0.94) for p in r] for r in out]
    c = loft([o + i[::-1] for o, i in zip(out, ins)], nv, SKIN, cap0=True, cap1=True)
    c.f = [(i, rd if V(c.fc(i).x, 0, c.fc(i).z).length < 0.94 * V(max(abs(c.v[k].x) for k in i), 0, max(abs(c.v[k].z) for k in i)).length - 0.03 else q, k) for i, q, k in c.f]
    f.add(1, c)
    for k in (0, -1):
        f.add(1, tube([r[k] * 1.0 for r in out], 0.024, 6, GOLD, METAL))
        for i in (1, 2, 3):
            f.add(1, ball(tuple(out[i][k] * 1.0 + V((-1 if k == 0 else 1) * -0.075, 0.03, -0.005)), 0.032, GOLD, METAL, 9, 5))
    f.add(1, tube(out[0], 0.022, 6, GOLD, METAL))
    f.add(1, tube([(0.34, 1.10, 0.18), (0.0, 0.86, 0.385), (-0.34, 0.66, 0.30)], 0.045, 8, LEATHER, SKIN) + rbox((0.02, 0.875, 0.42), (0.12, 0.10, 0.04), 0.015, GOLD, METAL).rot(rz=38, pivot=(0.02, 0.875, 0.42)))
    f.add(1, fuse(merge(*[tube([(x * 0.4, 1.10, 0.27), (x, 1.02 - 0.05 * (i % 2), 0.36), (x * 1.2, 0.93 - 0.04 * (i % 2), 0.38)], [0.05, 0.055, 0.02], 8, WHT) for i, x in enumerate((-0.10, -0.03, 0.04, 0.11))]), 260, 0.02, 1))
    f.arms(nv, SKN, right=(-0.62, 0.96, 0.34), left=(0.58, 0.88, 0.40), r=0.135, hr=0.12)
    for s, p, d in ((-1, (-0.575, 0.955, 0.25), (-0.22, 0, 0.4)), (1, (0.54, 0.885, 0.31), (0.18, 0, 0.4))):
        f.add(3 if s < 0 else 4, cuff(p, d, 0.132, 0.045, rd, SKIN, 16) + cuff(p, d, 0.172, 0.014, GOLD, METAL, 18))
    f.add(3, sword(0.82, 0.10, guard=GOLD, curve=-0.12).rot(rx=-14, rz=24).move(-0.64, 0.98, 0.38))
    f.add(3, torus((0, 0, 0), 0.135, 0.028, 16, 6, GOLD, METAL, arc=(0, 200)).rot(rx=90).move(-0.64, 0.98, 0.44))
    f.add(4, lathe([(0.0, -0.02), (0.135, -0.01), (0.150, 0.06), (0.130, 0.13), (0.065, 0.17), (0.0, 0.175)], 16, rgb("6a7086"), METAL).rot(rx=62).move(0.58, 0.86, 0.38))
    hk = tube([(0, 0, 0), (0, 0.13, 0), (0.05, 0.25, 0), (-0.06, 0.345, 0), (-0.185, 0.285, 0), (-0.185, 0.165, 0)], [0.042, 0.042, 0.044, 0.042, 0.032, 0.006], 10, STEEL, METAL)
    f.add(4, hk.rot(rx=30).move(0.58, 0.93, 0.50))
    f.head(SKN, chin=0.8)
    h = eye(0.185, 0.03, 0.415, 0.115, rgb("2f8f8a")) + brows(rgb("4a2c18"), tilt=14, r=0.043) + nose(SKN2, 0.085)
    h += ball((-0.19, 0.03, 0.415), (0.140, 0.135, 0.055), INK, SKIN, 18, 9) + torus((0, 0, 0), 0.128, 0.016, 18, 5, rgb("5a5a70"), SKIN).rot(rx=90).move(-0.19, 0.03, 0.435) + torus((0, 0.10, -0.01), 0.498, 0.022, 30, 5, INK, SKIN, 1, 0.96).rot(rz=-14)
    h += beard(rgb("5a3418"), 0.42, 0.40, point=0.10) + moustache(rgb("5a3418"), 0.30, up=0.05, r=0.065)
    h += torus((0, 0, 0), 0.06, 0.018, 14, 5, GOLD, METAL).rot(rz=90).move(0.555, -0.17, 0.02)
    # a tricorn: the brim is turned up on three sides
    N = 54
    aa = np.linspace(0, 2 * math.pi, N + 1)[:-1]

    def brim(k, off):
        t = smooth(0.42, 0.74, k)
        up = 0.50 - 0.5 * np.cos(0)  # flat at the head
        q = []
        for a in aa:
            e = 0.5 + 0.5 * math.cos(3 * a)          # 1 at the corners
            r = k * (1 - 0.30 * t * (1 - e) ** 0.8 + 0.16 * t * e)
            y = 0.255 + 0.04 * t + t * (0.36 * (1 - e) ** 0.7 + 0.10 * e) + up
            q.append(V(math.sin(a) * (r + off), y + off * 0.4, math.cos(a) * (r + off) * 0.96))
        return q
    ks = (0.42, 0.52, 0.62, 0.70, 0.76)
    lo, hi = [brim(k, 0.0) for k in ks], [brim(k, -0.022) for k in ks[::-1]]
    t = loft(lo + hi, INK, SKIN)
    t += loop([(p + q) / 2 for p, q in zip(lo[-1], hi[0])], 0.034, GOLD, METAL, 6, (0, 0.5, 0))
    t += lathe(spline([(0.47, 0.22), (0.46, 0.40), (0.38, 0.60), (0.20, 0.69), (0.0, 0.70)], 2), 26, INK, SKIN) + torus((0, 0.295, 0), 0.462, 0.030, 30, 6, rd, SKIN)
    h += t.rot(rx=-6, pivot=(0, 0.3, 0)) + skull(0.74, WHT).rot(rx=-14).move(0, 0.475, 0.555)
    for q in (-1, 1):
        h += tube([(q * 0.17, 0.325, 0.565), (-q * 0.02, 0.405, 0.59)], 0.020, 6, WHT, SKIN)
        h += ball((q * 0.175, 0.325, 0.565), 0.030, WHT, SKIN, 8, 5)
    f.h(h)
    fe = Geo()
    for i, (dx, l) in enumerate(((0.0, 1.0), (0.07, 0.86), (-0.06, 0.8))):
        fe += tube([(0.36, 0.42, -0.14), (0.52 + dx, 0.42 + 0.44 * l, -0.22), (0.56 + dx, 0.44 + 0.56 * l, -0.50), (0.44 + dx, 0.36 + 0.44 * l, -0.80)], [0.05, 0.105, 0.115, 0.015], 10, rd, SKIN)
    f.spring(fuse(fe, 420, 0.026, 1, 1, tint=lambda p, n, c: mix(rd, rgb("ff8a7a"), smooth(0.6, 1.0, p.y))), (0.38, 0.5, -0.1))
    return f


def viking():
    f = Fig()
    bd, bl = rgb("ffcf4a"), rgb("4a86d8")
    f.legs(LEATHER, FUR, 1.15).torso(bl, w=1.18, belly=1.05, d=0.92, belt=LEATHER, skirt=shade(bl, 0.8))
    f.add(1, fur((0, 1.09, 0), 0.34, 0.14, FUR, 13, rgb("d8b080"), 1.14, 0.92))
    f.arms(SKN, SKN, right=(-0.68, 0.94, 0.30), left=(0.62, 0.78, 0.40), r=0.14, hr=0.15)
    for s, p in ((-1, (-0.62, 0.95, 0.22)), (1, (0.58, 0.82, 0.30))):
        f.add(3 if s < 0 else 4, torus((0, 0, 0), 0.13, 0.05, 12, 5, LEATHER, SKIN).rot(rx=70, rz=s * 20).move(*p))
    f.add(3, hammer(0.92, STEEL, s=1.15).rot(rx=12, rz=16).move(-0.70, 0.94, 0.32))
    s_ = round_shield(0.40, rgb("d8473a"), STEEL, STEEL)
    f.add(4, s_.rot(ry=20).move(0.68, 0.80, 0.54))
    for a in (45, 135):
        f.add(4, rbox((0, 0, 0.035), (0.70, 0.10, 0.03), 0.01, WHT, SKIN).rot(rz=a).rot(ry=20).move(0.69, 0.80, 0.565))
    f.head(SKN, chin=0.9)
    h = eyes(iris=rgb("2f86d8"), r=0.105) + brows(bd, tilt=18, r=0.052, y=0.17) + nose(rgb("ff9a78"), 0.09) + beard(bd, 0.43, 0.44, braids=True) + moustache(bd, 0.30, up=-0.10, r=0.075)
    h += ellipsoid((0, 0.09, -0.02), (0.555, 0.50, 0.535), 24, 8, STEEL, METAL, 12, 90)
    h += torus((0, 0.21, -0.02), 0.535, 0.055, 24, 6, GOLD, METAL, 1.0, 0.97) + crest(0.09, -0.02, (0, 0.50, 0.535), 0.050, -72, 82) + rbox((0, 0.10, 0.50), (0.09, 0.26, 0.06), 0.02, GOLD, METAL)
    for s in (-1, 1):
        h += horn(s, [(0.46, 0.30, 0), (0.74, 0.36, 0.0), (0.90, 0.58, 0.03), (0.86, 0.88, 0.08)], 0.135, BONE, GOLD)
        h += lock([(s * 0.46, 0.06, -0.10), (s * 0.60, -0.20, -0.10), (s * 0.52, -0.52, -0.02)], 0.13, bd)
    f.h(h)
    return f


def hunter():
    f = Fig()
    gn, fr = rgb("6f8a3a"), rgb("a8704a")
    f.legs(rgb("7a6248"), LEATHER).torso(gn, w=1.02, belt=LEATHER, skirt=shade(gn, 0.8))
    f.add(1, fur((0, 1.10, 0), 0.29, 0.12, fr, 12))
    for i in range(4):
        f.add(1, cone((-0.16 + i * 0.105, 0.90, 0.34), (-0.16 + i * 0.105, 0.78, 0.38), 0.032, 5, WHT, SKIN))
    f.add(1, tube([(-0.30, 1.0, 0.24), (0, 0.90, 0.36), (0.30, 1.0, 0.24)], 0.016, 5, LEATHER, SKIN))
    f.arms(gn, SKN2, right=(-0.40, 0.84, 0.50), left=(0.62, 0.80, 0.36), r=0.125, hr=0.125)
    b = rbox((0, 0, 0.10), (0.10, 0.10, 0.80), 0.03, WOOD, SKIN) + rbox((0, -0.10, -0.12), (0.07, 0.18, 0.09), 0.02, WOOD, SKIN)
    b += tube([(-0.42, 0.03, 0.24), (-0.24, 0.03, 0.42), (0, 0.03, 0.48), (0.24, 0.03, 0.42), (0.42, 0.03, 0.24)], [0.018, 0.035, 0.042, 0.035, 0.018], 7, STEEL, METAL)
    b += tube([(-0.42, 0.04, 0.24), (0, 0.05, 0.04), (0.42, 0.04, 0.24)], 0.010, 4, WHT, SKIN) + tube([(0, 0.075, -0.02), (0, 0.075, 0.55)], 0.02, 5, WOOD, SKIN) + cone((0, 0.075, 0.52), (0, 0.075, 0.68), 0.045, 6, STEEL, METAL)
    f.add(3, b.rot(rx=-32, ry=14).move(-0.38, 0.92, 0.56))
    t = Geo()
    for q in (-1, 1):
        t += torus((0, 0, 0), 0.20, 0.028, 14, 5, STEEL, METAL, arc=(-90, 90)).rot(rx=-q * 42)
        for a in range(-72, 73, 24):
            t += cone((0.20 * math.cos(math.radians(a)) * 0 + 0.20 * math.sin(math.radians(a)), 0, 0.20 * math.cos(math.radians(a))), (0.18 * math.sin(math.radians(a)), 0.09, 0.18 * math.cos(math.radians(a))), 0.024, 5, STEEL, METAL).rot(rx=-q * 42)
    f.add(4, t.rot(ry=90).move(0.68, 0.80, 0.50))
    f.head(SKN2, chin=0.9)
    h = eyes(iris=rgb("8a5a1a"), r=0.105, lid=rgb("d88a60")) + brows(rgb("5a3a24"), tilt=12, r=0.046) + nose(rgb("d88058"), 0.085) + beard(rgb("6a442a"), 0.42, 0.26) + mouth(0.16, -0.19, 0.47, c=rgb("8a3a34"))
    # a raccoon hat
    h += ellipsoid((0, 0.12, -0.03), (0.57, 0.50, 0.55), 22, 7, fr, SKIN, 8, 90) + torus((0, 0.20, -0.03), 0.53, 0.095, 24, 7, rgb("c89468"), SKIN, 1.0, 0.98)
    for s in (-1, 1):
        h += ball((s * 0.34, 0.60, 0.06), (0.12, 0.13, 0.07), fr, SKIN, 10, 7) + ball((s * 0.34, 0.60, 0.11), (0.07, 0.08, 0.05), rgb("5a3a24"), SKIN, 8, 5)
        h += ball((s * 0.15, 0.40, 0.44), 0.05, INK, SKIN, 8, 5)
    h += ball((0, 0.33, 0.54), 0.045, INK, SKIN, 8, 5)
    f.h(h)
    t = tube([(0.14, 0.10, -0.52), (0.30, -0.06, -0.72), (0.38, -0.30, -0.80), (0.32, -0.52, -0.74)], [0.09, 0.135, 0.13, 0.03], 10, fr, SKIN)
    t.f = [(i, rgb("5a3a24") if int((t.fc(i).y + 2) * 8.4) % 2 else c, k) for i, c, k in t.f]
    f.spring(t, (0.14, 0.1, -0.5))
    return f


def slime():
    f = Fig()
    gr, lt = rgb("5fe04a"), rgb("b8ff8a")
    n = 40
    rings = []
    for y, r in spline([(0.60, TOP), (0.72, TOP + 0.025), (0.735, TOP + 0.10), (0.665, 0.60), (0.63, 0.90), (0.555, 1.20), (0.40, 1.46), (0.20, 1.60), (0.0, 1.66)], 2):
        y, r = r, y
        w = lambda a: 1 + 0.085 * math.cos(a * 5 + 0.6) * max(0, 1 - (y - TOP) / 0.35)
        rings.append([V(math.sin(a) * r * w(a), y, math.cos(a) * r * 0.94 * w(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]])
    b = loft(rings, gr, SKIN, cap0=True)
    for a, y0, y1, k in ((0.75, 1.10, 0.62, 0.62), (-0.95, 0.95, 0.52, 0.64), (2.4, 1.2, 0.60, 0.60), (-2.2, 1.0, 0.55, 0.62)):  # drops that run down
        b += tube([(math.sin(a) * k * 0.86, y0, math.cos(a) * k * 0.80), (math.sin(a) * k * 0.99, (y0 + y1) / 2, math.cos(a) * k * 0.92), (math.sin(a) * k * 1.06, y1, math.cos(a) * k * 0.99)], [0.05, 0.075, 0.105], 10, gr, SKIN)
    lt2 = rgb("d8ffb0")
    f.add(2, fuse(b, 1900, 0.030, 3, 0, tint=lambda p, q, c: mix(mix(shade(gr, 0.72), gr, smooth(TOP, 0.75, p.y)), lt2, 0.75 * smooth(0.9, 1.75, p.y))))
    f.piv[2] = (0, TOP, 0)
    h = Geo()
    h += eyes(0.21, 0.0, 0.0, 0.155, iris=rgb("1f6f2a"), tall=1.15).rot(rx=-20).move(0, 1.16, 0.50)
    h += ball((0, 0.84, 0.60), (0.20, 0.13, 0.06), rgb("1f7a2c"), SKIN, 16, 8) + ball((0, 0.79, 0.625), (0.11, 0.06, 0.05), rgb("ff7a8a"), SKIN, 10, 6)
    for s in (-1, 1):
        h += ball((s * 0.40, 0.95, 0.49), (0.09, 0.06, 0.04), rgb("ffb0b8"), SKIN, 10, 5).rot(ry=s * 30, pivot=(s * 0.4, 0.95, 0.49))
        f.add(3 if s < 0 else 4, lock([(s * 0.56, 0.80, 0.10), (s * 0.80, 0.86, 0.18), (s * 0.94, 1.06, 0.24)], 0.16, gr) + ball((s * 0.92, 1.05, 0.24), 0.10, gr, SKIN, 10, 7))
    for x, y, z, r in ((-0.30, 1.38, 0.34, 0.075), (0.38, 1.34, 0.20, 0.055), (0.26, 0.66, 0.60, 0.05), (-0.46, 0.70, 0.46, 0.065)):
        h += ball((x, y, z), r, rgb("c8ff9a"), GLASS, 14, 8)
    f.add(2, h)
    f.piv[5] = (0, 1.62, 0)
    f.add(5, tube([(0, 1.60, 0), (0.05, 1.80, 0.0), (0.16, 1.92, 0.04)], [0.09, 0.055, 0.04], 8, gr, SKIN) + ball((0.18, 1.94, 0.05), 0.095, lt, SKIN, 12, 8))
    return f


def jester():
    f = Fig()
    pk, tl, yl = rgb("ff4fb8"), rgb("26c8c0"), rgb("ffe04a")
    f.legs(tl, pk).torso(pk, w=0.98, belt=yl)
    b = f.parts[1]
    b.f = [(i, tl if (c == pk and b.fc(i).x > 0) else c, k) for i, c, k in b.f]
    for i in range(10):
        a = math.radians(i * 36)
        f.add(1, cone((math.sin(a) * 0.26, 1.13, math.cos(a) * 0.23), (math.sin(a) * 0.50, 0.96, math.cos(a) * 0.44), 0.095, 5, yl if i % 2 else WHT, SKIN) + ball((math.sin(a) * 0.51, 0.95, math.cos(a) * 0.45), 0.036, GOLD, METAL, 7, 5))
    f.arm(-1, (-0.60, 1.04, 0.36), tl, WHT, r=0.115).arm(1, (0.58, 0.92, 0.40), pk, WHT, r=0.115)
    for k in range(4):
        c = rbox((0, 0.22, 0), (0.22, 0.32, 0.018), 0.008, WHT, SKIN) + star5(0.075, 0.014, rgb("ff3a52") if k % 2 else INK, SKIN, 0.5, 4).move(0, 0.22, 0.012)
        f.add(3, c.rot(rz=-36 + k * 24).rot(rx=-14).move(-0.62, 1.06, 0.46 + k * 0.012))
    m = tube([(0, -0.28, 0), (0, 0.30, 0)], 0.035, 7, yl, METAL) + ball((0, 0.42, 0), (0.14, 0.15, 0.14), WHT, SKIN, 12, 8)
    for s in (-1, 1):
        m += lock([(s * 0.04, 0.52, 0), (s * 0.20, 0.62, 0), (s * 0.28, 0.46, 0)], 0.08, pk if s < 0 else tl) + ball((s * 0.28, 0.45, 0), 0.034, GOLD, METAL, 7, 5) + ball((s * 0.05, 0.44, 0.125), 0.022, INK, SKIN, 6, 4)
    f.add(4, m.rot(rx=8, rz=-16).move(0.60, 0.94, 0.44))
    f.head(WHT)
    h = eyes(iris=rgb("a83af0"), r=0.115) + brows(rgb("8a2fc8"), tilt=-14, y=0.225) + ball((0, -0.075, 0.49), 0.085, rgb("ff3a52"), SKIN, 12, 8) + mouth(0.36, -0.17, 0.43, c=rgb("e82a4a"), drop=0.10, r=0.030)
    for s in (-1, 1):
        h += ball((s * 0.33, -0.10, 0.37), (0.075, 0.075, 0.035), rgb("ff9ac8"), SKIN, 10, 6)
        h += plate([(0, 0.10), (0.05, 0), (0, -0.12), (-0.05, 0)], 0.012, rgb("8a2fc8"), SKIN).rot(ry=s * 22).move(s * 0.20, -0.135, 0.455)
    c = ellipsoid((0, 0.05, -0.02), (0.545, 0.52, 0.52), 24, 8, pk, SKIN, 20, 90)
    c.f = [(i, tl if c.fc(i).x > 0 else col, k) for i, col, k in c.f]
    h += c + torus((0, 0.235, -0.02), 0.505, 0.065, 24, 6, yl, SKIN, 1.0, 0.97)
    f.h(h)
    t = Geo()
    for s in (-1, 1):
        p = [(s * 0.18, 0.42, 0), (s * 0.48, 0.74, 0.02), (s * 0.80, 0.66, 0.06), (s * 0.90, 0.38, 0.10)]
        t += tube(p, [0.25, 0.19, 0.12, 0.05], 12, pk if s < 0 else tl, SKIN) + ball((s * 0.91, 0.31, 0.10), 0.085, GOLD, METAL, 12, 8)
    p = [(0, 0.42, -0.14), (0, 0.72, -0.40), (0, 0.62, -0.74)]
    t += tube(p, [0.24, 0.17, 0.06], 12, yl, SKIN) + ball((0, 0.55, -0.80), 0.085, GOLD, METAL, 12, 8)
    f.spring(t, (0, 0.38, 0))
    return f


def shaman():
    f = Fig()
    sk, bl, yl = rgb("a8663c"), rgb("2fa8e8"), rgb("ffd23a")
    f.legs(sk, LEATHER).torso(sk, w=1.0)
    for i in range(12):
        a = math.radians(i * 30)
        f.add(1, feather(0.36, 0.10, 0.024, (rgb("ff6a3a"), yl, bl)[i % 3]).rot(rx=180 - 18).rot(ry=i * 30).move(math.sin(a) * 0.37, 0.74, math.cos(a) * 0.31))
    f.add(1, torus((0, 0.74, 0), 0.37, 0.05, 20, 6, LEATHER, SKIN, 1.0, 0.86))
    for i in range(7):
        a = math.radians(-66 + i * 22)
        f.add(1, cone((math.sin(a) * 0.31, 1.04 - 0.07 * math.cos(a), 0.05 + math.cos(a) * 0.29), (math.sin(a) * 0.35, 0.90 - 0.07 * math.cos(a), 0.06 + math.cos(a) * 0.34), 0.04, 6, BONE, SKIN))
    f.arms(sk, sk, right=(-0.60, 0.94, 0.32), left=(0.56, 1.04, 0.38), r=0.115)
    s = staff(1.6, WOOD, 0.05)
    s += plate([(0.05, 0.40), (-0.20, -0.02), (-0.04, -0.02), (-0.10, -0.38), (0.20, 0.10), (0.03, 0.10), (0.16, 0.40)], 0.05, rgb("7fe8ff"), GLOW, 0.0, (0, 0.04)).move(0, 1.34, 0)
    for q in (-1, 1):
        s += ellipsoid((q * 0.12, 0.90, 0), (0.05, 0.15, 0.02), 8, 6, bl if q < 0 else rgb("ff6a3a"), SKIN).rot(rz=q * 24, pivot=(0, 1.0, 0))
    f.add(3, s.rot(rx=10, rz=10).move(-0.62, 0.94, 0.36))
    f.add(4, ball((0.58, 1.26, 0.44), 0.13, rgb("7fe8ff"), GLOW, 12, 8))
    for a in range(0, 360, 72):
        f.add(4, lock([(0.58, 1.26, 0.44), (0.58 + 0.16 * math.sin(math.radians(a)), 1.26 + 0.16 * math.cos(math.radians(a)), 0.48), (0.58 + 0.22 * math.sin(math.radians(a + 26)), 1.26 + 0.22 * math.cos(math.radians(a + 26)), 0.44)], 0.032, rgb("d8fbff"), GLOW))
    f.head(sk, ears=False)
    # a wooden mask
    m = ball((0, 0, 0.10), (0.47, 0.53, 0.42), rgb("c8884a"), SKIN, 22, 13, 2.6)
    m += rbox((0, 0.26, 0.47), (0.74, 0.10, 0.12), 0.03, rgb("8a5228"), SKIN) + rbox((0, 0.03, 0.51), (0.11, 0.40, 0.13), 0.03, rgb("8a5228"), SKIN)
    for s_ in (-1, 1):
        m += ball((s_ * 0.20, 0.09, 0.455), (0.125, 0.105, 0.07), INK, SKIN, 12, 7) + glow_eye(s_ * 0.20, 0.09, 0.50, 0.062, rgb("7fe8ff"), 1.0)
        for k in (0, 1):
            m += rbox((s_ * 0.27, -0.12 - k * 0.09, 0.42), (0.17, 0.04, 0.05), 0.012, (yl, bl)[k], SKIN).rot(ry=s_ * 24, pivot=(s_ * 0.27, 0, 0.42))
    m += ball((0, -0.28, 0.43), (0.19, 0.095, 0.08), INK, SKIN, 14, 7)
    for x in (-0.12, -0.04, 0.04, 0.12):
        m += rbox((x, -0.245, 0.495), (0.055, 0.06, 0.03), 0.01, BONE, SKIN)
    f.h(m)
    t = Geo()
    for i, a in enumerate((-64, -40, -18, 0, 18, 40, 64)):
        L = (0.40, 0.50, 0.58, 0.66, 0.58, 0.50, 0.40)[i]
        c = (rgb("ff6a3a"), bl, yl, rgb("ff4a4a"), yl, bl, rgb("ff6a3a"))[i]
        t += (feather(L, 0.105, 0.026, c) + feather(L * 0.62, 0.060, 0.034, mix(c, WHT, 0.55)).move(0, L * 0.02, 0.012)).rot(rz=-a).move(0.44 * math.sin(math.radians(a)), 0.40 * math.cos(math.radians(a)), -0.02)
    f.spring(t, (0, 0.35, 0))
    return f


LIST = [("boxer", boxer), ("cactus", cactus), ("cook", cook), ("beekeeper", beekeeper), ("ninja", ninja), ("engineer", engineer), ("pirate", pirate), ("viking", viking),
        ("hunter", hunter), ("slime", slime), ("jester", jester), ("shaman", shaman)]

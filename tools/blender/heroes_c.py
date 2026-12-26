"""Heroes 25-36, the skeleton of the necromancer and the frog of the witch."""
from figure import *  # noqa: F403


def feather_wing(s, c0, c1, L=0.95, n=5, code=SKIN):
    """A wing at the origin, spread to the side s."""
    g = Geo()
    for i in range(n):
        a = 62 - i * 26
        l = L * (1 - i * 0.12)
        g += ellipsoid((0, l * 0.5, -0.02 * i), (0.13, l * 0.5, 0.035), 10, 7, c0 if i % 2 == 0 else c1, code).rot(rz=-s * (90 - a))
    g += ball((s * 0.10, 0.06, 0.02), (0.17, 0.13, 0.08), c1, code, 12, 7)
    return g


def bat_wing(s, c, inner, L=1.0):
    g = Geo()
    tips = [(0.35, 0.95), (0.92, 0.72), (1.05, 0.20), (0.78, -0.22)]
    root = V(0, 0.05, 0)
    for z, col, fl in ((0.012, inner, False), (-0.012, c, True)):
        for i in range(len(tips) - 1):
            a, b = V(s * tips[i][0] * L, tips[i][1] * L, -0.06), V(s * tips[i + 1][0] * L, tips[i + 1][1] * L, -0.06)
            m = (a + b) / 2 * 0.80 + root * 0.2
            q = Geo()
            q.v = [root + V(0, 0, z), a + V(0, 0, z), m + V(0, 0, z), b + V(0, 0, z)]
            q.f = [((0, 1, 2), col, SKIN), ((0, 2, 3), col, SKIN)]
            if (s > 0) == (not fl):
                q.f = [(tuple(reversed(k)), cc, kk) for k, cc, kk in q.f]
            g += q
    for x, y in tips:
        g += tube([root, V(s * x * L * 0.55, y * L * 0.62, 0.02), V(s * x * L, y * L, -0.06)], [0.06, 0.045, 0.014], 7, c, SKIN)
    return g


def witch():
    f = Fig()
    vi, or_, gs = rgb("7a3fd0"), rgb("ff8a2a"), rgb("b8e8a0")
    f.torso(vi, rgb("ff8a2a"), robe=True, belt=or_)
    f.arms(vi, gs, right=(-0.58, 0.90, 0.32), left=(0.54, 0.94, 0.38), r=0.13)
    b = staff(1.45, WOOD, 0.04) + lathe([(0.04, -0.78), (0.20, -0.86), (0.13, -0.50), (0.06, -0.40)], 12, rgb("e8b04a"), SKIN) + torus((0, -0.44, 0), 0.075, 0.03, 10, 5, rgb("ff4a5e"), SKIN)
    f.add(3, b.rot(rx=180 + 12, rz=14).move(-0.60, 0.92, 0.36))
    p = lathe([(0.0, 0.0), (0.12, 0.0), (0.17, 0.08), (0.16, 0.17), (0.07, 0.25), (0.06, 0.36), (0.085, 0.38), (0.0, 0.38)], 14, rgb("7fff6a"), GLASS) + ball((0, 0.41, 0), 0.055, WOOD, SKIN, 8, 5)
    for x, y in ((0.03, 0.54), (-0.05, 0.64), (0.02, 0.74)):
        p += ball((x, y, 0), 0.04 - y * 0.01, rgb("b8ff8a"), GLOW, 8, 5)
    f.add(4, p.scale(1.15).move(0.56, 0.96, 0.44))
    f.head(gs)
    h = eyes(iris=rgb("8a3fe0"), r=0.12, lid=rgb("9a6ae8")) + brows(rgb("c8601a"), tilt=12) + cone((0, -0.06, 0.44), (0.0, -0.10, 0.64), 0.065, 8, rgb("a0d488"), SKIN) + mouth(0.26, -0.20, 0.435, c=rgb("6a2a5a"), drop=0.06)
    h += ball((0.05, -0.05, 0.56), 0.022, rgb("6a9a4a"), SKIN, 6, 4)
    h += hair_cap(or_, 0.53, 30)
    for s in (-1, 1):
        for k in range(3):
            h += lock([(s * (0.46 - k * 0.05), 0.12, 0.12 - k * 0.20), (s * (0.62 - k * 0.04), -0.18, 0.12 - k * 0.22), (s * (0.62 - k * 0.04), -0.52, 0.10 - k * 0.24)], 0.135, or_ if k % 2 == 0 else rgb("e86a1a"))
    t = lathe([(0.0, 0.26), (0.48, 0.22), (0.78, 0.25), (0.79, 0.29), (0.50, 0.32), (0.43, 0.34), (0.0, 0.34)], 28, vi, SKIN)
    t += torus((0, 0.38, 0), 0.40, 0.055, 24, 6, or_, SKIN) + rbox((0, 0.38, 0.41), (0.18, 0.15, 0.06), 0.02, GOLD, METAL)
    h += t.rot(rx=-14, pivot=(0, 0.25, 0)).move(0, 0.03, -0.03)
    f.h(h)
    c = tube([(0, 0.34, -0.05), (0.0, 0.66, -0.14), (0.05, 0.95, -0.20), (0.22, 1.12, -0.20), (0.40, 1.04, -0.14)], [0.42, 0.29, 0.17, 0.10, 0.03], 14, vi, SKIN)
    f.spring(c, (0, 0.36, -0.05))
    return f


def druid():
    f = Fig()
    gn, br, lf = rgb("4f9a3c"), rgb("8a5f38"), rgb("8fdc4a")
    f.torso(gn, br, robe=True, belt=br, buckle=lf)
    for i in range(16):
        a = math.radians(i * 22.5)
        f.add(1, ellipsoid((0, -0.11, 0), (0.095, 0.15, 0.03), 8, 6, lf if i % 2 else rgb("6fc03a"), SKIN).rot(rx=-46).rot(ry=i * 22.5).move(math.sin(a) * 0.31, 1.10 - 0.05 * (i % 2), math.cos(a) * 0.27))
    f.arms(gn, SKN2, right=(-0.58, 0.92, 0.32), left=(0.54, 0.86, 0.40), r=0.135)
    s = tube([(0, -0.55, 0), (0.03, 0.10, 0), (-0.02, 0.70, 0), (0.05, 0.98, 0), (0.22, 1.10, 0), (0.30, 0.94, 0), (0.18, 0.86, 0)], [0.045, 0.05, 0.055, 0.06, 0.055, 0.045, 0.03], 8, br, SKIN)
    s += ball((0.17, 0.97, 0), 0.085, rgb("b8ff6a"), GLOW, 12, 8)
    for a, x, y in ((-60, -0.03, 0.70), (40, 0.04, 0.88), (-20, 0.12, 1.12)):
        s += ellipsoid((0, 0.10, 0), (0.055, 0.11, 0.02), 8, 6, lf, SKIN).rot(rz=-a).move(x, y, 0)
    f.add(3, s.rot(rx=6, rz=10).move(-0.60, 0.92, 0.36))
    f.add(4, ball((0.58, 0.98, 0.46), (0.12, 0.10, 0.12), rgb("6a4a2a"), SKIN, 10, 7) + tube([(0.58, 1.04, 0.46), (0.58, 1.20, 0.46)], 0.022, 6, lf, SKIN))
    for q in (-1, 1):
        f.add(4, ellipsoid((0, 0.10, 0), (0.05, 0.11, 0.02), 8, 6, lf, SKIN).rot(rz=-q * 46).move(0.58, 1.18, 0.46))
    f.head(SKN2)
    h = eyes(iris=rgb("4f9a2c"), r=0.11) + brows(rgb("6fc03a"), tilt=-4, r=0.05) + nose(rgb("d88a5e"), 0.075)
    for i in range(9):  # a beard of leaves
        a = lerp(-1.5, 1.5, i / 8)
        L = 0.30 + 0.24 * math.cos(a)
        h += ellipsoid((0, -L * 0.5, 0), (0.105, L * 0.55, 0.05), 9, 6, lf if i % 2 else rgb("5fb034"), SKIN).rot(rx=-10, rz=math.degrees(a) * 0.30).move(math.sin(a) * 0.40, -0.12, 0.17 + math.cos(a) * 0.30)
    h += moustache(rgb("5fb034"), 0.26, up=-0.06, r=0.065)
    h += ellipsoid((0, 0.06, -0.05), (0.535, 0.50, 0.51), 20, 7, br, SKIN, 22, 90)
    for i in range(13):
        a = math.radians(i * 360 / 13)
        h += ellipsoid((0, 0.10, 0), (0.085, 0.14, 0.03), 8, 6, lf if i % 2 else rgb("6fc03a"), SKIN).rot(rx=24).rot(ry=i * 360 / 13).move(math.sin(a) * 0.49, 0.24, math.cos(a) * 0.47 - 0.03)
    for s_ in (-1, 1):
        h += tube([(s_ * 0.26, 0.42, 0), (s_ * 0.44, 0.70, -0.03), (s_ * 0.52, 0.98, 0.0), (s_ * 0.44, 1.18, 0.06)], [0.075, 0.062, 0.048, 0.012], 8, rgb("d8b080"), SKIN)
        h += tube([(s_ * 0.42, 0.68, -0.03), (s_ * 0.66, 0.78, 0.02), (s_ * 0.80, 0.98, 0.05)], [0.055, 0.045, 0.010], 7, rgb("d8b080"), SKIN)
        h += tube([(s_ * 0.50, 0.90, 0), (s_ * 0.68, 1.04, 0.0), (s_ * 0.72, 1.20, 0.03)], [0.045, 0.035, 0.008], 7, rgb("d8b080"), SKIN)
    f.h(h)
    return f


def samurai():
    f = Fig()
    rd, bk = rgb("e02a3a"), rgb("2e2a3a")
    f.legs(bk, INK, 1.1).torso(rd, w=1.04, belt=GOLD, buckle=None)
    for y in (0.86, 0.98):
        f.add(1, lathe([(0.375 - (y - 0.86) * 0.25, y - 0.012), (0.402 - (y - 0.86) * 0.25, y), (0.375 - (y - 0.86) * 0.25, y + 0.012)], 20, GOLD, METAL, 1.04, 0.84))
    for a in range(-150, 181, 60):
        f.add(1, rbox((0, -0.13, 0), (0.30, 0.26, 0.05), 0.02, rd if (a // 60) % 2 else rgb("c01f30"), SKIN).rot(rx=-22).rot(ry=a).move(math.sin(math.radians(a)) * 0.38, 0.70, math.cos(math.radians(a)) * 0.32))
    f.arms(bk, bk, right=(-0.40, 0.90, 0.50), left=(0.46, 0.78, 0.44), r=0.12, hr=0.125)
    for s in (-1, 1):
        for k in range(3):
            f.add(1, rbox((0, 0, 0), (0.30, 0.13, 0.36), 0.03, rd if k % 2 == 0 else GOLD, SKIN if k % 2 == 0 else METAL).rot(rz=-s * (18 + k * 16)).move(s * (0.46 + k * 0.075), 1.12 - k * 0.115, 0.0))
    f.add(3, sword(1.05, 0.055, guard=GOLD, grip=rd, curve=-0.14, gw=0.10).rot(rx=-20, rz=-34).move(-0.40, 0.93, 0.54))
    f.head(SKN)
    h = eyes(iris=rgb("3a2414"), r=0.105) + brows(INK, tilt=24, r=0.040, y=0.18)
    m = ball((0, -0.20, 0.10), (0.44, 0.26, 0.42), rgb("b81f2e"), METAL, 20, 9, 2.3)
    m += ball((0, -0.09, 0.50), (0.075, 0.07, 0.06), rgb("b81f2e"), METAL, 10, 7) + rbox((0, -0.245, 0.49), (0.26, 0.055, 0.06), 0.015, INK, SKIN)
    for x in (-0.085, 0, 0.085):
        m += rbox((x, -0.235, 0.515), (0.06, 0.05, 0.03), 0.01, WHT, SKIN)
    h += m + moustache(WHT, 0.26, y=-0.155, z=0.53, up=-0.10, r=0.04)
    h += ellipsoid((0, 0.08, -0.02), (0.555, 0.52, 0.54), 24, 8, rd, METAL, 10, 90)
    b = lathe([(0.53, 0.20), (0.74, 0.02), (0.76, 0.04), (0.55, 0.24)], 26, bk, SKIN, 1.0, 1.0) + lathe([(0.50, 0.27), (0.66, 0.13), (0.68, 0.15), (0.52, 0.30)], 26, rd, SKIN)
    b.f = [q for q in b.f if b.fc(q[0]).z < 0.26]
    h += b + rbox((0, 0.20, 0.51), (0.78, 0.09, 0.12), 0.03, GOLD, METAL)
    for s in (-1, 1):
        h += tube([(0, 0.32, 0.56), (s * 0.24, 0.44, 0.57), (s * 0.44, 0.74, 0.50), (s * 0.44, 1.02, 0.42)], [0.055, 0.075, 0.062, 0.010], 8, GOLD, METAL, flat=0.6)
    h += ball((0, 0.34, 0.57), (0.095, 0.095, 0.05), rgb("ff4a3a"), GLASS, 12, 7) + ball((0, 0.60, -0.02), (0.10, 0.06, 0.10), GOLD, METAL, 12, 6)
    f.h(h)
    return f


def robot():
    f = Fig()
    wh, cy, dk, or_ = rgb("eef3fb"), rgb("4af0ff"), rgb("4a5470"), rgb("ff9a2a")
    f.add(1, lathe([(0.0, TOP), (0.44, TOP), (0.46, TOP + 0.05), (0.34, TOP + 0.15), (0.16, TOP + 0.20), (0.16, TOP + 0.28)], 20, dk, METAL) + torus((0, TOP + 0.06, 0), 0.45, 0.035, 22, 5, cy, GLOW))
    f.add(1, rbox((0, 0.88, 0), (0.80, 0.56, 0.62), 0.14, wh, SKIN) + rbox((0, 0.90, 0.31), (0.46, 0.30, 0.05), 0.03, dk, SKIN))
    for i in range(3):
        f.add(1, rbox((-0.12 + i * 0.12, 0.90, 0.345), (0.07, 0.10 + 0.06 * (i % 2), 0.02), 0.008, (cy, rgb("ffe24a"), rgb("ff5a6a"))[i], GLOW))
    for s in (-1, 1):
        p = 3 if s < 0 else 4
        h = V(s * 0.66, 0.78, 0.32)
        f.add(p, ball((s * 0.47, 1.03, 0), 0.165, or_, METAL, 14, 9))
        for k in range(4):
            q = V(s * 0.50, 0.98, 0.04).lerp(h, (k + 0.6) / 4)
            f.add(p, torus(tuple(q), 0.075, 0.045, 12, 6, dk, METAL).rot(rx=40, pivot=tuple(q)))
        f.add(p, ball(h, (0.15, 0.14, 0.15), or_, METAL, 14, 9))
        for a in (-1, 1):
            f.add(p, tube([h + V(a * 0.08, 0.02, 0.10), h + V(a * 0.15, 0.03, 0.22), h + V(a * 0.06, 0.03, 0.34)], [0.05, 0.05, 0.03], 7, STEEL, METAL))
    h = rbox((0, 0, 0), (1.02, 0.80, 0.84), 0.20, wh, SKIN) + rbox((0, 0.0, 0.40), (0.82, 0.54, 0.10), 0.09, INK, SKIN)
    for s in (-1, 1):
        h += rbox((s * 0.20, 0.06, 0.455), (0.17, 0.22, 0.025), 0.05, cy, GLOW)
        h += lathe([(0.0, -0.06), (0.16, -0.06), (0.17, 0.0), (0.12, 0.06), (0.0, 0.07)], 16, or_, METAL).rot(rz=-s * 90).move(s * 0.54, 0, 0)
    h += tube([(-0.13, -0.13, 0.462), (0, -0.17, 0.465), (0.13, -0.13, 0.462)], 0.020, 6, cy, GLOW) + rbox((0, 0.40, 0.05), (0.62, 0.05, 0.40), 0.02, or_, METAL)
    f.h(h)
    f.spring(tube([(0, 0.38, 0), (0.02, 0.62, 0), (0, 0.80, 0)], 0.03, 7, STEEL, METAL) + ball((0, 0.86, 0), 0.105, rgb("ff5a6a"), GLOW, 14, 9) + torus((0, 0.44, 0), 0.08, 0.03, 12, 5, dk, METAL), (0, 0.4, 0))
    return f


def pyro():
    f = Fig()
    or_, yl, bk = rgb("ff6a1a"), rgb("ffd23a"), rgb("3a3444")
    f.legs(bk, INK).torso(rgb("f2902a"), w=1.02, belt=bk)
    for y in (0.62, 0.98):
        f.add(1, lathe([(0.375, y - 0.035), (0.398, y - 0.03), (0.398, y + 0.03), (0.36, y + 0.035)], 20, rgb("fff27a"), SKIN, 1.02, 0.84) if y < 0.9 else lathe([(0.355, y - 0.035), (0.375, y - 0.03), (0.365, y + 0.03), (0.33, y + 0.035)], 20, rgb("fff27a"), SKIN, 1.02, 0.84))
    for s in (-1, 1):
        f.add(1, lathe([(0.0, 0.56), (0.12, 0.58), (0.16, 0.66), (0.16, 1.12), (0.10, 1.22), (0.0, 1.24)], 14, rgb("e8303a"), METAL).move(s * 0.18, 0.0, -0.44))
        f.add(1, torus((s * 0.18, 0.88, -0.44), 0.155, 0.035, 14, 5, yl, METAL))
    f.arms(rgb("f2902a"), bk, right=(-0.44, 0.84, 0.48), left=(0.40, 0.82, 0.52), r=0.13, hr=0.13)
    g = tube([(0, 0, -0.34), (0, 0, 0.44)], 0.075, 10, STEEL, METAL) + tube([(0, 0, 0.40), (0, 0, 0.60)], [0.10, 0.14], 12, bk, METAL) + rbox((0, -0.14, -0.05), (0.07, 0.22, 0.10), 0.02, INK, SKIN)
    g += flame(rgb("ff7a1a"), rgb("fff07a"), 0.52, 0.15).rot(rx=90).move(0, 0, 0.60) + tube([(0, 0.0, -0.32), (-0.20, -0.16, -0.46), (-0.10, -0.10, -0.80)], 0.035, 7, INK, SKIN)
    f.add(3, g.rot(rx=-6, ry=-8).move(-0.36, 0.90, 0.46))
    f.head(SKN)
    h = eyes(iris=rgb("ff8a1a"), r=0.115) + brows(rgb("e8481a"), tilt=20, r=0.045) + nose(SKN2) + mouth(0.30, -0.20, 0.43, teeth=True)
    h += torus((0, 0.24, -0.01), 0.495, 0.055, 24, 6, bk, SKIN, 1.0, 0.96)
    for s in (-1, 1):
        h += torus((0, 0, 0), 0.135, 0.04, 14, 6, STEEL, METAL).rot(rx=62, ry=s * 14).move(s * 0.16, 0.31, 0.44) + ball((s * 0.16, 0.31, 0.44), (0.12, 0.11, 0.07), rgb("8ff0ff"), GLASS, 12, 7)
        h += ball((s * 0.34, -0.11, 0.35), (0.06, 0.045, 0.03), rgb("5a4a4a"), SKIN, 8, 5)
    f.h(h)
    t = Geo()
    for x, z, k, r in ((0, 0, 0.95, 0.30), (-0.26, 0.02, 0.66, 0.21), (0.26, 0.02, 0.70, 0.21), (0.0, -0.26, 0.72, 0.24), (0.06, 0.20, 0.56, 0.18), (-0.16, -0.18, 0.62, 0.19), (0.20, -0.18, 0.58, 0.18)):
        t += flame(rgb("ff5a1a"), rgb("ffb02a"), k * 0.92, r).move(x, 0.34, z)
    f.spring(t + ellipsoid((0, 0.14, -0.04), (0.50, 0.34, 0.47), 18, 6, rgb("ff5a1a"), GLOW, 24, 90), (0, 0.35, 0))
    return f


def minotaur():
    f = Fig()
    br, lt, sd = rgb("a8542c"), rgb("f0b890"), rgb("6a3018")
    f.legs(sd, INK, 1.25).torso(br, w=1.26, belly=1.04, d=0.98)
    f.add(1, ball((0, 0.90, 0.20), (0.33, 0.30, 0.24), lt, SKIN, 16, 10))
    f.add(1, lathe([(0.38, 0.52), (0.45, 0.55), (0.46, 0.70), (0.41, 0.74)], 20, rgb("4a6ad8"), SKIN, 1.18, 0.95) + rbox((0, 0.70, 0.43), (0.24, 0.17, 0.07), 0.03, GOLD, METAL))
    f.arms(br, sd, right=(-0.74, 0.92, 0.28), left=(0.74, 0.84, 0.34), r=0.165, hr=0.165)
    for s in (-1, 1):
        f.add(3 if s < 0 else 4, torus((0, 0, 0), 0.155, 0.055, 14, 6, GOLD, METAL).rot(rx=60, rz=s * 26).move(s * 0.67, 0.93 - (0.04 if s > 0 else 0), 0.20))
    f.add(3, axe(1.10, STEEL, two=True, s=1.05).rot(rx=-26, rz=20).move(-0.76, 0.92, 0.34))
    f.head(br, r=(0.50, 0.46, 0.45), ears=False)
    h = ball((0, -0.17, 0.34), (0.33, 0.24, 0.29), lt, SKIN, 18, 11, 2.3)
    for s in (-1, 1):
        h += ball((s * 0.13, -0.12, 0.61), (0.055, 0.045, 0.035), sd, SKIN, 8, 5)
        h += eye(s * 0.20, 0.12, 0.385, 0.105, rgb("ff5a1a"), tilt=0, lid=sd)
        h += horn(s, [(0.40, 0.26, 0.0), (0.74, 0.30, 0.04), (0.92, 0.54, 0.14), (0.84, 0.86, 0.24)], 0.145, BONE, GOLD)
        h += leaf_ear(0.36, 0.12, 0.06, br, lt).rot(rx=20).rot(rz=-s * 102).move(s * 0.44, 0.06, -0.02)
    h += brows(sd, tilt=26, r=0.05, y=0.27, z=0.39) + torus((0, 0, 0), 0.095, 0.026, 14, 6, GOLD, METAL).rot(rx=78).move(0, -0.24, 0.63) + mouth(0.26, -0.29, 0.575, c=sd, drop=-0.02)
    for x, y, z in ((0, 0.46, 0.18), (-0.16, 0.44, 0.10), (0.16, 0.44, 0.10), (0, 0.44, -0.12)):
        h += lock([(x, y - 0.06, z), (x * 1.2, y + 0.10, z + 0.10), (x * 1.1, y + 0.02, z + 0.27)], 0.12, sd)
    f.h(h)
    f.add(6, tube([(0, 0.66, -0.36), (0.12, 0.62, -0.62), (0.26, 0.80, -0.74)], [0.05, 0.035, 0.03], 7, br, SKIN) + ball((0.28, 0.86, -0.76), (0.08, 0.13, 0.08), sd, SKIN, 10, 7))
    f.piv[6] = (0, 0.66, -0.36)
    return f


def phoenix():
    f = Fig()
    rd, or_, yl = rgb("ff3f2a"), rgb("ff9a1f"), rgb("ffe04a")
    f.legs(or_, or_, 0.9)
    f.add(1, lathe([(0.0, 0.48), (0.24, 0.50), (0.38, 0.62), (0.41, 0.80), (0.35, 1.00), (0.22, 1.14), (0.0, 1.20)], 20, rd, SKIN, 1.0, 0.92))
    for r in range(3):
        for i in range(7 - r):
            a = (i - (6 - r) / 2) * 0.36
            f.add(1, ellipsoid((0, -0.06, 0), (0.075, 0.10, 0.03), 8, 5, yl if (r + i) % 2 else or_, SKIN).rot(rx=-14).rot(ry=math.degrees(a)).move(math.sin(a) * 0.37, 0.98 - r * 0.14, math.cos(a) * 0.36 - 0.01))
    f.add(3, feather_wing(-1, rd, or_, 0.98).rot(ry=-20, rx=-14).move(-0.34, 0.94, -0.04))
    f.add(4, feather_wing(1, rd, or_, 0.98).rot(ry=20, rx=-14).move(0.34, 0.94, -0.04))
    for i, a in enumerate((-34, 0, 34)):
        f.add(6, lock([(0, 0.62, -0.30), (math.sin(math.radians(a)) * 0.36, 0.66, -0.66), (math.sin(math.radians(a)) * 0.60, 0.96, -0.98)], 0.12, (or_, yl, or_)[i], GLOW if i == 1 else SKIN))
    f.piv[6] = (0, 0.62, -0.3)
    f.head(rd, ears=False)
    h = eyes(0.20, 0.06, 0.40, 0.125, iris=rgb("ff8a1a")) + brows(yl, tilt=20, r=0.04, y=0.24)
    h += cone((0, -0.06, 0.38), (0, -0.16, 0.76), 0.14, 10, yl, SKIN) + cone((0, -0.17, 0.36), (0, -0.22, 0.60), 0.10, 9, or_, SKIN)
    for s in (-1, 1):
        h += lock([(s * 0.40, -0.02, 0.20), (s * 0.58, -0.10, 0.04), (s * 0.66, 0.06, -0.20)], 0.13, or_)
        h += ball((s * 0.30, -0.12, 0.36), (0.10, 0.08, 0.05), or_, SKIN, 9, 6)
    f.h(h)
    t = Geo()
    for a, L, c in ((-44, 0.55, or_), (-20, 0.74, yl), (4, 0.92, rgb("fff07a")), (28, 0.74, yl), (52, 0.55, or_)):
        t += lock([(0.06 * a / 30, 0.36, 0.10), (math.sin(math.radians(a)) * L * 0.5, 0.36 + L * 0.42, -0.02), (math.sin(math.radians(a * 1.3)) * L * 0.8, 0.36 + L * 0.72, -0.20)], 0.125, c, GLOW)
    f.spring(t, (0, 0.36, 0.05))
    return f


def clock(r=0.26):
    g = lathe([(0.0, -0.04), (r, -0.04), (r, 0.04), (0.0, 0.045)], 24, rgb("fff8e0"), SKIN).rot(rx=90)
    g += torus((0, 0, 0), r, 0.05, 24, 6, GOLD, METAL).rot(rx=90)
    for i in range(12):
        a = math.radians(i * 30)
        g += rbox((math.sin(a) * r * 0.76, math.cos(a) * r * 0.76, 0.05), (0.022, 0.022 if i % 3 else 0.055, 0.015), 0.004, INK, SKIN).rot(rz=0)
    g += rbox((0, r * 0.28, 0.06), (0.034, r * 0.58, 0.02), 0.006, INK, SKIN) + rbox((0, r * 0.20, 0.06), (0.034, r * 0.42, 0.02), 0.006, rgb("e8303a"), SKIN).rot(rz=-110)
    return g


def chrono():
    f = Fig()
    br, tl = rgb("8a4a9a"), rgb("2fc8b8")
    f.legs(rgb("5a4a6a"), LEATHER).torso(br, w=1.04, belt=LEATHER)
    f.add(1, clock(0.23).rot(rx=-10).move(0, 0.94, 0.37))
    f.add(1, tube([(0.20, 0.86, 0.36), (0.34, 0.70, 0.28), (0.22, 0.64, 0.34)], 0.018, 5, GOLD, METAL))
    f.arms(br, WHT, right=(-0.58, 0.92, 0.32), left=(0.56, 0.92, 0.38), r=0.125)
    s = staff(1.35, rgb("5a3a24"), 0.04)
    hg = lathe([(0.0, 0.0), (0.15, 0.0), (0.15, 0.04), (0.12, 0.05), (0.11, 0.14), (0.025, 0.22), (0.11, 0.30), (0.12, 0.39), (0.15, 0.40), (0.15, 0.44), (0.0, 0.44)], 16, rgb("9af6ff"), GLASS)
    hg.f = [(i, GOLD if (hg.fc(i).y < 0.05 or hg.fc(i).y > 0.39) else c, METAL if (hg.fc(i).y < 0.05 or hg.fc(i).y > 0.39) else k) for i, c, k in hg.f]
    hg += cone((0, 0.045, 0), (0, 0.15, 0), 0.085, 10, rgb("ffd23a"), GLOW)
    for a in range(0, 360, 90):
        hg += tube([(0.135 * math.sin(math.radians(a)), 0.02, 0.135 * math.cos(math.radians(a))), (0.135 * math.sin(math.radians(a)), 0.42, 0.135 * math.cos(math.radians(a)))], 0.018, 5, GOLD, METAL)
    f.add(3, (s + hg.scale(1.15).move(0, 0.86, 0)).rot(rx=8, rz=12).move(-0.60, 0.92, 0.36))
    for i, (r, x, y) in enumerate(((0.13, 0.60, 1.16), (0.085, 0.74, 1.32))):
        g = torus((0, 0, 0), r * 0.62, r * 0.28, 12, 5, GOLD if i == 0 else tl, METAL).rot(rx=90)
        for a in range(0, 360, 60):
            g += rbox((0, r * 1.0, 0), (r * 0.42, r * 0.42, 0.05), 0.01, GOLD if i == 0 else tl, METAL).rot(rz=a)
        f.add(4, g.rot(rx=-20).move(x, y, 0.42))
    f.head(SKN)
    h = eyes(iris=rgb("2fa89a"), r=0.11) + brows(rgb("f0f0f8"), tilt=6, r=0.045) + nose(SKN2, 0.07) + moustache(rgb("f0f0f8"), 0.30, up=0.12, r=0.06) + mouth(0.14, -0.24, 0.43)
    h += torus((0, 0, 0), 0.15, 0.030, 18, 6, GOLD, METAL).rot(rx=86, ry=12).move(0.19, 0.03, 0.475) + ball((0.19, 0.03, 0.47), (0.135, 0.135, 0.05), rgb("c8fbff"), GLASS, 14, 6)
    h += hair_cap(rgb("f0f0f8"), 0.52, 40)
    for s_ in (-1, 1):
        h += lock([(s_ * 0.45, 0.08, 0.06), (s_ * 0.60, 0.02, 0.02), (s_ * 0.66, 0.18, -0.06)], 0.12, rgb("f0f0f8"))
    t = lathe([(0.0, 0.28), (0.64, 0.28), (0.67, 0.33), (0.42, 0.36), (0.40, 0.84), (0.44, 0.90), (0.0, 0.92)], 24, rgb("5a2f6a"), SKIN) + torus((0, 0.42, 0), 0.41, 0.055, 22, 6, tl, SKIN)
    t += clock(0.15).move(0.0, 0.60, 0.42)
    h += t.rot(rx=-6, rz=-6, pivot=(0, 0.3, 0)).move(0, 0.04, -0.03)
    f.h(h)
    f.cape(rgb("5a2f6a"), tl, 0.44, 0.72)
    return f


def necromancer():
    f = Fig()
    gn, gl, bk = rgb("2f5a4a"), rgb("6affa0"), rgb("23302e")
    f.torso(gn, rgb("5affa0"), robe=True, belt=BONE, buckle=GOLD)
    for i in range(3):
        for s in (-1, 1):
            f.add(1, tube([(0, 0.98 - i * 0.085, 0.35 + i * 0.02), (s * 0.16, 0.99 - i * 0.085, 0.32 + i * 0.02), (s * 0.24, 0.93 - i * 0.085, 0.24)], 0.024, 6, BONE, SKIN))
    f.arms(gn, rgb("c8d8c8"), right=(-0.58, 0.92, 0.32), left=(0.56, 0.98, 0.40), r=0.14)
    s = staff(1.45, rgb("4a3a30"), 0.045) + skull(1.05, BONE, gl, True).rot(rx=-20).move(0, 1.18, 0.03)
    for q in (-1, 1):
        s += lock([(q * 0.14, 1.20, 0), (q * 0.34, 1.28, 0), (q * 0.36, 1.52, 0.03)], 0.065, rgb("4a3a30"))
    f.add(3, s.rot(rx=8, rz=10).move(-0.60, 0.92, 0.36))
    f.add(4, flame(rgb("3aff8a"), rgb("d8ffd0"), 0.40, 0.14).move(0.58, 1.06, 0.46))
    f.h(hood(gn, bk, 0.58, 0.44, 0.42))
    h = ball((0, 0, 0.02), (0.44, 0.44, 0.39), rgb("c8d8c8"), SKIN, 20, 12)
    for s_ in (-1, 1):
        h += ball((s_ * 0.17, 0.03, 0.355), (0.115, 0.105, 0.06), rgb("5a7a6a"), SKIN, 12, 7) + glow_eye(s_ * 0.17, 0.03, 0.40, 0.075, gl, 0.9)
        h += horn(s_, [(0.38, 0.40, 0.05), (0.66, 0.52, 0.0), (0.74, 0.82, -0.06), (0.56, 1.02, -0.10)], 0.12, BONE, GOLD)
    h += brows(bk, tilt=22, r=0.036, y=0.17, z=0.39) + mouth(0.26, -0.18, 0.385, c=rgb("2a4a3a"), drop=-0.03) + beard(rgb("e8f0e8"), 0.20, 0.36, y=-0.26, z=0.20, point=0.18)
    f.h(h)
    f.cape(gn, rgb("3aff8a"), 0.46, 0.74)
    return f


def magnet():
    f = Fig()
    vi, rd, cy = rgb("6a4ae0"), rgb("ff3a4e"), rgb("6af0ff")
    f.legs(rgb("3a2f7a"), vi, 1.05).torso(vi, w=1.08, belt=rgb("3a2f7a"), code=SKIN)
    f.add(1, ball((0, 0.98, 0.30), (0.13, 0.13, 0.06), cy, GLOW, 14, 7) + torus((0, 0, 0), 0.145, 0.04, 16, 6, STEEL, METAL).rot(rx=84).move(0, 0.98, 0.30))
    f.arms(rgb("3a2f7a"), STEEL, right=(-0.62, 0.98, 0.36), left=(0.62, 0.98, 0.36), r=0.13, hr=0.14, pad=(vi, METAL, 0.22))
    for s in (-1, 1):
        g = tube([(-0.13, 0.20, 0), (-0.13, 0.06, 0), (-0.08, -0.06, 0), (0.08, -0.06, 0), (0.13, 0.06, 0), (0.13, 0.20, 0)], 0.062, 8, rd, SKIN)
        for q in (-1, 1):
            g += tube([(q * 0.13, 0.18, 0), (q * 0.13, 0.30, 0)], 0.064, 8, WHT, METAL)
        f.add(3 if s < 0 else 4, g.rot(rx=30).move(s * 0.64, 1.08, 0.46))
    f.head(vi, ears=False)
    h = ball((0, -0.02, 0.06), (0.44, 0.33, 0.43), INK, SKIN, 22, 10, 2.4)
    for s in (-1, 1):
        h += glow_eye(s * 0.17, 0.02, 0.455, 0.095, cy, 1.15, tilt=-14)
    h += torus((0, 0, 0), 0.50, 0.05, 24, 6, STEEL, METAL).rot(rx=90).scale(0.94, 0.70, 1).move(0, -0.02, 0.18)
    h += rbox((0, -0.20, 0.47), (0.22, 0.04, 0.03), 0.012, cy, GLOW)
    m = tube([(-0.36, 0.98, 0), (-0.36, 0.72, 0), (-0.26, 0.50, 0), (0, 0.40, 0), (0.26, 0.50, 0), (0.36, 0.72, 0), (0.36, 0.98, 0)], 0.145, 12, rd, SKIN, up=(0, 0, 1))
    for s in (-1, 1):
        m += tube([(s * 0.36, 0.92, 0), (s * 0.36, 1.18, 0)], 0.148, 12, WHT, METAL)
    f.h(h)
    f.h(m.rot(rx=-6))
    z = Geo()
    for i in range(6):
        t = i / 5
        z += ball((-0.30 + 0.60 * t, 1.26 + (0.09 if i % 2 else -0.03), 0), 0.05, cy, GLOW, 8, 5)
    pts = [(-0.34 + 0.68 * i / 6, 1.25 + (0.10 if i % 2 else -0.06), 0) for i in range(7)]
    z += tube(pts, 0.026, 5, cy, GLOW)
    f.spring(z, (0, 1.1, 0))
    return f


def king():
    f = Fig()
    rd, wh = rgb("d8243a"), rgb("fbf6ea")
    f.torso(rd, wh, robe=True, belt=GOLD)
    f.add(1, plate([(-0.16, 0.36), (0.16, 0.36), (0.22, -0.46), (-0.22, -0.46)], 0.03, wh, SKIN).rot(rx=-20).move(0, 0.76, 0.40))
    for x, y in ((-0.08, 0.96), (0.09, 0.86), (-0.10, 0.70), (0.11, 0.60), (0.0, 0.48)):
        f.add(1, ellipsoid((x, y, 0.43 + (0.80 - y) * 0.36), (0.022, 0.04, 0.014), 6, 4, INK, SKIN))
    c = torus((0, 1.10, 0), 0.30, 0.13, 22, 7, wh, SKIN, 1.10, 0.98)
    for i in range(12):
        a = math.radians(i * 30 + 8)
        c += ball((math.sin(a) * 0.42, 1.14, math.cos(a) * 0.38), (0.026, 0.04, 0.026), INK, SKIN, 6, 4)
    f.add(1, c)
    f.arms(rd, SKN, right=(-0.60, 0.92, 0.34), left=(0.56, 0.86, 0.40), r=0.145)
    for s, p in ((-1, (-0.55, 0.95, 0.26)), (1, (0.52, 0.90, 0.32))):
        f.add(3 if s < 0 else 4, torus((0, 0, 0), 0.135, 0.06, 14, 6, wh, SKIN).rot(rx=62, rz=s * 24).move(*p))
    s = tube([(0, -0.40, 0), (0, 0.55, 0)], 0.042, 8, GOLD, METAL) + ball((0, 0.66, 0), 0.13, rgb("4a8cff"), GLASS, 14, 9) + torus((0, 0.66, 0), 0.135, 0.028, 16, 5, GOLD, METAL) + torus((0, 0, 0), 0.135, 0.028, 16, 5, GOLD, METAL).rot(rx=90).move(0, 0.66, 0)
    s += rbox((0, 0.88, 0), (0.05, 0.18, 0.05), 0.012, GOLD, METAL) + rbox((0, 0.89, 0), (0.15, 0.05, 0.05), 0.012, GOLD, METAL)
    f.add(3, s.rot(rx=8, rz=14).move(-0.62, 0.92, 0.38))
    o = ball((0, 0, 0), 0.15, GOLD, METAL, 16, 10) + torus((0, 0, 0), 0.15, 0.025, 16, 5, rgb("ff4a5e"), SKIN) + rbox((0, 0.20, 0), (0.035, 0.13, 0.035), 0.01, GOLD, METAL) + rbox((0, 0.21, 0), (0.10, 0.035, 0.035), 0.01, GOLD, METAL)
    f.add(4, o.move(0.58, 1.02, 0.46))
    f.head(SKN, chin=0.9)
    h = eyes(iris=rgb("2f7fd8"), r=0.105) + brows(wh, tilt=8, r=0.055) + nose(rgb("ff9a88"), 0.09) + beard(wh, 0.43, 0.44) + moustache(wh, 0.34, up=0.04, r=0.08)
    for s_ in (-1, 1):
        h += ball((s_ * 0.33, -0.08, 0.35), (0.085, 0.06, 0.05), rgb("ff9a8a"), SKIN, 9, 5) + lock([(s_ * 0.47, 0.14, 0.02), (s_ * 0.58, -0.12, 0.02), (s_ * 0.48, -0.38, 0.06)], 0.14, wh)
    h += hair_cap(wh, 0.52, 40)
    k = torus((0, 0.30, 0), 0.47, 0.065, 26, 6, GOLD, METAL, 1.0, 0.97)
    rr = []
    for j, y in ((1.0, 0.28), (1.06, 0.46), (1.12, None)):
        rr.append([V(math.sin(a) * 0.47 * j, y if y else 0.50 + 0.24 * abs(math.cos(a * 4)) ** 1.5, math.cos(a) * 0.455 * j) for a in np.linspace(0, 2 * math.pi, 33)[:-1]])
    k += loft(rr, GOLD, METAL) + loft([[p * 0.955 + V(0, 0.01, 0) for p in r] for r in rr], rgb("d89a20"), METAL, flip=True)
    k += ellipsoid((0, 0.32, 0), (0.42, 0.34, 0.41), 18, 6, rd, SKIN, 0, 90)
    for i in range(8):
        a = i * math.pi / 4
        k += ball((math.sin(a) * 0.535, 0.77, math.cos(a) * 0.52), 0.058, GOLD if i % 2 else WHT, METAL if i % 2 else SKIN, 9, 6)
        k += ball((math.sin(a) * 0.51, 0.40, math.cos(a) * 0.495), (0.06, 0.06, 0.045) if i % 4 == 0 else 0.045, (rgb("ff3a52"), rgb("3aa8ff"))[i % 2], GLASS, 9, 6)
    h += k.rot(rx=-6, pivot=(0, 0.3, 0))
    f.h(h)
    f.cape(rd, rgb("8a1428"), 0.52, 0.80, 1.45)
    return f


def dragon():
    f = Fig()
    rd, yl, dk = rgb("e83a2a"), rgb("ffd88a"), rgb("a81f1c")
    for s in (-1, 1):
        f.add(1, ball((s * 0.27, 0.50, 0.06), (0.21, 0.22, 0.27), rd, SKIN, 14, 9))
        for k in (-1, 0, 1):
            f.add(1, cone((s * 0.27 + k * 0.09, 0.40, 0.26), (s * 0.27 + k * 0.11, 0.37, 0.42), 0.045, 6, BONE, SKIN))
    f.add(1, lathe([(0.0, 0.42), (0.34, 0.46), (0.46, 0.62), (0.47, 0.80), (0.39, 1.00), (0.26, 1.14), (0.0, 1.20)], 20, rd, SKIN, 1.0, 0.94))
    for i in range(5):
        y = 0.52 + i * 0.135
        w = (0.26, 0.31, 0.31, 0.27, 0.20)[i]
        f.add(1, ellipsoid((0, y, (0.30, 0.36, 0.355, 0.29, 0.21)[i]), (w, 0.085, 0.10), 14, 6, yl, SKIN))
    f.arms(rd, rd, right=(-0.54, 0.90, 0.42), left=(0.54, 0.90, 0.42), r=0.12, hr=0.12)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            f.add(3 if s < 0 else 4, cone((s * 0.54 + k * 0.06, 0.92, 0.51), (s * 0.54 + k * 0.09, 0.92, 0.64), 0.034, 6, BONE, SKIN))
        f.add(3 if s < 0 else 4, bat_wing(s, dk, rgb("ff9a3a"), 0.98).rot(ry=s * 24, rx=-12).move(s * 0.24, 1.00, -0.30))
    t = tube([(0, 0.60, -0.36), (0.18, 0.44, -0.62), (0.48, 0.46, -0.70), (0.66, 0.66, -0.60)], [0.20, 0.15, 0.09, 0.03], 10, rd, SKIN) + plate([(0, 0.18), (0.13, 0), (0, -0.10), (-0.13, 0)], 0.03, rgb("ff9a3a"), SKIN).rot(rz=-30).move(0.72, 0.76, -0.58)
    f.add(6, t)
    f.piv[6] = (0, 0.6, -0.36)
    f.head(rd, r=(0.50, 0.44, 0.45), ears=False)
    h = ball((0, -0.13, 0.36), (0.33, 0.21, 0.31), rd, SKIN, 18, 11, 2.4) + ball((0, -0.25, 0.32), (0.30, 0.12, 0.28), yl, SKIN, 16, 8, 2.3)
    for s in (-1, 1):
        h += ball((s * 0.14, 0.0, 0.62), (0.065, 0.05, 0.05), dk, SKIN, 9, 6) + ball((s * 0.14, 0.01, 0.655), (0.030, 0.022, 0.02), INK, SKIN, 6, 4)
        h += eye(s * 0.215, 0.16, 0.355, 0.125, rgb("ffb01a"), lid=dk)
        h += cone((s * 0.17, -0.19, 0.60), (s * 0.17, -0.31, 0.62), 0.036, 6, WHT, SKIN)
        h += horn(s, [(0.28, 0.32, -0.06), (0.46, 0.60, -0.18), (0.50, 0.90, -0.22), (0.40, 1.08, -0.16)], 0.125, BONE, None)
        h += leaf_ear(0.36, 0.13, 0.05, rd, rgb("ff9a3a")).rot(rz=-s * 74).move(s * 0.44, 0.04, -0.06)
    h += brows(dk, tilt=24, r=0.052, y=0.31, z=0.36) + mouth(0.42, -0.165, 0.60, c=dk, drop=0.02, r=0.016)
    f.h(h)
    c = Geo()
    for i in range(6):
        a = math.radians(-34 + i * 30)
        p = V(0, math.cos(a) * 0.42, -math.sin(a) * 0.42)
        c += loft([ring(p.x, p.y, p.z, 0.045, 0.10, 6), ring(p.x, p.y + math.cos(a) * 0.26, p.z - math.sin(a) * 0.26 - 0.03, 0.004, 0.004, 6)], rgb("ff9a3a"), SKIN)
    f.spring(c.oriented(), (0, 0.4, 0))
    return f


def skeleton():
    f = Fig()
    gl = rgb("6affa0")
    for s in (-1, 1):
        f.add(1, tube([(s * 0.14, 0.62, 0), (s * 0.18, 0.40, 0.02)], 0.05, 7, BONE, SKIN) + ball((s * 0.19, TOP + 0.05, 0.07), (0.09, 0.06, 0.15), BONE, SKIN, 9, 6))
        for i in range(4):
            f.add(1, tube([(0, 1.02 - i * 0.10, 0.20), (s * 0.20, 1.04 - i * 0.10, 0.16), (s * (0.27 - i * 0.02), 1.0 - i * 0.10, 0.0), (0, 1.0 - i * 0.10, -0.14)], 0.032, 6, BONE, SKIN))
    f.add(1, tube([(0, 0.60, -0.04), (0, 1.16, -0.06)], 0.055, 7, BONE, SKIN) + ball((0, 0.62, 0), (0.21, 0.09, 0.13), BONE, SKIN, 12, 7) + ball((0, 0.86, 0.0), 0.11, gl, GLOW, 10, 7))
    f.arms(BONE, BONE, right=(-0.52, 0.86, 0.32), left=(0.52, 0.80, 0.34), r=0.05, hr=0.09)
    f.add(3, sword(0.70, 0.08, rgb("a8b0a8"), rgb("7a6a4a"), LEATHER).rot(rx=-16, rz=20).move(-0.54, 0.88, 0.36))
    h = ball((0, 0.05, 0), (0.50, 0.46, 0.46), BONE, SKIN, 22, 13) + rbox((0, -0.31, 0.12), (0.52, 0.24, 0.48), 0.09, BONE, SKIN)
    for s in (-1, 1):
        h += ball((s * 0.19, 0.0, 0.40), (0.145, 0.15, 0.09), INK, SKIN, 14, 8) + glow_eye(s * 0.19, -0.01, 0.46, 0.066, gl, 1.0)
    h += ball((0, -0.15, 0.45), (0.05, 0.065, 0.03), INK, SKIN, 8, 5)
    for x in (-0.18, -0.09, 0, 0.09, 0.18):
        h += rbox((x, -0.33, 0.36), (0.022, 0.15, 0.02), 0.005, INK, SKIN)
    f.h(h)
    return f


def frog():
    """What the witch makes of an enemy: it sits on the head of the hero, so only the frog itself."""
    g = Geo()
    gr, lt, dk = rgb("5fd84a"), rgb("e9f7b0"), rgb("2f8f2c")
    g += ball((0, 0.30, 0), (0.44, 0.31, 0.38), gr, SKIN, 20, 12, 2.2) + ball((0, 0.24, 0.05), (0.38, 0.22, 0.36), lt, SKIN, 18, 10, 2.2)
    for s in (-1, 1):
        g += ball((s * 0.21, 0.58, 0.10), 0.15, gr, SKIN, 14, 9) + eye(s * 0.215, 0.61, 0.17, 0.11, rgb("c9731a"), tall=1.05)
        g += ball((s * 0.40, 0.12, -0.02), (0.17, 0.12, 0.24), gr, SKIN, 12, 7) + ball((s * 0.24, 0.05, 0.32), (0.10, 0.045, 0.12), dk, SKIN, 9, 5)
        g += ball((s * 0.32, 0.30, 0.27), (0.06, 0.04, 0.035), rgb("ff9aa8"), SKIN, 8, 5)
    g += tube([(t * 0.25, 0.32 - 0.05 * (1 - t * t), 0.385 - 0.09 * t * t) for t in np.linspace(-1, 1, 7)], 0.016, 6, dk, SKIN)
    k = torus((0, 0.62, -0.10), 0.15, 0.03, 14, 5, GOLD, METAL)
    for i in range(5):
        a = i * math.pi * 0.4
        k += cone((math.sin(a) * 0.15, 0.63, -0.10 + math.cos(a) * 0.15), (math.sin(a) * 0.18, 0.80, -0.10 + math.cos(a) * 0.18), 0.05, 5, GOLD, METAL)
    g += k
    g.oriented()
    return tagged(arrays(g, 58, ao_with(g, bvh_of([g]), 0.25, 0.5, 0.0)), 1, (0, 0, 0))


LIST = [("witch", witch), ("druid", druid), ("samurai", samurai), ("robot", robot), ("pyro", pyro), ("minotaur", minotaur), ("phoenix", phoenix), ("chrono", chrono),
        ("necromancer", necromancer), ("magnet", magnet), ("king", king), ("dragon", dragon), ("skeleton", skeleton)]

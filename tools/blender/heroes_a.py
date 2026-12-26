"""Heroes 1-12."""
from figure import *  # noqa: F403


def paladin():
    f = Fig()
    wh, bl = rgb("f4f6ff"), rgb("3f7fe8")
    f.legs(rgb("c9d2e6"), GOLD).torso(wh, code=METAL, w=1.06, belt=GOLD, buckle=bl)
    f.add(1, plate([(-0.17, 0.10), (0.17, 0.10), (0.13, -0.40), (0, -0.48), (-0.13, -0.40)], 0.03, bl, SKIN).move(0, 0.72, 0.36))
    f.add(1, star5(0.12, 0.03, GOLD, inner=0.6, n=8).move(0, 0.99, 0.31))
    f.arms(wh, wh, right=(-0.58, 0.86, 0.32), left=(0.50, 0.80, 0.36), pad=(GOLD, METAL, 0.20))
    f.add(3, sword(0.92, 0.09).rot(rx=24, rz=14).move(-0.60, 0.88, 0.34))
    f.add(4, round_shield(0.44, bl).rot(ry=16).move(0.58, 0.82, 0.48))
    f.add(4, star5(0.17, 0.02, GOLD, inner=0.55, n=8).rot(ry=16).move(0.61, 0.82, 0.575))
    f.head(SKN)
    h = eyes(iris=rgb("2f6fd0")) + brows(rgb("c98a2a"), tilt=8) + nose(SKN2) + mouth(0.20)
    # helmet: a cap with a brow band, cheek plates, wings
    h += ellipsoid((0, 0.05, -0.02), (0.545, 0.53, 0.525), 24, 8, wh, METAL, 24, 90)
    c = ellipsoid((0, 0.02, -0.04), (0.545, 0.56, 0.52), 24, 10, wh, METAL, -48, 30)
    c.f = [q for q in c.f if c.fc(q[0]).z < 0.16]
    h += c
    h += torus((0, 0.265, -0.02), 0.50, 0.05, 24, 6, GOLD, METAL, 1.0, 0.97)
    h += rbox((0, 0.36, 0.47), (0.10, 0.26, 0.09), 0.03, GOLD, METAL)
    for s in (-1, 1):
        for i, (l, a) in enumerate(((0.44, 28), (0.36, 48), (0.27, 70))):
            h += ellipsoid((0, l / 2, 0), (0.075, l / 2, 0.035), 10, 7, WHT, SKIN).rot(rz=-s * a).move(s * 0.50, 0.24 - i * 0.07, -0.05 - i * 0.03)
        h += ball((s * 0.52, 0.20, -0.03), 0.075, GOLD, METAL, 10, 7)
    f.h(h)
    pl = Geo()
    for i in range(7):
        t = i / 6
        pl += ball((0, 0.60 + 0.20 * math.sin(t * 2.6), 0.16 - t * 0.72), (0.085, 0.16 - t * 0.05, 0.12), bl, SKIN, 10, 7)
    f.spring(pl, (0, 0.55, 0))
    return f


def berserker():
    f = Fig()
    rd, sk = rgb("e8481f"), rgb("f2a878")
    f.legs(LEATHER, rgb("5a3520")).torso(sk, w=1.12, belly=0.98)
    f.add(1, lathe([(0.36, 0.52), (0.43, 0.56), (0.43, 0.70), (0.38, 0.76)], 18, FUR, SKIN, 1.10, 0.9))
    for a in range(0, 360, 36):
        f.add(1, cone((0.42 * math.sin(math.radians(a)), 0.60, 0.34 * math.cos(math.radians(a))), (0.44 * math.sin(math.radians(a)), 0.42, 0.37 * math.cos(math.radians(a))), 0.09, 6, FUR, SKIN))
    f.add(1, tube([(-0.36, 1.06, 0.12), (0, 0.90, 0.345), (0.33, 0.70, 0.25)], 0.055, 8, LEATHER, SKIN))
    f.arms(sk, sk, right=(-0.64, 0.92, 0.26), left=(0.64, 0.92, 0.26), r=0.135, hr=0.15)
    for s in (-1, 1):
        f.add(3 if s < 0 else 4, torus((0, 0, 0), 0.125, 0.045, 12, 5, LEATHER, SKIN).rot(rx=70).move(s * 0.60, 0.94, 0.17))
        f.add(3 if s < 0 else 4, axe(0.92, s=1.05).scale(s, 1, 1).rot(rx=-34, rz=-s * 24).move(s * 0.66, 0.92, 0.30))
    f.head(sk, chin=1.0)
    h = eyes(iris=rgb("c8361a"), r=0.105, lid=rgb("d98a5c")) + brows(rd, tilt=26, r=0.05, y=0.17) + nose(rgb("e08a60"), 0.075)
    h += mouth(0.30, -0.20, 0.43, teeth=True) + beard(rd, 0.42, 0.46, y=-0.24) + moustache(rd, 0.27, up=-0.08, r=0.065)
    for y in (-0.04, 0.05):  # war paint
        for s in (-1, 1):
            h += rbox((s * 0.40, y - 0.06, 0.26), (0.13, 0.035, 0.04), 0.01, rgb("ff3a2a"), SKIN).rot(ry=s * 40, pivot=(s * 0.40, y, 0.26))
    f.h(h)
    m = Geo()
    for i in range(8):
        t = i / 7
        a = math.radians(-62 + t * 150)
        p = V(0, math.cos(a) * 0.46, -math.sin(a) * 0.46)
        m += lock([p, p * 1.45 + V(0, 0, -0.06), p * 1.85 + V(0, 0.02, -0.20)], 0.115, rd if i % 2 else rgb("ff6a2a"))
    f.spring(m, (0, 0.45, 0))
    return f


def tank():
    f = Fig()
    st, bl, dk = rgb("8fb0e0"), rgb("3f6fd8"), rgb("5a74a8")
    f.legs(dk, st, 1.25).torso(st, code=METAL, w=1.26, d=0.95, belly=1.06, belt=dk)
    f.arms(dk, st, right=(-0.66, 0.74, 0.28), left=(0.42, 0.74, 0.48), r=0.14, hr=0.16, pad=(bl, METAL, 0.27))
    f.add(3, hammer(0.72, rgb("aab6cc"), s=1.05).rot(rx=30, rz=16).move(-0.68, 0.76, 0.32))
    sh = Geo()
    rings = []
    for z, k in ((0.0, 1.0), (0.05, 1.0), (0.08, 0.90)):
        rings.append([V(x * k, y * k, z + 0.10 * (1 - (x / 0.42) ** 2)) for x, y in ((-0.42, 0.46), (-0.2, 0.52), (0, 0.55), (0.2, 0.52), (0.42, 0.46), (0.42, -0.30), (0.24, -0.50), (0, -0.62), (-0.24, -0.50), (-0.42, -0.30))])
    sh += loft([rings[0], rings[1]], GOLD, METAL, cap0=True) + loft([rings[1], rings[2]], bl, SKIN, cap1=True)
    sh += rbox((0, -0.02, 0.19), (0.11, 0.84, 0.06), 0.02, WHT, METAL) + rbox((0, 0.10, 0.165), (0.62, 0.11, 0.06), 0.02, WHT, METAL)
    f.add(4, sh.oriented().rot(ry=10).move(0.38, 0.86, 0.56))
    # a bucket helmet with a glowing slit
    h = lathe([(0.0, -0.44), (0.46, -0.44), (0.53, -0.38), (0.545, 0.0), (0.52, 0.30), (0.40, 0.46), (0.18, 0.54), (0.0, 0.55)], 22, st, METAL, 1.0, 0.95, power=2.3)
    h += torus((0, -0.36, 0), 0.535, 0.045, 22, 6, GOLD, METAL, 1.0, 0.95)
    h += rbox((0, 0.06, 0.465), (0.72, 0.13, 0.14), 0.03, INK, SKIN)
    for s in (-1, 1):
        h += glow_eye(s * 0.17, 0.06, 0.53, 0.062, rgb("8ff0ff"), 0.9, out=6)
        for k in range(3):
            h += ball((s * (0.14 + k * 0.09), -0.17 - (k % 2) * 0.09, 0.50 - k * 0.03), 0.026, INK, SKIN, 6, 4)
        h += horn(s, [(0.48, 0.24, 0), (0.70, 0.34, 0.02), (0.80, 0.58, 0.04)], 0.11, BONE, GOLD)
    h += rbox((0, 0.02, 0.50), (0.085, 0.72, 0.10), 0.03, GOLD, METAL)
    f.h(h)
    pl = lock([(0, 0.52, 0), (0, 0.82, -0.06), (0, 0.88, -0.34), (0, 0.62, -0.62)], 0.13, rgb("ff4a5e"))
    f.spring(pl, (0, 0.5, 0))
    return f


def reaper():
    f = Fig()
    bk, gl = rgb("3c3a52"), rgb("5dffc8")
    f.torso(bk, rgb("26253a"), robe=True, belt=rgb("7a6a4a"))
    f.arms(bk, BONE, right=(-0.52, 0.84, 0.36), left=(0.46, 0.82, 0.36), r=0.13, hr=0.115)
    s = staff(1.75, rgb("6a4a34"), 0.045, -0.55)
    bl = Geo()
    up, dn = [], []
    for i in range(9):
        t = i / 8
        a = math.radians(10 + 105 * t)
        c = V(-0.10 + 0.05 * t, 0.62, 0)
        up.append(c + V(math.sin(a) * 0.80, math.cos(a) * 0.62, 0))
        w = 0.20 * (1 - t) ** 0.7 + 0.004
        dn.append(c + V(math.sin(a) * (0.80 - w), math.cos(a) * (0.62 - w), 0))
    bl += loft([[V(p.x, p.y, -0.02) for p in up + dn[::-1]], [V(p.x, p.y, 0.02) for p in up + dn[::-1]]], rgb("e8fff6"), METAL, cap0=False, cap1=False)
    for z, fl in ((0.02, False), (-0.02, True)):
        for i in range(8):
            q = Geo()
            q.v = [V(p.x, p.y, z) for p in (up[i], dn[i], dn[i + 1], up[i + 1])]
            q.f = [((0, 1, 2, 3) if not fl else (3, 2, 1, 0), rgb("e8fff6"), METAL)]
            bl += q
    s += bl.move(-0.02, 0.0, 0)
    s += torus((0, 1.12, 0), 0.06, 0.03, 10, 5, GOLD, METAL)
    f.add(3, s.rot(rx=10, rz=8).move(-0.54, 0.84, 0.40))
    f.h(hood(bk, INK, 0.58, 0.40, 0.41))
    h = ball((0, 0.02, 0.04), (0.42, 0.42, 0.38), BONE, SKIN, 20, 12) + rbox((0, -0.28, 0.20), (0.36, 0.20, 0.30), 0.06, BONE, SKIN)
    for s in (-1, 1):
        h += ball((s * 0.155, 0.02, 0.36), (0.125, 0.135, 0.08), INK, SKIN, 12, 8)
        h += glow_eye(s * 0.155, 0.01, 0.415, 0.058, gl, 1.0)
    h += ball((0, -0.12, 0.415), (0.040, 0.055, 0.03), INK, SKIN, 8, 5)
    for x in (-0.12, -0.04, 0.04, 0.12):
        h += rbox((x, -0.31, 0.352), (0.022, 0.13, 0.02), 0.005, INK, SKIN)
    f.h(h)
    f.cape(bk, rgb("1d8f74"), 0.46, 0.72)
    return f


def ice_mage():
    f = Fig()
    bl, lt, ic = rgb("2f8fe8"), rgb("d8f4ff"), rgb("8fe8ff")
    f.torso(bl, lt, robe=True, belt=lt, buckle=ic)
    f.add(1, plate([(-0.10, 0.2), (0.10, 0.2), (0.17, -0.42), (-0.17, -0.42)], 0.03, lt, SKIN).rot(rx=-22).move(0, 0.62, 0.42))
    f.arms(bl, PALE, right=(-0.56, 0.86, 0.30), left=(0.54, 0.98, 0.36), r=0.14)
    for s in (-1, 1):
        f.add(3 if s < 0 else 4, torus((0, 0, 0), 0.13, 0.06, 12, 6, WHT, SKIN).rot(rx=60, rz=s * 30).move(s * 0.53, 0.90 + (0.10 if s > 0 else 0), 0.24))
    st = staff(1.5, rgb("e8f6ff"), 0.045)
    for a, l in ((0, 0.52), (-38, 0.34), (38, 0.34)):
        st += crystal(ic, 0.11, l).move(0, l * 0.5, 0).rot(rz=a).move(0, 1.02, 0)
    st += torus((0, 1.03, 0), 0.10, 0.045, 12, 6, GOLD, METAL)
    f.add(3, st.rot(rx=14, rz=8).move(-0.58, 0.86, 0.34))
    b = Geo()
    for a in range(0, 360, 60):
        b += crystal(ic, 0.045, 0.30).rot(rz=a)
    f.add(4, (b + crystal(WHT, 0.09, 0.18)).move(0.56, 1.24, 0.42))
    f.head(PALE)
    h = eyes(iris=rgb("1f9fe0"), r=0.12) + brows(rgb("a8dcff"), tilt=4) + nose(rgb("ccd8ff"), 0.05) + mouth(0.16, c=rgb("4a6ab0"))
    h += hair_cap(rgb("bfe8ff"), 0.54, 26)
    for s in (-1, 1):
        h += lock([(s * 0.46, 0.18, 0.10), (s * 0.56, -0.12, 0.10), (s * 0.50, -0.46, 0.06)], 0.13, rgb("bfe8ff"))
        h += lock([(s * 0.05, 0.42, 0.34), (s * 0.24, 0.34, 0.44), (s * 0.42, 0.20, 0.36)], 0.10, rgb("d8f4ff"))
    for i, a in enumerate((-56, -28, 0, 28, 56)):
        l = (0.30, 0.42, 0.56, 0.42, 0.30)[i]
        h += crystal(ic, 0.095, l).move(0, l * 0.42, 0).rot(rz=-a).move(0.34 * math.sin(math.radians(a)), 0.42 * math.cos(math.radians(a * 0.7)) + 0.02, 0.10)
    f.h(h)
    f.cape(bl, ic, 0.44, 0.76, collar=WHT)
    return f


def bomb(r=0.36, c=rgb("34344a")):
    g = ball((0, 0, 0), r, c, SKIN, 20, 13)
    g += lathe([(0.10, r * 0.92), (0.12, r * 0.94), (0.12, r * 1.15), (0.0, r * 1.15)], 12, rgb("7a7f96"), METAL)
    g += tube([(0, r * 1.12, 0), (0.03, r * 1.38, 0.02), (0.13, r * 1.52, 0.05)], 0.028, 7, rgb("e8d8b0"), SKIN)
    g += flame(rgb("ff8a1f"), rgb("fff07a"), 0.24, 0.10).move(0.14, r * 1.48, 0.05)
    g += ball((-r * 0.42, r * 0.44, r * 0.66), (r * 0.17, r * 0.13, r * 0.10), WHT, SKIN, 8, 5)
    return g


def bomber():
    f = Fig()
    br, or_ = rgb("a8622c"), rgb("ff8a1f")
    f.legs(rgb("4a5a78"), INK).torso(br, belt=INK, w=1.05)
    for i in range(3):
        f.add(1, tube([(-0.20 + i * 0.11, 0.86, 0.335), (-0.17 + i * 0.11, 1.08, 0.27)], 0.052, 9, rgb("ff4a3c"), SKIN))
        f.add(1, tube([(-0.17 + i * 0.11, 1.08, 0.27), (-0.15 + i * 0.11, 1.17, 0.28)], 0.014, 5, BONE, SKIN))
    f.add(1, torus((0, 1.13, 0), 0.24, 0.10, 18, 7, BONE, SKIN, 1.05, 0.95))
    f.arms(br, LEATHER, right=(-0.34, 0.72, 0.52), left=(0.34, 0.72, 0.52), r=0.13)
    f.add(4, bomb().rot(ry=-20).move(0.0, 0.80, 0.70))
    f.head(SKN)
    h = eyes(iris=rgb("4a8a2a")) + brows(rgb("6a3a1a"), tilt=-8, r=0.04) + nose(SKN2, 0.09) + moustache(rgb("6a3a1a"), 0.34, up=0.10, r=0.075) + mouth(0.16, -0.25, 0.41)
    h += ellipsoid((0, 0.03, -0.03), (0.55, 0.54, 0.53), 24, 9, br, SKIN, 22, 90)
    c = ellipsoid((0, 0.0, -0.05), (0.55, 0.56, 0.52), 24, 10, br, SKIN, -55, 28)
    c.f = [q for q in c.f if c.fc(q[0]).z < 0.14]
    h += c + torus((0, 0.23, -0.02), 0.515, 0.045, 24, 6, INK, SKIN, 1.0, 0.97)
    for s in (-1, 1):
        h += torus((0, 0, 0), 0.155, 0.045, 16, 6, GOLD, METAL).rot(rx=90 - 34, ry=s * 14).move(s * 0.175, 0.39, 0.40)
        h += ball((s * 0.175, 0.39, 0.40), (0.14, 0.12, 0.08), rgb("ffb84a"), GLASS, 14, 7)
        h += ball((s * 0.52, -0.10, -0.02), (0.09, 0.20, 0.17), BONE, SKIN, 12, 8)
    f.h(h)
    return f


def monk():
    f = Fig()
    og, rd, sk = rgb("ff9a1f"), rgb("c8361f"), rgb("e8a06c")
    f.torso(og, rd, robe=True, belt=rd, buckle=None)
    f.add(1, tube([(-0.34, 1.10, 0.05), (-0.10, 0.94, 0.34), (0.22, 0.74, 0.36), (0.40, 0.56, 0.20)], [0.10, 0.11, 0.12, 0.13], 9, rd, SKIN))
    for i in range(13):
        a = math.radians(-100 + 200 * i / 12)
        f.add(1, ball((math.sin(a) * 0.32, 1.04 - 0.16 * math.cos(a) ** 2, 0.06 + math.cos(a) * 0.33), 0.058, rgb("7a3a1c"), SKIN, 9, 6))
    f.arms(og, sk, right=(-0.10, 0.90, 0.56), left=(0.10, 0.90, 0.56), r=0.13, hr=0.12, mid=None)
    f.add(3, ball((-0.06, 1.02, 0.56), (0.05, 0.13, 0.08), sk, SKIN, 10, 7))
    f.add(4, ball((0.06, 1.02, 0.56), (0.05, 0.13, 0.08), sk, SKIN, 10, 7))
    f.head(sk, chin=0.8)
    h = Geo()
    for s in (-1, 1):  # happy closed eyes
        h += tube([(s * 0.29, 0.02, 0.40), (s * 0.19, 0.075, 0.455), (s * 0.09, 0.02, 0.465)], 0.026, 7, rgb("4a2418"), SKIN)
        h += ball((s * 0.29, -0.10, 0.375), (0.075, 0.05, 0.04), rgb("ff8a6a"), SKIN, 9, 5)
    h += brows(rgb("7a4a2c"), tilt=-10, r=0.036, y=0.19) + nose(rgb("d88a58"), 0.065) + mouth(0.24, -0.17, 0.44, drop=0.07)
    for i in range(6):
        h += ball(((i % 3 - 1) * 0.10, 0.415 + (i // 3) * 0.045, 0.24 - (i // 3) * 0.10), 0.026, rgb("fff0c8"), SKIN, 7, 4)
    f.h(h)
    f.spring(torus((0, 0, 0), 0.62, 0.05, 28, 6, rgb("ffe27a"), GLOW).rot(rx=62).move(0, 0.20, -0.40), (0, 0, -0.45))
    return f


def vampire():
    f = Fig()
    bk, rd = rgb("2c2838"), rgb("d8203f")
    f.legs(bk, INK).torso(rd, w=0.96, belt=INK, buckle=GOLD)
    f.add(1, plate([(-0.11, 0.18), (0.11, 0.18), (0.03, -0.26), (-0.03, -0.26)], 0.04, WHT, SKIN).move(0, 0.98, 0.29))
    f.add(1, ball((0, 1.10, 0.30), 0.065, rgb("ff2a4a"), GLASS, 12, 8))
    f.arms(bk, PALE, right=(-0.60, 1.02, 0.36), left=(0.60, 0.92, 0.36), r=0.115, hr=0.115)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            y = 1.02 if s < 0 else 0.92
            f.add(3 if s < 0 else 4, cone((s * 0.60 + k * 0.06, y + 0.06, 0.42), (s * 0.62 + k * 0.10, y + 0.16, 0.54), 0.034, 6, PALE, SKIN))
    f.head(PALE, chin=0.9)
    h = eyes(iris=rgb("ff2030"), r=0.11, lid=rgb("b8b4d8"), tilt=8) + brows(INK, tilt=24, r=0.036, y=0.20) + nose(rgb("ccd0f0"), 0.05)
    h += mouth(0.26, -0.20, 0.435, c=rgb("7a1030"), drop=0.045)
    for s in (-1, 1):
        h += cone((s * 0.075, -0.235, 0.445), (s * 0.072, -0.335, 0.450), 0.028, 6, WHT, SKIN)
        h += leaf_ear(0.26, 0.085, 0.05, PALE).rot(rz=-s * 58).move(s * 0.46, 0.04, 0.0)
    h += hair_cap(INK, 0.53, 34)
    h += plate([(-0.20, 0.10), (0.20, 0.10), (0, -0.16)], 0.05, INK, SKIN).rot(rx=-30).move(0, 0.34, 0.42)
    for s in (-1, 1):
        h += lock([(s * 0.10, 0.44, 0.30), (s * 0.30, 0.46, 0.02), (s * 0.36, 0.34, -0.36)], 0.14, rgb("3c3850"))
    f.h(h)
    f.cape(bk, rd, 0.52, 0.78, 1.5)
    # a tall collar
    c = Geo()
    for q, col, off in ((0, bk, 0.0), (1, rd, -0.03)):
        rr = [[V(math.sin(a) * (0.36 + 0.30 * t + off), 1.06 + 0.50 * t * (0.65 + 0.35 * abs(math.sin(a * 0.9))), -math.cos(a) * (0.34 + 0.22 * t + off) + 0.02) for a in np.linspace(-1.9, 1.9, 15)] for t in (0, 0.5, 1)]
        c += loft(rr, col, SKIN, closed=False, flip=q == 0)
    f.add(1, c)
    return f


def golem():
    f = Fig()
    st, dk, ms, gl = rgb("b0a48e"), rgb("857a68"), rgb("6fbf4a"), rgb("ffb02a")
    rnd = np.random.default_rng(5)

    def rock(c, s, col=st, seed=0):
        g = rbox((0, 0, 0), s, min(s) * 0.30, col, SKIN)
        r = np.random.default_rng(seed)
        q = {}
        for i, v in enumerate(g.v):
            k = tuple(np.sign([round(v.x, 3), round(v.y, 3), round(v.z, 3)]))
            q.setdefault(k, r.uniform(-0.09, 0.09, 3) * np.array(s))
            g.v[i] = v + Vector(q[k])
        return g.rot(*r.uniform(-7, 7, 3)).move(*c)
    for s in (-1, 1):
        f.add(1, rock((s * 0.26, 0.47, 0.03), (0.32, 0.30, 0.40), dk, 3 + s))
    f.add(1, rock((0, 0.88, -0.02), (1.02, 0.66, 0.66), st, 11))
    f.add(1, ball((0, 0.90, 0.33), (0.15, 0.17, 0.08), gl, GLOW, 12, 7) + torus((0, 0, 0), 0.19, 0.05, 14, 6, dk, SKIN).rot(rx=90).move(0, 0.90, 0.33))
    for s in (-1, 1):
        p = 3 if s < 0 else 4
        f.add(p, rock((s * 0.64, 1.06, 0.02), (0.44, 0.42, 0.44), dk, 21 + s) + rock((s * 0.76, 0.72, 0.18), (0.36, 0.42, 0.38), st, 31 + s) + rock((s * 0.74, 0.50, 0.32), (0.42, 0.34, 0.44), dk, 41 + s))
        f.add(p, ball((s * 0.64, 1.26, 0.0), (0.21, 0.07, 0.20), ms, SKIN, 12, 6))
        f.add(p, rbox((s * 0.80, 0.76, 0.375), (0.05, 0.22, 0.03), 0.01, gl, GLOW))
    h = rock((0, -0.02, 0), (0.90, 0.68, 0.74), st, 51) + rock((0, 0.20, 0.36), (0.84, 0.17, 0.22), dk, 61) + rock((0, -0.30, 0.18), (0.72, 0.22, 0.52), dk, 71)
    for s in (-1, 1):
        h += glow_eye(s * 0.20, 0.04, 0.395, 0.092, gl, 0.85)
        h += rbox((s * 0.42, -0.10, 0.28), (0.035, 0.24, 0.05), 0.01, gl, GLOW).rot(rz=s * 18, pivot=(s * 0.42, -0.1, 0.28))
    h += ellipsoid((0, 0.30, -0.02), (0.44, 0.14, 0.37), 18, 5, ms, SKIN, 0, 90)
    f.h(h)
    sp = tube([(0.08, 0.40, 0), (0.12, 0.62, 0.02)], 0.026, 6, rgb("4a9a34"), SKIN)
    for a in (-50, 40):
        sp += ellipsoid((0, 0.13, 0), (0.065, 0.13, 0.022), 9, 6, rgb("8fe05a"), SKIN).rot(rz=a).move(0.12, 0.58, 0.02)
    f.spring(sp, (0.08, 0.4, 0))
    return f


def wraith():
    f = Fig()
    vi, dk, gl = rgb("8f6ae8"), rgb("4a3494"), rgb("d8b8ff")
    # a tail of mist instead of legs
    f.add(1, lathe([(0.0, TOP + 0.02), (0.10, TOP + 0.03), (0.22, 0.46), (0.36, 0.66), (0.42, 0.86), (0.36, 1.04), (0.20, 1.16), (0.0, 1.19)], 18, vi, SKIN, 1.05, 0.9))
    for i in range(7):
        a = math.radians(i * 51)
        f.add(6, lock([(math.sin(a) * 0.34, 0.72, math.cos(a) * 0.30), (math.sin(a) * 0.46, 0.54, math.cos(a) * 0.42), (math.sin(a + 0.5) * 0.54, 0.38, math.cos(a + 0.5) * 0.50)], 0.13, dk if i % 2 else vi))
    f.arms(dk, gl, right=(-0.60, 1.00, 0.44), left=(0.60, 1.00, 0.44), r=0.13, hr=0.10)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            f.add(3 if s < 0 else 4, lock([(s * 0.60 + k * 0.05, 1.00, 0.50), (s * 0.62 + k * 0.09, 1.02, 0.64), (s * 0.60 + k * 0.10, 0.94, 0.74)], 0.042, gl))
    f.h(hood(vi, rgb("1c1038"), 0.58, 0.60, 0.42))
    h = ball((0, 0, 0.0), (0.46, 0.46, 0.40), rgb("1c1038"), SKIN, 18, 11)
    for s in (-1, 1):
        h += glow_eye(s * 0.17, 0.04, 0.39, 0.105, rgb("e8c8ff"), 1.15, tilt=18)
    h += ball((0, -0.20, 0.37), (0.085, 0.11, 0.05), rgb("b48aff"), GLOW, 10, 7)
    f.h(h)
    ch = Geo()
    for i in range(5):
        ch += torus((0, 0, 0), 0.058, 0.022, 10, 5, STEEL, METAL).rot(rx=90, ry=90 * (i % 2)).move(-0.46, 0.92 - i * 0.095, 0.28)
    f.add(1, ch)
    return f


def archer():
    f = Fig()
    gr, dk = rgb("4fb83a"), rgb("2f7a2c")
    f.legs(rgb("8a6a48"), LEATHER).torso(gr, w=0.98, belt=LEATHER)
    f.add(1, tube([(-0.33, 1.08, 0.10), (0.02, 0.88, 0.335), (0.34, 0.70, 0.22)], 0.045, 8, LEATHER, SKIN))
    f.add(1, tube([(0.18, 0.72, -0.36), (-0.16, 1.22, -0.36)], 0.13, 10, LEATHER, SKIN))
    for k in (-1, 0, 1):
        f.add(1, tube([(-0.14 + k * 0.05, 1.18, -0.36 + k * 0.03), (-0.26 + k * 0.05, 1.40, -0.36 + k * 0.03)], 0.018, 5, WOOD, SKIN) + ball((-0.27 + k * 0.05, 1.42, -0.36 + k * 0.03), (0.05, 0.08, 0.03), rgb("ff5a4a"), SKIN, 8, 5))
    f.arms(dk, SKN, right=(-0.40, 0.96, 0.46), left=(0.62, 0.96, 0.44), r=0.11, hr=0.115)
    b = Geo()
    pts = [(-0.14 * math.sin(t * math.pi) ** 1.0 * -1.6 + 0.0, (t - 0.5) * 1.35, 0) for t in np.linspace(0, 1, 11)]
    b += tube([(p[0], p[1], 0) for p in pts], [0.018, 0.034, 0.044, 0.048, 0.05, 0.055, 0.05, 0.048, 0.044, 0.034, 0.018], 8, rgb("c8803a"), SKIN)
    b += tube([(0, -0.67, 0), (0, 0.67, 0)], 0.010, 4, WHT, SKIN)
    b += tube([(-0.34, 0, 0), (0.36, 0, 0)], 0.018, 5, WOOD, SKIN) + cone((0.34, 0, 0), (0.50, 0, 0), 0.055, 6, STEEL, METAL)
    f.add(4, b.rot(ry=-28, rx=-24, rz=4).move(0.60, 0.97, 0.52))
    f.head(SKN)
    h = eyes(iris=rgb("3f8f2a"), r=0.115) + brows(rgb("b8702a"), tilt=10) + nose(SKN2) + mouth(0.20, drop=0.04)
    for s in (-1, 1):
        h += lock([(s * 0.02, 0.40, 0.36), (s * 0.20, 0.30, 0.46), (s * 0.38, 0.10, 0.40)], 0.11, rgb("d8863a"))
    f.h(h)
    f.h(hood(gr, dk, 0.57, 0.46, 0.43))
    f.spring(lock([(0.40, 0.36, 0.10), (0.56, 0.66, -0.02), (0.60, 0.98, -0.22)], 0.075, rgb("ff5a4a")), (0.4, 0.36, 0.1))
    return f


def thief():
    f = Fig()
    bk, yl = rgb("3a3a50"), rgb("ffd23a")
    f.legs(bk, INK).torso(WHT, w=0.98, belt=INK)
    for y in (0.62, 0.88, 1.02):
        r = 0.392 if y < 0.9 else 0.352
        f.add(1, lathe([(r - 0.02, y - 0.05), (r, y - 0.045), (r, y + 0.03), (r - 0.03, y + 0.035)], 20, bk, SKIN, 0.98, 0.82))
    f.arms(WHT, bk, right=(-0.44, 1.02, 0.34), left=(0.58, 0.80, 0.34), r=0.115)
    for s, h_ in ((-1, (-0.44, 1.02, 0.34)), (1, (0.58, 0.80, 0.34))):
        sh = V(s * 0.36, 1.03, 0.02)
        for t in (0.35, 0.72):
            q = sh.lerp(V(*h_), t) + V(s * 0.05, -0.03, -0.02)
            f.add(3 if s < 0 else 4, ball(q, 0.128, bk, SKIN, 10, 5).scale(1, 0.55, 1, pivot=tuple(q)))
    bag = ball((0, 0, 0), (0.40, 0.38, 0.34), rgb("b88a54"), SKIN, 18, 11)
    bag += torus((0, 0.33, 0), 0.11, 0.045, 12, 6, rgb("6a4424"), SKIN) + cone((0, 0.32, 0), (0, 0.32, 0.01), 0.1, 8, rgb("b88a54"), SKIN)
    bag += lathe([(0.09, 0.32), (0.18, 0.46), (0.12, 0.46), (0.0, 0.40)], 12, rgb("c89a64"), SKIN)
    bag += lathe([(0.0, -0.03), (0.15, -0.03), (0.15, 0.03), (0.0, 0.03)], 14, yl, METAL).rot(rx=90).move(0, 0, 0.34)
    f.add(3, bag.rot(rx=-10, rz=20).move(-0.42, 1.06, -0.42))
    f.add(3, tube([(-0.44, 1.05, 0.36), (-0.44, 1.26, 0.10), (-0.52, 1.36, -0.28)], 0.05, 7, rgb("b88a54"), SKIN))
    for x, y in ((0.0, 0), (0.09, 0.05), (-0.03, 0.10)):
        f.add(4, lathe([(0.0, -0.022), (0.10, -0.022), (0.10, 0.022), (0.0, 0.022)], 12, yl, METAL).rot(rx=60, rz=20).move(0.60 + x, 0.93 + y, 0.40))
    f.head(SKN)
    h = ball((0, 0.03, 0.02), (0.515, 0.175, 0.47), INK, SKIN, 24, 9, 2.15)
    h += eyes(iris=rgb("c88a1a"), r=0.115, z=0.435) + brows(INK, tilt=14, y=0.23) + nose(SKN2, 0.07) + mouth(0.24, -0.20, 0.44, drop=0.05)
    h += ellipsoid((0, 0.10, -0.03), (0.54, 0.50, 0.52), 22, 8, bk, SKIN, 14, 90) + torus((0, 0.23, -0.03), 0.505, 0.075, 24, 7, rgb("54546e"), SKIN, 1.0, 0.98)
    for s in (-1, 1):
        h += lock([(s * 0.45, -0.02, -0.18), (s * 0.60, 0.02, -0.42), (s * 0.52, -0.16, -0.62)], 0.07, INK)
    f.h(h)
    f.spring(ball((0, 0.64, -0.04), 0.12, WHT, SKIN, 12, 8), (0, 0.56, 0))
    return f


LIST = [("paladin", paladin), ("berserker", berserker), ("tank", tank), ("reaper", reaper), ("ice_mage", ice_mage), ("bomber", bomber), ("monk", monk), ("vampire", vampire),
        ("golem", golem), ("wraith", wraith), ("archer", archer), ("thief", thief)]

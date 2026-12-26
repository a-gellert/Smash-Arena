"""Training yard, forest, crypt, dragon's lair, frozen lake, pirate ship."""
from arena_kit import *  # noqa: F403
import props as PR
import props_jungle as PJ
import props_mine as PM
import props_snow as PS

BLUE_, RED_ = rgb("3f8cff"), rgb("ff4a5c")
WOOD1, WOOD2, STONE1 = rgb("c98a4c"), rgb("8a5a32"), rgb("cfc4ae")


def ends(a, i, mid, near=BLUE_, far=RED_, z=5.0):
    """The trim of a wall: blue at the player, red at the enemy, `mid` between them."""
    e = a.edges[i]
    m = (e["a"][1] + e["b"][1]) / 2
    return near if m > z else far if m < -z else mid


def lean(g, amount, seed=0, scale=1.0):
    o = Vector((seed * 3.1, seed * 1.3, 0))
    g.v = [v + Vector((mnoise.noise(v * scale + o), mnoise.noise(v * scale + o + Vector((9, 0, 0))), mnoise.noise(v * scale + o + Vector((0, 9, 0))))) * amount for v in g.v]
    return g


def stone_block(w, h, d, c, seed=0, b=0.07):
    g = rbox((0, h / 2, 0), (w, h, d), b, c, SKIN)
    return lean(g, 0.05, seed, 2.0)


def tree(s=1.0, seed=1, c=(rgb("2f8f3c"), rgb("9be04b")), trunk=WOOD2):
    rnd = random.Random(seed)
    g = tube([(0, 0, 0), (0.05, 0.8, 0.02), (0, 1.5, 0)], [0.26, 0.17, 0.14], 7, trunk, SKIN)
    balls = [(0, 2.2, 0, 0.95)] + [(math.sin(i * 1.26 + seed) * 0.62, 1.9 + rnd.uniform(-0.15, 0.35), math.cos(i * 1.26 + seed) * 0.62, rnd.uniform(0.5, 0.68)) for i in range(5)] + [(0.1, 2.85, 0.05, 0.6)]
    b = Geo()
    for x, y, z, r in balls:
        b += ellipsoid((x, y, z), (r, r * 0.9, r), 12, 8, c[1], SKIN)
    PR.grad(b, 1.3, c[0], 3.2, c[1])
    return (g + b).scale(s)


def flag(c, h=2.6, s=1):
    g = tube([(0, 0, 0), (0, h, 0)], 0.06, 7, WOOD2, SKIN) + ellipsoid((0, h + 0.05, 0), (0.11, 0.11, 0.11), 8, 6, rgb("ffd23a"), METAL)
    f = []
    for i in range(6):
        t = i / 5
        f.append([V(s * (0.05 + t * 1.15), h - 0.10 - t * 0.12, 0.12 * math.sin(t * 5)), V(s * (0.05 + t * 1.15), h - 0.92 + t * 0.10, 0.12 * math.sin(t * 5 + 0.4))])
    for fl in (False, True):
        g += loft(f, c, SKIN, closed=False, flip=fl)
    return g


def training(d):
    a = Arena("training", d)
    c1, c2, c3 = rgb("ecc98e"), rgb("ddb274"), rgb("c99a5e")
    a.floor += flat(a.out(0.5), -0.10, rgb("8a6236"))
    a.floor += pave(a.out(0.3), grid(1.5, 1.5), lambda r, x, z: tuple(v * r.uniform(0.94, 1.03) for v in (c1 if (round(x / 1.5) + round(z / 1.5)) % 2 else c2)), 0.07, 0, 0.2, SKIN, 0.06, 0.012)
    for r0, r1, n, y, c in ((2.35, 2.95, 20, 0.035, rgb("b8763e")), (2.05, 2.35, 24, 0.05, rgb("f6e2b4"))):
        a.floor += pave(a.poly, rings([r0, r1], [n]), c, 0.05, y, 0.2, SKIN, 0.04)
    for s, c in ((1, BLUE_), (-1, RED_)):
        a.floor += pave(a.poly, [[(-4.6, s * 8.7), (4.6, s * 8.7), (4.6, s * 8.45), (-4.6, s * 8.45)]], c, 0.02, 0.04, 0.1, SKIN, 0.03)
        a.floor += pave(a.poly, [[(x - 0.35, s * 4.4), (x + 0.35, s * 4.4), (x + 0.35, s * 4.55), (x - 0.35, s * 4.55)] for x in np.arange(-5.2, 5.3, 1.04)], c, 0.02, 0.035, 0.1, SKIN, 0.02)
    # a wall of beams on stones
    a.solid += a.sweep([(0.0, 0), (0.0, 0.42), (0.06, 0.50), (0.62, 0.50), (0.68, 0.42), (0.68, -0.1)], rgb("d8c6a4"))
    for i, e in enumerate(a.edges):
        m = V((e["a"][0] + e["b"][0]) / 2 + e["n"][0] * 0.33, 0.66, (e["a"][1] + e["b"][1]) / 2 + e["n"][1] * 0.33)
        L = e["l"] + 0.25
        yaw = math.degrees(math.atan2(e["t"][0], e["t"][1]))
        for k, y in enumerate((0.64,)):
            a.solid += tube([(0, 0, -L / 2), (0, 0, L / 2)], 0.22, 10, ends(a, i, WOOD1), SKIN).rot(ry=yaw).move(m.x, y, m.z)
    for (x, z), (mx, mz) in zip(a.poly, a.miter):
        q = lathe([(0.0, -0.1), (0.34, -0.1), (0.34, 0.95), (0.40, 1.0), (0.40, 1.12), (0.0, 1.3)], 10, WOOD2, SKIN) + torus((0, 0.62, 0), 0.35, 0.06, 12, 5, rgb("f2dcae"), SKIN)
        a.solid += q.move(x + mx * 0.34, 0, z + mz * 0.34)
    a.floor += a.ground(rgb("7ec84a"), -0.04, d=0.5)
    rnd = random.Random(4)
    for x, z in a.scatter(520, 0.8, 9, 3, 0.42):
        s = rnd.uniform(0.15, 0.4)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.05, s * 0.8), 9, 4, rgb(rnd.choice(("6fbb40", "8fd656", "9be060", "74c244"))), SKIN), x, z, rnd.uniform(0, 180), y=-0.04)
    for x, z in a.scatter(90, 0.9, 8, 5, 0.9):
        a.floor += put(PR.tuft(0.5, rnd.randint(1, 9)), x, z, rnd.uniform(0, 360), y=-0.05)
        if rnd.random() < 0.4:
            a.floor += put(PR.flower_head((0, 0.18, 0), 0.14, rgb(rnd.choice(("ffffff", "ffe04a", "ff8ac0")))), x + 0.3, z)
    # targets, dummies, tents, flags, trees
    def target():
        g = lathe([(0.0, -0.10), (0.75, -0.10), (0.78, 0.0), (0.75, 0.10), (0.0, 0.11)], 20, rgb("f4e2ba"), SKIN)
        g.f = [(i, (rgb("ff4a5c") if int(math.hypot(g.fc(i).x, g.fc(i).z) * 4) % 2 else rgb("fff6e0")) if g.fc(i).y > 0.05 else c, k) for i, c, k in g.f]
        for r, c in ((0.60, rgb("ff4a5c")), (0.40, rgb("fff6e0")), (0.20, rgb("ff4a5c"))):
            g += lathe([(0.0, 0.11), (r, 0.11), (r, 0.125 + (0.6 - r) * 0.05), (0.0, 0.13 + (0.6 - r) * 0.05)], 18, c, SKIN)
        g = g.rot(rx=62).move(0, 1.0, 0)
        for s in (-1, 1):
            g += tube([(s * 0.55, 0, 0.35), (s * 0.2, 1.5, -0.12)], 0.06, 6, WOOD2, SKIN)
        return g + tube([(0, 0, -0.8), (0, 1.4, -0.15)], 0.06, 6, WOOD2, SKIN)

    def dummy():
        g = tube([(0, 0, 0), (0, 1.0, 0)], 0.09, 7, WOOD2, SKIN) + tube([(-0.72, 1.05, 0), (0.72, 1.05, 0)], 0.08, 7, WOOD2, SKIN)
        g += ellipsoid((0, 0.98, 0), (0.42, 0.50, 0.34), 14, 9, rgb("e8c070"), SKIN) + ellipsoid((0, 1.68, 0), (0.31, 0.31, 0.30), 14, 9, rgb("f4dca0"), SKIN)
        for y in (0.78, 1.12):
            g += torus((0, y, 0), 0.40, 0.045, 14, 5, rgb("a8703a"), SKIN, 1, 0.82)
        for s in (-1, 1):
            g += tube([(s * 0.18, 1.80, 0.25), (s * 0.06, 1.68, 0.29)], 0.022, 5, rgb("4a2c18"), SKIN) + tube([(s * 0.06, 1.80, 0.28), (s * 0.18, 1.68, 0.26)], 0.022, 5, rgb("4a2c18"), SKIN)
        return g

    def tent(c):
        g = Geo()
        p = [(-1.3, 0), (0, 1.9), (1.3, 0)]
        for z0, z1, col in ((-1.4, -0.5, c), (-0.5, 0.5, rgb("fff4e0")), (0.5, 1.4, c)):
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                q = Geo()
                q.v = [V(x0, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x0, y0, z1)]
                q.f = [((0, 3, 2, 1), col, SKIN)]
                g += q
        q = Geo()
        q.v = [V(-1.3, 0, 1.38), V(1.3, 0, 1.38), V(0, 1.9, 1.38), V(-0.45, 0, 1.40), V(0.45, 0, 1.40), V(0, 1.3, 1.40)]
        q.f = [((0, 1, 2), rgb("ffe8c0"), SKIN), ((3, 4, 5), rgb("6a4a30"), SKIN)]
        return g + q + tube([(0, 1.9, 1.5), (0, 1.9, -1.5)], 0.05, 6, WOOD2, SKIN)
    for x, z, y in ((-8.0, -3.0, 40), (8.2, 1.5, -40), (-7.9, 5.6, 50)):
        a.solid += put(target(), x, z, y, 1.1)
    for x, z, y in ((8.0, -4.4, -30), (-8.0, 1.2, 40), (8.0, 6.4, -30)):
        a.solid += put(dummy(), x, z, y, 1.15)
    a.solid += put(tent(rgb("ff6a5a")), -7.6, -11.2, 28, 1.25) + put(tent(rgb("4a9aff")), 7.4, -11.8, -24, 1.3) + put(tent(rgb("ffc83a")), -7.6, 11.6, 150, 1.2)
    for x, z, c, s in ((-6.9, -8.0, RED_, -1), (6.9, -8.0, RED_, 1), (-6.9, 8.2, BLUE_, -1), (6.9, 8.2, BLUE_, 1)):
        a.solid += put(flag(c, 2.4, s), x, z)
    for i, (x, z) in enumerate(((-3.2, -12.4), (0.4, -13.2), (3.4, -12.2), (-9.9, -7.4), (9.9, -8.2), (-10.1, 8.4), (10.0, 10.0), (3.4, 13.4), (-2.0, 13.8), (-10.2, -15), (10.2, -15.5), (-5, -16.4), (4.8, -16.2), (10.4, 3.8), (-10.6, 3.2), (9.8, -2.0), (0, 16.8), (7.6, 14.6), (-8.4, 16))):
        a.solid += put(tree(1.15, i + 1), x, z, i * 50)
    for x, z, s in ((6.9, -1.4, 0.9), (-7.0, -5.6, 0.8), (7.4, 11.0, 1.0)):
        a.solid += put(PR.crate(1.0), x, z, 20, s) + put(PR.barrel(rgb("c98a4c")), x + 1.0, z + 0.5, 0, 0.75)
    a.bump = 0.35
    return a


def mushroom_cap(r, h, c, spots=True, stem=rgb("fff0d8")):
    g = lathe([(0.0, 0.0), (r * 0.44, 0.0), (r * 0.36, h * 0.35), (r * 0.40, h * 0.62)], 12, stem, SKIN)
    g += lathe([(0.0, h * 0.50), (r * 0.7, h * 0.52), (r, h * 0.58), (r * 1.02, h * 0.68), (r * 0.86, h * 0.88), (r * 0.5, h * 1.02), (0.0, h * 1.07)], 18, c, SKIN)
    if spots:
        for i in range(6):
            t = i * 1.05
            g += ellipsoid((math.sin(t) * r * 0.66, h * 0.93, math.cos(t) * r * 0.66), (r * 0.17, r * 0.06, r * 0.17), 9, 5, rgb("fff8ee"), SKIN)
        g += ellipsoid((0, h * 1.06, 0), (r * 0.22, r * 0.06, r * 0.22), 10, 5, rgb("fff8ee"), SKIN)
    return g


def forest(d):
    a = Arena("forest", d)
    a.floor += flat(a.out(1.0), -0.02, rgb("86c94c"))
    rnd = random.Random(2)
    greens = ("7cc146", "93d556", "a3e062", "72b640", "8bcd50")
    for _ in range(900):
        x, z, s = rnd.uniform(-6.6, 6.6), rnd.uniform(-9.6, 9.6), rnd.uniform(0.18, 0.55)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.035, s * 0.8), 9, 4, rgb(rnd.choice(greens)), SKIN), x, z, rnd.uniform(0, 180))
    # a path of flat stones round the spring
    a.floor += pave(a.poly, rings([2.3, 3.3], [13]), lambda r, x, z: tuple(v * r.uniform(0.88, 1.06) for v in rgb("c9c2ae")), 0.22, 0.05, 0.2, SKIN, 0.09, 0.02)
    for i in range(7):
        for s in (-1, 1):
            a.floor += slab([(math.sin(k) * rnd.uniform(0.42, 0.58) + rnd.uniform(-0.3, 0.3) * 0 + s * 0.25 * math.sin(i * 1.4), math.cos(k) * rnd.uniform(0.32, 0.46) + s * (3.75 + i * 0.86)) for k in np.linspace(0, 2 * math.pi, 9)[:-1]], -0.1, 0.045, tuple(v * rnd.uniform(0.9, 1.05) for v in rgb("cfc8b4")), SKIN, 0.08)
    # the spring
    a.floor += lathe([(0.0, 0.03), (1.95, 0.03)], 32, rgb("3fc4e8"), GLASS) + lathe([(0.0, 0.035), (1.2, 0.035)], 26, rgb("7fe8f4"), GLASS)
    for i in range(17):
        t = 2 * math.pi * i / 17
        a.floor += put(lean(ellipsoid((0, 0.05, 0), (0.33, 0.14, 0.26), 9, 6, tuple(v * rnd.uniform(0.85, 1.05) for v in rgb("b8b4a6")), SKIN), 0.05, i, 3), math.sin(t) * 2.05, math.cos(t) * 2.05, math.degrees(t) + 90)
    for x, z in ((1.0, 0.7), (-0.9, -0.8), (-0.5, 1.2)):
        a.floor += put(lathe([(0.0, 0.05), (0.36, 0.05), (0.38, 0.07), (0.0, 0.08)], 12, rgb("4fae44"), SKIN), x, z) + (put(PR.flower_head((0, 0.13, 0), 0.15, rgb("ff9ad0")), x, z) if x > 0 else Geo())
    for t in a.zones("mud"):
        for k in range(70):
            r, q = t["r"] * math.sqrt(rnd.random()) * 0.98, rnd.uniform(0, 6.28)
            a.floor += put(PR.tuft(0.55, rnd.randint(1, 9), (rgb("2f7f34"), rgb("6fc24a")), 6), t["x"] + math.sin(q) * r, -t["y"] + math.cos(q) * r, rnd.uniform(0, 360))
    for _ in range(80):
        x, z = rnd.uniform(-5.6, 5.6), rnd.uniform(-8.8, 8.8)
        if math.hypot(x, z) > 3.5:
            a.floor += put(PR.flower_head((0, 0.05, 0), 0.10, rgb(rnd.choice(("ffffff", "ffe04a", "ff8ac0", "b48aff")))), x, z)
    # walls: roots and mossy boulders
    a.solid += a.sweep([(0.0, 0), (0.05, 0.36), (0.30, 0.52), (0.70, 0.42), (0.9, -0.1)], lambda i, e: ends(a, i, rgb("6a9a44"), rgb("5a8ae0"), rgb("e06a6a"), 6.8))
    for k, (x, z, yaw, i, t) in enumerate(a.along(1.25, 0.42)):
        c = rgb("a9a596") if k % 3 else rgb("8f8a7c")
        q = lean(ellipsoid((0, 0.32, 0), (0.62 + 0.12 * math.sin(k * 2.2), 0.50 + 0.12 * math.sin(k * 1.7), 0.42), 11, 7, c, SKIN), 0.12, k, 1.6)
        PR.grad(q, 0.25, c, 0.75, rgb("8fce58"))
        a.solid += put(q, x, z, yaw)
        if k % 5 == 2:
            a.solid += put(mushroom_cap(0.30, 0.62, rgb("ff5a4a") if k % 2 else rgb("ffb03a")), x + math.sin(math.radians(yaw)) * 0.55, z + math.cos(math.radians(yaw)) * 0.55)
    a.floor += a.ground(rgb("5fa63c"), -0.05, d=0.9)
    for x, z in a.scatter(700, 1.0, 10, 5, 0.40):
        s = rnd.uniform(0.2, 0.5)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.05, s * 0.8), 9, 4, rgb(rnd.choice(("4f9636", "6bb244", "5da63e", "7cc04c"))), SKIN), x, z, rnd.uniform(0, 180), y=-0.04)
    for i, (x, z) in enumerate(a.scatter(34, 1.5, 12, 8, 2.1)):
        if z > 9.5 and abs(x) < 6:
            continue
        a.solid += put(tree(rnd.uniform(1.15, 1.6), i + 3, ((rgb("1f7a3c"), rgb("7fd04a")), (rgb("2a8f4a"), rgb("a8e85a")), (rgb("c86a2a"), rgb("ffc24a")))[i % 7 // 3]), x, z, i * 40)
    for i, (x, z) in enumerate(a.scatter(26, 1.0, 6, 21, 1.5)):
        a.solid += put(PR.bush(0.62, i + 1, res=0.9), x, z, i * 70) if i % 2 else put(mushroom_cap(rnd.uniform(0.35, 0.8), rnd.uniform(0.7, 1.5), rgb(("ff5a4a", "ffb03a", "b06aff")[i % 3])), x, z)
    a.sun_color, a.power = (1.0, 0.95, 0.72), 3.5
    a.grain = 0.14
    return a


def coffin(open_=False):
    p = [(-0.34, -1.0), (0.34, -1.0), (0.56, -0.45), (0.36, 1.05), (-0.36, 1.05), (-0.56, -0.45)]
    g = slab(p, 0, 0.55, rgb("6a4a5e"), SKIN, 0.05)
    g += slab([(x * 1.08, z * 1.05) for x, z in p], 0.55, 0.70, rgb("8a647a"), SKIN, 0.06)
    return g + rbox((0, 0.72, -0.12), (0.10, 0.05, 1.0), 0.02, rgb("ffd23a"), METAL) + rbox((0, 0.72, -0.35), (0.46, 0.05, 0.10), 0.02, rgb("ffd23a"), METAL)


def tomb(seed=0, c=rgb("8a90b4")):
    if seed % 3 == 0:
        g = rbox((0, 0.55, 0), (0.24, 1.1, 0.20), 0.05, c, SKIN) + rbox((0, 0.76, 0), (0.78, 0.22, 0.20), 0.05, c, SKIN)
    else:
        p = [(-0.40, 0.0), (0.40, 0.0)] + [(0.40 * math.cos(t), 0.72 + 0.36 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
        g = loft([[V(x, y, -0.13) for x, y in p], [V(x, y, 0.13) for x, y in p]], c, SKIN, cap0=True, cap1=True).oriented()
        g += rbox((0, 0.70, 0.14), (0.38, 0.06, 0.03), 0.01, rgb("565c80"), SKIN) + rbox((0, 0.54, 0.14), (0.28, 0.06, 0.03), 0.01, rgb("565c80"), SKIN)
    return (g + rbox((0, 0.06, 0), (1.0, 0.14, 0.46), 0.04, tuple(v * 0.85 for v in c), SKIN)).rot(rz=(seed * 37 % 13) - 6)


def candle(h=0.4, r=0.07):
    return lathe([(0.0, 0), (r, 0), (r * 0.9, h), (0.0, h)], 8, rgb("fff0d0"), SKIN) + ellipsoid((0, h + 0.10, 0), (0.045, 0.10, 0.045), 7, 6, rgb("8affc8"), GLOW)


def dead_tree(seed=1, s=1.0):
    rnd = random.Random(seed)
    c = rgb("4a4058")
    g = tube([(0, 0, 0), (0.1, 0.9, 0.05), (-0.05, 1.8, 0)], [0.24, 0.17, 0.11], 7, c, SKIN)
    for i in range(6):
        t = i * 1.05 + rnd.random()
        y = 0.9 + i * 0.17
        L = rnd.uniform(0.6, 1.0)
        g += tube([(0, y, 0), (math.sin(t) * L * 0.6, y + 0.45, math.cos(t) * L * 0.6), (math.sin(t + 0.4) * L, y + 1.0, math.cos(t + 0.4) * L)], [0.09, 0.06, 0.012], 6, c, SKIN)
    return g.scale(s)


def crypt(d):
    a = Arena("crypt", d)
    st = [rgb("7480b8"), rgb("6672a8"), rgb("8490c8"), rgb("5c689c")]
    a.floor += flat(a.out(0.4), -0.12, rgb("232848"))
    a.floor += pave(a.out(0.3), cobbles(1.15, 3, 7, 10, 0.7), lambda r, x, z: tuple(v * r.uniform(0.92, 1.06) for v in r.choice(st)), 0.08, 0, 0.2, SKIN, 0.07, 0.02)
    a.floor += pave(a.poly, rings([1.0, 1.55, 1.8], [12, 24]), lambda r, x, z: rgb("aab4e0") if math.hypot(x, z) < 1.55 else rgb("6affc0"), 0.05, 0.05, 0.2, SKIN, 0.04)
    for t in d["things"]:
        if t["t"] == "spikes":
            x, z, w, h = t["x"], -t["y"], t["w"], t["h"]
            a.floor += slab([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)], -0.1, 0.04, rgb("4a5074"), METAL, 0.07)
            for i in range(4):
                for j in range(4):
                    a.floor += put(lathe([(0.0, 0.045), (0.17, 0.045)], 12, rgb("0c0e1c")), x + (i - 1.5) * w / 4.5, z + (j - 1.5) * h / 4.5)
            for s in (-1, 1):
                a.floor += slab([(x - w / 2, z + s * h / 2 - 0.05), (x + w / 2, z + s * h / 2 - 0.05), (x + w / 2, z + s * h / 2 + 0.05), (x - w / 2, z + s * h / 2 + 0.05)], 0, 0.07, rgb("ff8a4a"), SKIN, 0.02)
    for s, c in ((1, rgb("4a9aff")), (-1, rgb("ff5a6a"))):
        a.floor += pave(a.poly, [[(x - 0.4, s * 8.75), (x + 0.4, s * 8.75), (x + 0.4, s * 8.5), (x - 0.4, s * 8.5)] for x in np.arange(-3.6, 3.7, 0.9)], c, 0.03, 0.04, 0.1, SKIN, 0.03)
    # walls of big stones with a trim
    a.solid += a.sweep([(0.0, 0), (0.0, 0.62), (0.08, 0.70), (0.72, 0.70), (0.80, 0.6), (0.80, -0.1)], lambda i, e: rgb("6a74a6"), skip=("gap",))
    for k, (x, z, yaw, i, t) in enumerate(a.along(1.15, 0.40, skip=("gap", "spikes"))):
        a.solid += put(stone_block(1.02, 0.95 + 0.10 * (k % 3), 0.74, st[k % 4], k), x, z, yaw)
    for k, (x, z, yaw, i, t) in enumerate(a.along(0.62, 0.30, only=("spikes",))):
        a.solid += put(cone((0, 0, 0), (0, 0, -0.62), 0.17, 8, rgb("dfe6f6"), METAL), x, z, yaw, y=0.42) + (put(rbox((0, 0.42, 0.2), (0.60, 0.75, 0.5), 0.06, rgb("7a4a5a"), METAL), x, z, yaw))
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = stone_block(0.95, 1.35, 0.95, rgb("8d98cc"), k + 40, 0.10) + rbox((0, 1.42, 0), (1.12, 0.18, 1.12), 0.05, ends(a, k, rgb("a8b2e0")), SKIN)
        q += PM_skull(0.62).move(0, 1.52, 0) if k % 4 == 1 else candle(0.35).move(0.12, 1.5, 0.1) + candle(0.22).move(-0.18, 1.5, -0.05) if k % 2 == 0 else Geo()
        a.solid += put(q, x + mx * 0.42, z + mz * 0.42, math.degrees(math.atan2(-x, -z)) * 0)
        if k % 2 == 0 and k % 4 != 1:
            a.lamps.append((x + mx * 0.42, 2.2, z + mz * 0.42, (0.35, 1.0, 0.70), 110, 0.3))
    a.floor += a.ground(rgb("3a4258"), -0.05, d=0.8)
    rnd = random.Random(6)
    for x, z in a.scatter(560, 0.9, 10, 7, 0.42):
        s = rnd.uniform(0.2, 0.5)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.05, s * 0.8), 9, 4, rgb(rnd.choice(("33405a", "46526e", "3f5a5e", "4a5a78"))), SKIN), x, z, rnd.uniform(0, 180), y=-0.04)
    for i, (x, z) in enumerate(a.scatter(44, 1.5, 9, 11, 1.7)):
        if i % 6 == 0:
            a.solid += put(coffin(), x, z, rnd.uniform(-30, 30), 0.95)
        elif i % 6 == 3:
            a.solid += put(dead_tree(i, 1.25), x, z, i * 60)
        else:
            a.solid += put(tomb(i), x, z, rnd.uniform(-16, 16), 1.1)
            if i % 4 == 0:
                a.solid += put(candle(0.3), x + 0.5, z + 0.5)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.42, 0.50, 1.0), (0.75, 0.70, 1.0)), 0.85, 2.5, (0.80, 0.86, 1.0)
    return a


def PM_skull(s=1.0):
    from figure import skull
    return skull(s * 1.5)


def dragon(d):
    a = Arena("dragon", d)
    bs = [rgb("5a4a58"), rgb("4a3c4a"), rgb("6a5666"), rgb("54424e")]
    a.floor += flat(a.out(0.4), -0.14, rgb("ff6a1a"), GLOW)
    lava = a.zones("lava")[0]["r"]
    a.floor += pave(a.out(0.3), [c for c in cobbles(1.25, 9, 7.5, 10.5, 0.9)], lambda r, x, z: None if math.hypot(x, z) < lava - 0.2 else tuple(v * r.uniform(0.9, 1.1) for v in r.choice(bs)), 0.10, 0, 0.2, SKIN, 0.09, 0.03)
    a.floor += pave(a.poly, rings([lava, lava + 0.55], [22]), lambda r, x, z: tuple(v * r.uniform(0.85, 1.1) for v in rgb("8a6a5a")), 0.05, 0.10, 0.3, SKIN, 0.07, 0.03)
    a.floor += lathe([(0.0, -0.05), (lava, -0.05)], 32, rgb("ff7a1a"), GLOW) + lathe([(0.0, -0.03), (lava * 0.55, -0.03)], 26, rgb("ffd04a"), GLOW)
    for t in d["things"]:
        if t["t"] == "lane":  # scorched strips under the jets
            z, w = -t["y"], t["w"]
            for s in (-1, 1):
                a.floor += pave(a.poly, [[(x - 0.42, z + s * w / 2 - 0.07), (x + 0.42, z + s * w / 2 - 0.07), (x + 0.42, z + s * w / 2 + 0.07), (x - 0.42, z + s * w / 2 + 0.07)] for x in np.arange(-5.5, 5.6, 1.1)], rgb("ffa03a"), 0.02, 0.05, 0.1, SKIN, 0.02)
    a.solid += a.sweep([(0.0, 0), (0.02, 0.5), (0.2, 0.62), (0.8, 0.5), (1.0, -0.4)], rgb("4a3a48"))
    for k, (x, z, yaw, i, t) in enumerate(a.along(0.95, 0.50)):
        h = 0.95 + 0.35 * math.sin(k * 2.7) ** 2
        c = ends(a, i, rgb("6a5468"), rgb("5a6ab8"), rgb("b8505a"), 6)
        q = loft([ring(0, 0, 0, 0.55, 0.42, 6), ring(0.03, h * 0.5, 0.05, 0.42, 0.32, 6), ring(0.05, h, 0.10, 0.10, 0.08, 6)], c, SKIN, cap1=True)
        a.solid += put(lean(q, 0.10, k, 1.5), x, z, yaw)
        if k % 4 == 1:
            a.solid += put(cone((0, 0.1, 0.45), (0.1, 0.75, 0.62), 0.14, 6, rgb("ff9a3a"), GLOW), x, z, yaw)
    a.floor += a.ground(rgb("c8380f"), -0.42, GLOW, 0.9)
    rnd = random.Random(12)
    for x, z in a.scatter(560, 1.0, 12, 5, 0.56):  # crust on the lava sea
        s = rnd.uniform(0.35, 0.85)
        a.floor += put(lean(ellipsoid((0, 0, 0), (s, 0.09, s * 0.75), 9, 4, rgb(rnd.choice(("3a2a34", "4a3440", "2e222c"))), SKIN), 0.2, rnd.random() * 50, 1.2), x, z, rnd.uniform(0, 180), y=-0.36)
    for x, z in a.scatter(150, 1.0, 12, 15, 0.9):
        s = rnd.uniform(0.15, 0.4)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.05, s), 9, 4, rgb("ffc23a"), GLOW), x, z, y=-0.40)
    for i, (x, z) in enumerate(a.scatter(24, 1.8, 10, 3, 2.3)):
        if i % 3 == 0:
            a.solid += put(PM.stalagmite(rnd.uniform(2.2, 3.6), i, (rgb("33252f"), rgb("7a5a66"))), x, z, i * 50, 0.8, -0.5)
        elif i % 3 == 1:
            a.solid += put(PR.rock(rnd.uniform(0.8, 1.3), i, (rgb("33252f"), rgb("75586a"))), x, z, i * 50, 1, -0.5)
        else:
            a.solid += put(PM.cluster(rgb("ff7a2a"), i, 4, 1.7), x, z, i * 40, 1, -0.4)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.75, 0.45, 0.55), (1.0, 0.70, 0.50)), 0.80, 2.7, (1.0, 0.80, 0.62)
    for x, z in ((0, 0), (-8, -6), (8, 6), (8, -9), (-8, 9)):
        a.lamps.append((x, 1.2, z, (1.0, 0.42, 0.10), 420 if x == 0 else 500, 1.2))
    return a


def soft_pine(h, seed):
    """A round fir under thick snow."""
    g = lathe([(h * 0.055, -0.2), (h * 0.045, h * 0.25)], 8, rgb("7a5240"), SKIN)
    low, high = ((rgb("1f7f86"), rgb("46b8a4")), (rgb("2a8a78"), rgb("5cc79a")))[seed % 2]
    for i in range(3):
        r, y = h * (0.27 - 0.065 * i), h * (0.17 + 0.235 * i)
        t = lathe([(r * 0.30, y + h * 0.02), (r * 0.92, y - h * 0.035), (r, y), (r * 0.93, y + h * 0.05), (r * 0.70, y + h * 0.12)], 11, low, SKIN)
        g += PR.grad(t, y - h * 0.04, low, y + h * 0.10, high)
        c = lathe([(r * 0.90, y + h * 0.045), (r * 0.99, y + h * 0.075), (r * 0.80, y + h * 0.155), (r * 0.42, y + h * 0.265), (0.0, y + h * (0.33 if i < 2 else 0.40))], 11, rgb("ffffff"), SKIN)
        for v in c.v:  # the snow hangs in tongues
            a = math.atan2(v.z, v.x)
            k = max(0.0, 1.0 - (v.y - y) / (h * 0.16))
            v.y -= k * h * 0.035 * (1 + math.sin(a * 5 + seed + i * 2))
            f = 1 + 0.03 * math.sin(a * 5 + seed + i * 2)
            v.x, v.z = v.x * f, v.z * f
        g += PR.grad(c, y + h * 0.02, rgb("cfe0ff"), y + h * 0.16, rgb("ffffff"))
    return g


def frost(d):
    a = Arena("frost", d)
    a.floor += flat(a.out(0.6), 0.0, rgb("a8e4ff"), GLASS)
    rnd = random.Random(7)
    a.floor += pave(a.out(0.5), cobbles(2.6, 5, 7.5, 10.5, 0.95), lambda r, x, z: tuple(v * r.uniform(0.95, 1.04) for v in r.choice((rgb("9adcfb"), rgb("b4ebff"), rgb("8dd3f6")))), 0.03, 0.02, 0.1, GLASS, 0.02)
    for _ in range(46):  # scratches of skates and cracks
        x, z, t, L = rnd.uniform(-5, 5), rnd.uniform(-8, 8), rnd.uniform(0, 3.1), rnd.uniform(0.6, 2.2)
        k = rnd.uniform(-0.5, 0.5)
        a.floor += tube([(x + math.sin(t + k * q) * L * q, 0.026, z + math.cos(t + k * q) * L * q) for q in (0, 0.35, 0.7, 1)], 0.014, 4, rgb("f4fdff"), SKIN)
    for r, c in ((2.6, rgb("5aa8ff")),):
        a.floor += pave(a.poly, rings([r, r + 0.14], [40]), c, 0.0, 0.032, 0.05, SKIN, 0.01)
    a.floor += pave(a.poly, [[(-6.2, -0.09), (6.2, -0.09), (6.2, 0.09), (-6.2, 0.09)]], rgb("ff5a6a"), 0.0, 0.032, 0.05, SKIN, 0.01)
    for s, c in ((1, rgb("5aa8ff")), (-1, rgb("ff6a7a"))):
        a.floor += pave(a.poly, [[(-6.2, s * 6.1 - 0.07), (6.2, s * 6.1 - 0.07), (6.2, s * 6.1 + 0.07), (-6.2, s * 6.1 + 0.07)]], c, 0.0, 0.032, 0.05, SKIN, 0.01)
    a.solid += a.sweep([(0.0, 0), (0.0, 0.50), (0.10, 0.60), (0.36, 0.60), (0.46, 0.48), (0.46, 0)], lambda i, e: ends(a, i, rgb("ffffff"), rgb("6ab0ff"), rgb("ff7a8a"), 6))
    for k, (x, z, yaw, i, t) in enumerate(a.along(1.35, 0.95)):
        q = lean(ellipsoid((0, 0.18, 0), (0.98, 0.62 + 0.18 * math.sin(k * 2.1), 0.72), 12, 7, rgb("f6faff"), SKIN), 0.15, k, 1.1)
        PR.grad(q, -0.1, rgb("c4d6ff"), 0.6, rgb("ffffff"))
        a.solid += put(q, x, z, yaw)
        if k % 6 == 3:
            a.solid += put(PS.crystal(k, h=1.7, glow=False), x + math.sin(math.radians(yaw)) * 0.4, z + math.cos(math.radians(yaw)) * 0.4)
    a.floor += a.ground(rgb("eaf2ff"), 0.02, d=0.9)
    for x, z in a.scatter(260, 1.5, 10, 8, 0.75):
        s = rnd.uniform(0.4, 1.1)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.13, s * 0.75), 10, 5, rgb(rnd.choice(("f4f8ff", "e2ecff", "ffffff"))), SKIN), x, z, rnd.uniform(0, 180))
    for i, (x, z) in enumerate(a.scatter(30, 1.9, 11, 9, 2.0)):
        a.solid += put(soft_pine(rnd.uniform(3.2, 4.8), i), x, z, i * 33)
    for x, z, y in ((-7.6, 5.4, 40), (7.7, -3.4, -35)):
        a.solid += put(PS.snowman(2), x, z, y, 1.0)
    a.solid += put(PS.lamp(3.0), -7.4, -5.0) + put(PS.lamp(3.0), 7.5, 4.6)
    a.lamps += [(-7.4, 3.0, -5.0, (1.0, 0.75, 0.35), 260, 0.5), (7.5, 3.0, 4.6, (1.0, 0.75, 0.35), 260, 0.5)]
    a.sky, a.sky_power, a.power, a.sun_color = ((0.50, 0.66, 1.0), (0.95, 0.90, 1.0)), 0.95, 2.7, (1.0, 0.90, 0.88)
    a.bump, a.grain = 0.10, 0.05
    return a


def pirates(d):
    a = Arena("pirates", d)
    w = [rgb("c98f56"), rgb("b87d46"), rgb("d8a066"), rgb("c0854c")]
    a.floor += flat(a.out(0.1), -0.06, rgb("4a2c18"))
    a.floor += pave(a.out(0.25), planks(0.62, 4.4, 5), lambda r, x, z: tuple(v * r.uniform(0.93, 1.05) for v in r.choice(w)), 0.045, 0, 0.2, SKIN, 0.03, 0.008)
    rnd = random.Random(3)
    for i in range(-9, 10):
        for z in np.arange(-9, 9.5, 2.25):
            for s in (-0.18, 0.18):
                if not a.outside(i * 0.62 + s, z, -0.2):
                    a.floor += put(lathe([(0.0, 0.012), (0.035, 0.012)], 7, rgb("5a3a24"), METAL), i * 0.62 + s, z + (i % 2) * 0.7)
    # a compass in the middle, hatches with grating
    for k in range(8):
        L = 2.3 if k % 2 == 0 else 1.5
        t = k * 45
        for s, c in ((1, rgb("2f6fc8")), (-1, rgb("f4e2b4"))):
            q = flat([(0, 0), (s * 0.34, 0.5), (0, L)], 0.02, c if k % 4 else (rgb("e8404a") if s > 0 else rgb("f4e2b4")), SKIN)
            a.floor += q.rot(ry=t)
    a.floor += pave(a.poly, rings([2.45, 2.62], [40]), rgb("f4e2b4"), 0.0, 0.03, 0.05, SKIN, 0.01)
    for s in (-1, 1):
        a.floor += slab([(-0.95, s * 6.3 - 0.7), (0.95, s * 6.3 - 0.7), (0.95, s * 6.3 + 0.7), (-0.95, s * 6.3 + 0.7)], 0, 0.06, rgb("8a5a32"), SKIN, 0.05)
        for i in range(6):
            for j in range(4):
                a.floor += slab([(-0.75 + i * 0.26, s * 6.3 - 0.48 + j * 0.26), (-0.57 + i * 0.26, s * 6.3 - 0.48 + j * 0.26), (-0.57 + i * 0.26, s * 6.3 - 0.30 + j * 0.26), (-0.75 + i * 0.26, s * 6.3 - 0.30 + j * 0.26)], 0.05, 0.065, rgb("1c100a"), MATTE, 0.005)
    # the side of the ship and its railing
    a.solid += a.sweep([(0.0, 0), (0.0, 0.30), (0.10, 0.36), (0.50, 0.36), (0.72, 0.10), (0.50, -0.8), (0.2, -2.2)], lambda i, e: [rgb("a8683a"), rgb("ffd23a"), rgb("8a5230"), ends(a, i, rgb("8a5230"), rgb("3f7ae0"), rgb("d83a4a"), 5.5), rgb("7a4626"), rgb("5a3218")])
    for x, z, yaw, i, t in a.along(0.78, 0.26):
        a.solid += put(lathe([(0.0, 0.34), (0.10, 0.34), (0.06, 0.44), (0.105, 0.58), (0.06, 0.74), (0.09, 0.80)], 8, rgb("e8c890"), SKIN), x, z)
    a.solid += a.sweep([(0.10, 0.78), (0.08, 0.86), (0.16, 0.95), (0.38, 0.95), (0.46, 0.86), (0.44, 0.78)], lambda i, e: ends(a, i, rgb("b8763e"), rgb("4a8cf0"), rgb("f04a5a"), 5.5))
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = lathe([(0.0, -0.4), (0.24, -0.4), (0.24, 1.05), (0.31, 1.10), (0.31, 1.2), (0.0, 1.22)], 10, rgb("8a5230"), SKIN) + ellipsoid((0, 1.42, 0), (0.19, 0.24, 0.19), 10, 8, rgb("ffd86a"), GLOW) + lathe([(0.24, 1.60), (0.14, 1.70), (0.0, 1.78)], 10, rgb("3a3440"), METAL)
        a.solid += q.move(x + mx * 0.27, 0, z + mz * 0.27)
        a.lamps.append((x + mx * 0.3, 1.6, z + mz * 0.3, (1.0, 0.78, 0.40), 60, 0.3))
    # the sea
    a.floor += a.ground(rgb("1f9fd8"), -1.6, GLASS, -0.4, X=W + 6, Z=H + 6)
    for x, z in a.scatter(560, 0.2, 12, 5, 0.6, W + 3, H + 3):
        s = rnd.uniform(0.35, 1.0)
        a.floor += put(torus((0, 0, 0), s, 0.045, 14, 4, rgb(rnd.choice(("5fd0f0", "8fe8fa", "3fb8e4"))), SKIN, 1, 0.45, arc=(-70, 70)), x, z, rnd.uniform(-16, 16), y=-1.58)
    for x, z, yaw, i, t in a.along(0.8, 0.9):
        a.floor += put(ellipsoid((0, 0, 0), (0.7, 0.10, 0.34), 10, 4, rgb("eafcff"), SKIN), x + rnd.uniform(-0.15, 0.15), z, yaw, y=-1.55)
    # what floats is under the level of the deck: it is painted on the floor picture
    a.floor += put(PR.barrel(rgb("b8763e")), -7.6, -8.6, 20, 0.9, -1.8) + put(PR.crate(1.0), 8.0, 9.4, 30, 1.1, -1.9) + put(PR.crate(1.0), -8.4, 7.6, 60, 0.9, -1.9)
    for i, (x, z) in enumerate(((-9.4, -2.5), (9.6, -6.5), (9.2, 3.5), (-9.0, 13.0), (8.4, 14.6), (-8.8, -14.4), (8.8, -14.8))):
        r = rnd.uniform(1.0, 1.6)
        a.floor += put(PR.rock(r, i, (rgb("b08a5a"), rgb("f6dc9c")) if i % 3 == 0 else (rgb("6a5a5a"), rgb("c0aa94"))), x, z, i * 40, 1, -2.0)
        a.floor += put(torus((0, 0, 0), 1.75, 0.16, 22, 5, rgb("eafcff"), SKIN, 1, 0.9, flat=0.5), x, z, y=-1.58)
        if i % 3 == 0:
            a.solid += put(PR.palm(4.4, 0.9, i + 1, size=2.2), x, z, i * 90, 0.85, -1.2)
    a.sun_color = (1.0, 0.93, 0.76)
    return a


LIST = {"training": training, "forest": forest, "crypt": crypt, "dragon": dragon, "frost": frost, "pirates": pirates}

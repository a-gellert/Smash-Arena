"""Factory, sweet town, desert temple, storm peak, space station, neon pinball."""
from arena_kit import *  # noqa: F403
import props as PR
import props_candy as PC
import props_mine as PM
import props_neon as PN
from arenas_a import BLUE_, RED_, ends, lean, stone_block, flag


def factory(d):
    a = Arena("factory", d)
    st = [rgb("8b98b4"), rgb("7d8aa8"), rgb("97a4be")]
    yl, dk = rgb("ffc62a"), rgb("2c3040")
    a.floor += flat(a.out(0.4), -0.10, rgb("2a3044"))
    belts = [t for t in d["things"] if t["t"] == "belt"]

    def on_belt(x, z):
        return any(abs(x - t["x"]) < t["w"] / 2 and abs(z + t["y"]) < t["h"] / 2 for t in belts)
    a.floor += pave(a.out(0.3), grid(1.72, 1.72, off=(0.0, 0.86)), lambda r, x, z: None if on_belt(x, z) and abs(z) < 4.6 else tuple(v * r.uniform(0.94, 1.05) for v in r.choice(st)), 0.05, 0, 0.2, METAL, 0.04, 0.006)
    for i in range(-4, 5):
        for j in range(-6, 7):
            for sx in (-0.70, 0.70):
                for sz in (-0.70, 0.70):
                    x, z = i * 1.72 + sx, j * 1.72 + 0.86 + sz
                    if not a.outside(x, z, -0.2) and not on_belt(x, z):
                        a.floor += put(ellipsoid((0, 0, 0), (0.06, 0.035, 0.06), 8, 4, rgb("c8d2e6"), METAL), x, z)

    def hazard(x0, x1, z0, z1, n):
        g = slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, 0.035, yl, SKIN, 0.01)
        long_x = (x1 - x0) > (z1 - z0)
        L = (x1 - x0) if long_x else (z1 - z0)
        for i in range(n):
            u = L * i / n
            v = u + L / n / 2
            if long_x:
                q = [(x0 + u, z0), (x0 + v, z0), (x0 + v + (z1 - z0) * 0.6, z1), (x0 + u + (z1 - z0) * 0.6, z1)]
            else:
                q = [(x0, z0 + u), (x0, z0 + v), (x1, z0 + v + (x1 - x0) * 0.6), (x1, z0 + u + (x1 - x0) * 0.6)]
            q = clip(q, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
            if len(q) > 2:
                g += slab(q, 0, 0.042, dk, SKIN, 0.004)
        return g
    for t in belts:
        x, z, w, h = t["x"], -t["y"], t["w"], t["h"]
        a.floor += slab([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)], -0.1, 0.02, rgb("363c50"), SKIN, 0.02)
        for s in (-1, 1):
            a.floor += hazard(x + s * w / 2 - 0.11, x + s * w / 2 + 0.11, z - h / 2, z + h / 2, 18)
            a.floor += slab([(x - w / 2 - 0.12, z + s * h / 2 - 0.18), (x + w / 2 + 0.12, z + s * h / 2 - 0.18), (x + w / 2 + 0.12, z + s * h / 2 + 0.18), (x - w / 2 - 0.12, z + s * h / 2 + 0.18)], 0, 0.09, rgb("5a6480"), METAL, 0.05)
    a.floor += slab([(-3.05, -0.16), (3.05, -0.16), (3.05, 0.16), (-3.05, 0.16)], 0, 0.03, rgb("14161f"), MATTE, 0.02) + hazard(-3.2, 3.2, -1.35, -1.12, 14) + hazard(-3.2, 3.2, 1.12, 1.35, 14)
    for s, c in ((1, BLUE_), (-1, RED_)):
        a.floor += pave(a.poly, [[(-4.3, s * 8.8), (4.3, s * 8.8), (4.3, s * 8.55), (-4.3, s * 8.55)]], c, 0.02, 0.045, 0.1, SKIN, 0.03)
    a.solid += a.sweep([(0.0, 0), (0.0, 0.48), (0.08, 0.56), (0.55, 0.56), (0.65, 0.46), (0.65, -0.1)], lambda i, e: rgb("6a7694"), METAL)
    for x, z, yaw, i, t in a.along(0.62, 0.30):
        a.solid += put(rbox((0, 0.585, 0), (0.30, 0.06, 0.46), 0.02, ends(a, i, yl), SKIN), x, z, yaw)
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = lathe([(0.0, -0.1), (0.42, -0.1), (0.42, 0.75), (0.48, 0.80), (0.48, 0.95), (0.0, 0.96)], 14, rgb("4a5470"), METAL) + ellipsoid((0, 0.98, 0), (0.24, 0.26, 0.24), 14, 7, ends(a, k, rgb("ffb03a")), GLOW, 0, 90) + torus((0, 1.0, 0), 0.26, 0.05, 14, 5, rgb("c8d2e6"), METAL)
        a.solid += q.move(x + mx * 0.32, 0, z + mz * 0.32)
    a.floor += a.ground(rgb("4a5268"), -0.06, METAL, 0.6)
    rnd = random.Random(8)
    a.floor += pave([(-14, -21), (14, -21), (14, 21), (-14, 21)], grid(2.6, 2.6), lambda r, x, z: tuple(v * r.uniform(0.9, 1.1) for v in rgb("525c76")) if a.outside(x, z, 0.6 + 1.3) else None, 0.10, -0.02, 0.1, METAL, 0.05)

    def pipe(pts, r, c):
        return tube(pts, r, 10, c, METAL)
    for s in (-1, 1):
        a.solid += pipe([(s * 7.5, 0.5, -13), (s * 7.5, 0.5, 13)], 0.30, rgb("e87a3a")) + pipe([(s * 8.3, 0.4, -13), (s * 8.3, 0.4, 13)], 0.22, rgb("5ab8c8"))
        for z in np.arange(-12, 12.1, 3.0):
            a.solid += put(torus((0, 0, 0), 0.32, 0.075, 12, 5, rgb("c8d2e6"), METAL).rot(rx=90), s * 7.5, z, y=0.5) + rbox((s * 7.9, 0.2, z + 0.8), (1.6, 0.4, 0.22), 0.05, rgb("3a4258"), METAL)
        for i, z in enumerate((-8.5, -2.5, 3.5, 9.5)):
            g = PM.gear(1.15, 0.36, 10, rgb("e8a83a") if (i + s) % 2 else rgb("9aa6c0"), rgb("7a5a34")).rot(rx=90) if False else PM.gear(1.15, 0.36, 10, rgb("e8a83a") if (i + s) % 2 else rgb("9aa6c0"), rgb("6a5236"))
            a.solid += put(g.rot(rx=-90), s * 9.9, z + s, 0, 1, 0.45)
    for x, z in ((-4.0, -13.2), (4.2, -13.2), (-3.8, 13.0), (4.2, 13.2)):
        q = lathe([(0.0, 0), (1.35, 0), (1.45, 0.2), (1.45, 1.5), (1.2, 1.9), (0.5, 2.15), (0.5, 2.6), (0.0, 2.6)], 18, rgb("b8c4da"), METAL) + torus((0, 0.7, 0), 1.46, 0.08, 18, 5, yl, SKIN) + torus((0, 1.3, 0), 1.46, 0.08, 18, 5, yl, SKIN)
        q += rbox((0, 1.0, 1.42), (0.6, 0.5, 0.12), 0.04, rgb("2c3040"), SKIN) + ellipsoid((-0.12, 1.05, 1.49), (0.09, 0.09, 0.04), 8, 5, rgb("6aff8a"), GLOW) + ellipsoid((0.12, 1.05, 1.49), (0.09, 0.09, 0.04), 8, 5, rgb("ff5a4a"), GLOW)
        a.solid += put(q, x, z, 0, 0.92)
    a.solid += pipe([(-2.6, 1.0, -13.2), (2.8, 1.0, -13.2)], 0.26, rgb("e87a3a")) + pipe([(-2.4, 1.0, 13.1), (2.8, 1.0, 13.1)], 0.26, rgb("e87a3a"))
    for x, z in ((0.2, -15.4), (-1.6, -15.8), (0.4, 15.2), (-8.5, 15.0), (8.8, -15.4)):
        a.solid += put(PR.crate(1.2, rgb("d8963a")), x, z, rnd.uniform(-20, 20)) + put(PR.crate(0.9, rgb("d8963a")), x + 1.3, z + 0.3, rnd.uniform(-20, 20))
    a.sky, a.sky_power, a.power, a.sun_color = ((0.60, 0.72, 0.95), (1.0, 0.95, 0.88)), 1.0, 3.0, (1.0, 0.94, 0.82)
    a.bump, a.grain = 0.12, 0.10
    return a


def candy(d):
    a = Arena("candy", d)
    pk, mt, cr = rgb("ff9acb"), rgb("8af0cc"), rgb("fff2dc")
    w1, w2 = rgb("f6c27a"), rgb("eaab58")
    a.floor += flat(a.out(0.5), -0.10, rgb("c87f38"))
    a.floor += pave(a.out(0.3), grid(1.15, 1.15, rot=45), lambda r, x, z: tuple(v * r.uniform(0.96, 1.03) for v in (w1 if r.random() < 0.7 else w2)), 0.14, 0, 0.2, SKIN, 0.13, 0.01)
    rnd = random.Random(5)

    def icing(x, z, r, c, seed, y=0.05, n=40, amp=0.16):
        rr = [r * (1 + amp * mnoise.noise(Vector((math.sin(t) * 1.6 + seed * 7, math.cos(t) * 1.6, seed)))) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        ts = np.linspace(0, 2 * math.pi, n + 1)[:-1]
        g = loft([[V(math.sin(t) * k * q, h, math.cos(t) * k * q) for t, q in zip(ts, rr)] for k, h in ((1.0, 0.0), (1.0, y * 0.6), (0.93, y), (0.01, y))], c, SKIN)
        return g.move(x, 0, z)
    a.floor += icing(0, 0, 2.7, rgb("ffb0d8"), 1, 0.07) + icing(0, 0, 2.05, cr, 2, 0.10)
    for i in range(70):
        t, r = rnd.uniform(0, 6.28), rnd.uniform(1.3, 2.5)
        a.floor += put(tube([(-0.09, 0.11, 0), (0.09, 0.11, 0)], 0.035, 6, rgb(rnd.choice(("ff4a8a", "5ac8ff", "ffe04a", "8aff9a", "b48aff"))), SKIN), math.sin(t) * r, math.cos(t) * r, rnd.uniform(0, 180))
    for t in a.zones("mud"):
        a.floor += icing(t["x"], -t["y"], t["r"] * 1.05, rgb("c8661c"), 5 + t["x"], 0.05) + icing(t["x"], -t["y"], t["r"] * 0.82, rgb("e88a2c"), 9 + t["x"], 0.06)
        a.floor += put(torus((0, 0.07, 0), t["r"] * 0.45, 0.06, 20, 5, rgb("ffc06a"), SKIN, arc=(20, 200)), t["x"], -t["y"], 40)
    for s, c in ((1, rgb("5ab8ff")), (-1, rgb("ff5a7a"))):
        for x in np.arange(-3.3, 3.4, 0.66):
            a.floor += put(ellipsoid((0, 0.05, 0), (0.24, 0.10, 0.24), 12, 6, c if round((x + 3.3) / 0.66) % 2 else rgb("ffffff"), SKIN), x, s * 8.75)
    # jelly walls with sugar and candy posts
    a.solid += a.sweep([(0.0, 0), (0.02, 0.45), (0.14, 0.60), (0.32, 0.65), (0.52, 0.60), (0.64, 0.42), (0.66, -0.1)], lambda i, e: ends(a, i, rgb("ff7ab8"), rgb("5ab0ff"), rgb("ff5a72"), 5.4), PAINT)
    for k, (x, z, yaw, i, t) in enumerate(a.along(0.42, 0.33)):
        a.solid += put(ellipsoid((0, 0.66, 0), (0.09, 0.07, 0.09), 8, 5, rgb("ffffff") if k % 2 else rgb("ffe6f4"), SKIN), x, z)
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        if k % 2 == 0:
            q = PC.gumdrop(0.52, (rgb("ffd93a"), rgb("8af06a"), rgb("b58cff"), rgb("ff9a2a"))[k // 2 % 4])
        else:
            q = ellipsoid((0, 0.55, 0), (0.46, 0.46, 0.46), 16, 11, rgb("ffffff"), SKIN)
            PR.stripes(q, lambda c: math.floor((math.atan2(c.x, c.z) + c.y * 1.4) * 8 / (2 * math.pi)), [rgb("ff4a6a"), rgb("ffffff")])
        a.solid += q.move(x + mx * 0.34, 0.12, z + mz * 0.34)
    a.floor += a.ground(rgb("ffb8da"), -0.05, d=0.6)
    for x, z in a.scatter(330, 0.9, 10, 4, 0.62):
        s = rnd.uniform(0.25, 0.7)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.09, s * 0.8), 11, 5, rgb(rnd.choice(("ffc8e4", "ffa8d0", "ffd8ec", "fff0f8"))), SKIN), x, z, rnd.uniform(0, 180), y=-0.05)
    for x, z in a.scatter(260, 0.8, 10, 14, 0.7):
        a.floor += put(tube([(-0.12, 0.05, 0), (0.12, 0.05, 0)], 0.05, 6, rgb(rnd.choice(("ff4a8a", "5ac8ff", "ffe04a", "6ae88a", "b48aff"))), SKIN), x, z, rnd.uniform(0, 180))
    lol = [(PC.HOT, PC.WHITE_), (PC.SKY, PC.WHITE_), (PC.LEMON, PC.HOT), (PC.MINT, PC.WHITE_), (PC.LILAC, PC.WHITE_)]
    pts = a.scatter(30, 1.4, 9, 10, 2.1)
    for i, (x, z) in enumerate(pts):
        k = i % 6
        if k == 0:
            q, s = PC.lollipop(4.4, 1.5, *lol[i // 6 % 5]), 0.72
        elif k == 1:
            q, s = PC.candy_cane(4.4, 0.34), 0.72
        elif k == 2:
            q, s = PC.cupcake(1.2, *((PC.PINK, PC.SKY), (PC.MINT, PC.HOT))[i // 6 % 2]), 0.8
        elif k == 3:
            q, s = PC.gumdrop(0.9, lol[i // 6 % 5][0]), 1.0
        elif k == 4:
            q, s = PC.cotton_tree(4.6, (PC.PINK, PC.SKY)[i // 6 % 2], i), 0.66
        else:
            q, s = PC.gummy_bear(lol[(i // 6 + 2) % 5][0], i), 0.75
        a.solid += put(q, x, z, rnd.uniform(-30, 30), s)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.75, 0.80, 1.0), (1.0, 0.94, 0.95)), 1.0, 2.9, (1.0, 0.95, 0.88)
    a.bump, a.grain = 0.12, 0.06
    return a


def desert(d):
    a = Arena("desert", d)
    s1, s2, s3 = rgb("f0d298"), rgb("e4c080"), rgb("d8ae68")
    rnd = random.Random(9)
    a.floor += flat(a.out(0.4), -0.72, rgb("b08648"))
    a.floor += pave(a.out(0.3), grid(1.9, 1.25, 0.5), lambda r, x, z: None if math.hypot(x, z) < 3.55 else tuple(v * r.uniform(0.92, 1.05) for v in r.choice((s1, s2, s3))), 0.07, 0, 0.7, SKIN, 0.06, 0.02)
    # the whirl of sand
    a.floor += pave(a.poly, rings([3.75, 4.25], [28]), lambda r, x, z: tuple(v * r.uniform(0.9, 1.05) for v in (rgb("3f9ab8") if r.random() < 0.3 else rgb("e8c884"))), 0.05, 0.06, 0.2, SKIN, 0.05)
    n = 60
    rr = []
    for k in range(13):
        r = 3.8 * (1 - k / 12) + 0.05
        rr.append([V(math.sin(t) * r, -0.55 * max(0.0, 1 - r / 3.86) ** 1.3 + 0.03 + 0.05 * math.sin(t * 5 + math.log(r + 0.25) * 6.0) * min(1, r), math.cos(t) * r) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]])
    sw = loft(rr, rgb("eac078"), SKIN)
    sw.f = [(i, tuple(lerp(p, q, clamp(sw.fc(i).length / 3.4)) for p, q in zip(rgb("b8783a"), rgb("f4d494"))), c) for i, _, c in sw.f]
    sw.f = [(i if sw_up(sw, i) else tuple(reversed(i)), c, k) for i, c, k in sw.f]
    a.floor += sw
    # hieroglyphs
    for s, c in ((1, rgb("2f86d8")), (-1, rgb("e84a4a"))):
        for k, x in enumerate(np.arange(-4.4, 4.5, 1.1)):
            z = s * 7.9
            y = 0.035
            if k % 4 == 0:
                g = torus((0, y, 0), 0.24, 0.05, 14, 4, c, SKIN, 1, 0.6) + ellipsoid((0, y, 0), (0.10, 0.03, 0.10), 9, 4, c, SKIN)
            elif k % 4 == 1:
                g = tube([(-0.3, y, 0.05), (-0.15, y, -0.1), (0, y, 0.05), (0.15, y, -0.1), (0.3, y, 0.05)], 0.045, 5, c, SKIN)
            elif k % 4 == 2:
                g = tube([(0, y, 0.3), (0, y, -0.02)], 0.05, 5, c, SKIN) + tube([(-0.18, y, 0.04), (0.18, y, 0.04)], 0.05, 5, c, SKIN) + torus((0, y, -0.16), 0.12, 0.045, 12, 4, c, SKIN)
            else:
                g = slab([(-0.24, 0.2), (0.24, 0.2), (0, -0.24)], 0, 0.05, c, SKIN, 0.02)
            a.floor += put(g, x, z, 0 if s > 0 else 180)
    a.solid += a.sweep([(0.0, 0), (0.0, 0.70), (0.06, 0.76), (0.66, 0.76), (0.74, 0.66), (0.74, -0.1)], rgb("dcb472"))
    for k, (x, z, yaw, i, t) in enumerate(a.along(1.15, 0.38)):
        a.solid += put(stone_block(1.05, 0.92 + 0.12 * (k % 2), 0.70, (s2, s3, rgb("ecca8c"))[k % 3], k), x, z, yaw)
        if k % 2:
            a.solid += put(rbox((0, 0.98, 0), (0.7, 0.14, 0.74), 0.03, ends(a, i, rgb("35a8b8"), rgb("3f86e8"), rgb("e8503f")), SKIN), x, z, yaw)
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = stone_block(0.95, 1.5, 0.95, rgb("e8c484"), k + 30, 0.08) + rbox((0, 1.55, 0), (1.12, 0.18, 1.12), 0.04, rgb("f4d89a"), SKIN)
        if k % 2 == 0:
            q += loft([ring(0, 1.62, 0, 0.42, 0.42, 4, math.pi / 4), ring(0, 2.35, 0, 0.26, 0.26, 4, math.pi / 4), ring(0, 2.62, 0, 0.004, 0.004, 4, math.pi / 4)], rgb("ffd23a"), METAL)
        else:
            q += lathe([(0.12, 1.62), (0.36, 1.80), (0.40, 1.92), (0.30, 1.92), (0.0, 1.85)], 12, rgb("b8763e"), METAL) + ellipsoid((0, 2.12, 0), (0.19, 0.32, 0.19), 10, 7, rgb("ffa02a"), GLOW)
        a.solid += put(q, x + mx * 0.38, z + mz * 0.38)
    a.floor += a.ground(rgb("f2cc88"), -0.05, d=0.7)
    for x, z in a.scatter(230, 1.0, 10, 3, 0.8):
        s = rnd.uniform(0.7, 1.8)
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.15, s * 0.32), 13, 5, rgb(rnd.choice(("f6d698", "ecc27a", "f9dfa8"))), SKIN), x, z, rnd.uniform(-14, 14), y=-0.06)

    def pyramid(s=1.0):
        g = Geo()
        for i in range(6):
            g += rbox((0, 0.35 + i * 0.7, 0), (6 - i * 0.95, 0.7, 6 - i * 0.95), 0.06, (s2, rgb("e8c888"))[i % 2], SKIN)
        return (g + loft([ring(0, 4.2, 0, 0.62, 0.62, 4, math.pi / 4), ring(0, 5.0, 0, 0.005, 0.005, 4, math.pi / 4)], rgb("ffd23a"), METAL)).scale(s)

    def cactus(s=1.0):
        c = rgb("5ab04a")
        g = tube([(0, 0, 0), (0, 1.0, 0), (0, 1.9, 0)], [0.27, 0.30, 0.22], 9, c, SKIN)
        for q, y in ((-1, 0.8), (1, 1.1)):
            g += tube([(0, y, 0), (q * 0.55, y + 0.02, 0), (q * 0.62, y + 0.6, 0)], [0.17, 0.18, 0.13], 8, c, SKIN)
        return (g + ellipsoid((0, 2.10, 0), (0.13, 0.12, 0.13), 8, 5, rgb("ff6a9a"), SKIN)).scale(s)

    def jar():
        g = lathe([(0.0, 0), (0.28, 0), (0.46, 0.35), (0.44, 0.65), (0.24, 0.90), (0.22, 1.02), (0.30, 1.10), (0.20, 1.10), (0.0, 0.9)], 14, rgb("d8763a"), SKIN)
        return g + torus((0, 0.50, 0), 0.462, 0.045, 14, 5, rgb("35a8b8"), SKIN)
    a.solid += put(pyramid(0.95), -5.4, -14.4, 8) + put(pyramid(0.7), 5.8, -15.4, -10)
    for i, (x, z) in enumerate(((-8.0, -6.0), (8.6, -8.8), (8.4, 6.0), (-8.6, 9.4), (0.6, -12.6), (-3.4, 13.4), (9.6, 13.0))):
        a.solid += put(PR.palm(4.6, 1.0, i + 2, size=2.3), x, z, i * 80, 0.95)
    for i, (x, z) in enumerate(((7.4, -2.6), (-7.2, 3.4), (-8.8, -10.6), (4.4, 12.6), (-9.2, 2.0), (9.6, 1.6))):
        a.solid += put(cactus(1.0), x, z, i * 40)
    for i, (x, z) in enumerate(((6.6, 0.6), (7.4, 1.2), (-6.4, -0.8), (-7.0, 0.0), (7.6, 9.6), (-7.6, 12.0), (2.6, -11.8))):
        a.solid += put(jar(), x, z, i * 30, 0.9 + 0.2 * (i % 2))
    a.sun_color, a.power = (1.0, 0.92, 0.70), 3.5
    a.sky = ((0.55, 0.78, 1.0), (1.0, 0.95, 0.85))
    a.bump = 0.35
    return a


def sw_up(g, i):
    a, b, c = g.v[i[0]], g.v[i[1]], g.v[i[2]]
    return (b - a).cross(c - a).y > 0


def storm(d):
    a = Arena("storm", d)
    m1, m2 = rgb("d8dcf4"), rgb("b8c0e6")
    rnd = random.Random(4)
    a.floor += flat(a.out(0.0), -0.08, rgb("5a62a0"))
    a.floor += pave(a.out(0.12), rings([0.0, 1.7, 3.0, 4.4, 5.8, 7.2, 8.6, 10.2], [6, 12, 18, 22, 26, 30, 36]), lambda r, x, z: tuple(v * r.uniform(0.94, 1.03) for v in (m1 if r.random() < 0.6 else m2)), 0.06, 0, 0.2, SKIN, 0.05, 0.01)
    a.floor += pave(a.poly, rings([2.86, 3.10], [48]), rgb("ffd23a"), 0.0, 0.03, 0.05, METAL, 0.01)
    for k in range(4):  # lightning inlays
        p = [(0.10, 1.1), (-0.34, 0.05), (-0.05, 0.05), (-0.2, -1.0), (0.38, 0.22), (0.06, 0.22), (0.34, 1.1)]
        g = Geo()
        for q in ([p[0], p[1], p[5], p[6]], [p[1], p[2], p[4], p[5]], [p[2], p[3], p[4]]):
            g += slab([(x * 0.9, z * 0.9) for x, z in q], 0, 0.04, rgb("6a9aff") if k % 2 else rgb("ffd23a"), SKIN, 0.005)
        t = math.radians(k * 90 + 45)
        a.floor += put(g, math.sin(t) * 5.2 * 0.72, math.cos(t) * 5.2, k * 90 + 45)
    for s, c in ((1, BLUE_), (-1, RED_)):
        a.floor += pave(a.poly, [[(-3.7, s * 8.85), (3.7, s * 8.85), (3.7, s * 8.6), (-3.7, s * 8.6)]], c, 0.02, 0.045, 0.1, SKIN, 0.03)
    # the rock under the platform and the railing
    rock = a.sweep([(0.12, 0.0), (0.40, -0.02), (0.46, -0.30), (0.10, -1.6), (-0.8, -3.4)], lambda i, e: [rgb("c8cef0"), rgb("9aa4d8"), rgb("6a74b4"), rgb("4a528c")], skip=())
    a.solid += rock
    a.solid += a.sweep([(0.02, 0), (0.02, 0.60), (0.08, 0.68), (0.36, 0.68), (0.42, 0.60), (0.42, 0)], lambda i, e: ends(a, i, rgb("e4e8fa"), rgb("6aa8ff"), rgb("ff7080"), 5))
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        gap = "gap" in (a.kinds[k], a.kinds[k - 1])
        q = lathe([(0.0, -0.05), (0.34, -0.05), (0.34, 0.10), (0.25, 0.16), (0.22, 0.95), (0.30, 1.02), (0.30, 1.14), (0.0, 1.16)], 14, rgb("f0f2fc"), SKIN)
        q += ellipsoid((0, 1.38, 0), (0.24, 0.24, 0.24), 12, 8, rgb("ffd23a"), METAL) if gap else (cone((0, 1.14, 0), (0, 2.0, 0), 0.09, 7, rgb("ffd23a"), METAL) + ellipsoid((0, 2.0, 0), (0.12, 0.12, 0.12), 9, 6, rgb("9adcff"), GLOW))
        a.solid += put(q, x + mx * 0.20, z + mz * 0.20)
    for e in a.edges:  # broken stones and warning marks at the gaps
        if e["kind"] == "gap":
            x = e["a"][0]
            for t in np.linspace(0.08, 0.92, 9):
                z = lerp(e["a"][1], e["b"][1], t)
                a.floor += slab([(x - 0.42 * np.sign(x), z - 0.18), (x - 0.12 * np.sign(x), z - 0.18), (x - 0.12 * np.sign(x), z + 0.18), (x - 0.42 * np.sign(x), z + 0.18)], 0, 0.045, rgb("ff8a3a") if round(t * 10) % 2 else rgb("fff4e0"), SKIN, 0.01)
    # clouds below
    a.floor += a.ground(rgb("4a5cb8"), -9.0, d=-1.2, X=W + 8, Z=H + 8)
    for k, (x, z) in enumerate(a.scatter(210, 0.2, 14, 6, 1.25, W + 4, H + 4)):
        s = rnd.uniform(0.9, 2.2)
        q = Geo()
        for j in range(3):
            q += ellipsoid((rnd.uniform(-1, 1) * s * 0.7, rnd.uniform(-0.2, 0.3), rnd.uniform(-0.6, 0.6) * s * 0.6), (s * rnd.uniform(0.6, 0.9), s * 0.45, s * rnd.uniform(0.5, 0.75)), 12, 7, rgb(rnd.choice(("8a9ae8", "a8b4f4", "c8d0ff", "7080d0"))), SKIN)
        a.floor += put(q, x, z, 0, 1, rnd.uniform(-6, -4))
    for i, (x, z) in enumerate(((-8.8, -5.5), (9.0, -9.5), (8.8, 7.5), (-8.8, 11.0), (-6.4, -14.5), (6.8, 15.0))):  # small islands
        g = lean(loft([ring(0, -1.8, 0, 0.1, 0.1, 8), ring(0, -0.9, 0, 0.75, 0.75, 8), ring(0, -0.1, 0, 1.15, 1.15, 8), ring(0, 0.05, 0, 1.0, 1.0, 8)], rgb("6a74b4"), SKIN, cap1=True), 0.15, i, 1.3)
        g += ellipsoid((0, 0.0, 0), (1.08, 0.16, 1.08), 14, 5, rgb("9ad86a"), SKIN, 0, 90)
        g += lathe([(0.0, 0), (0.24, 0), (0.24, 0.2), (0.16, 0.26), (0.14, 1.3 - 0.4 * (i % 2)), (0.0, 1.3 - 0.4 * (i % 2))], 10, rgb("f0f2fc"), SKIN)
        a.solid += put(g, x, z, i * 50, 1.0, -0.8 - (i % 3) * 0.5)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.50, 0.58, 1.0), (0.85, 0.85, 1.0)), 0.95, 2.7, (0.95, 0.95, 1.0)
    a.bump, a.grain = 0.18, 0.10
    return a


def space(d):
    a = Arena("space", d)
    p1, p2, cy, vi = rgb("5a5f9a"), rgb("4a4e86"), rgb("4af0ff"), rgb("b45aff")
    rnd = random.Random(7)
    a.floor += flat(a.out(0.1), -0.10, rgb("3ad8ff"), GLOW)
    a.floor += pave(a.out(0.15), hexes(1.12), lambda r, x, z: tuple(v * r.uniform(0.9, 1.1) for v in (p1 if r.random() < 0.65 else p2)), 0.07, 0, 0.2, METAL, 0.06, 0.012)
    for c in hexes(1.12):
        x, z = sum(p[0] for p in c) / 6, sum(p[1] for p in c) / 6
        if not a.outside(x, z, -0.9) and rnd.random() < 0.16 and math.hypot(x, z) > 2:
            a.floor += slab(shrink(c, 0.36), 0, 0.03, rgb("2a2c58"), SKIN, 0.01) + slab(shrink(c, 0.50), 0, 0.036, rnd.choice((cy, vi)), GLOW, 0.01)
    a.floor += lathe([(0.0, 0.05), (1.5, 0.05), (1.62, 0.09), (1.8, 0.09), (1.9, 0.0)], 32, rgb("191a3a"), SKIN)
    for r, c in ((2.0, vi), (4.15, rgb("7a5aff"))):
        a.floor += pave(a.poly, rings([r, r + 0.09], [48]), c, 0.0, 0.04, 0.05, GLOW, 0.005)
    for t in d["things"]:
        if t["t"] == "portal":
            for x, z in ((t["x"], -t["y"]), (t["x2"], -t["y2"])):
                c = rgb("5affb0") if t["n"] == 1 else rgb("ffb43a")
                a.floor += put(lathe([(0.0, 0.03), (1.12, 0.03), (1.2, 0.08), (1.32, 0.08), (1.38, 0.0)], 26, rgb("2a2c58"), METAL), x, z)
                a.floor += pave(a.poly, [[(x + u * s, z + v * s) for u, v in q] for q in rings([1.0, 1.14], [6]) for s in (1.0,)], c, 0.10, 0.075, 0.05, GLOW, 0.005)
    for s, c in ((1, rgb("4a9aff")), (-1, rgb("ff4a6a"))):
        for r in (0.0, 0.34):
            a.floor += pave(a.poly, [[(-2.6, s * (8.55 - r)), (2.6, s * (8.55 - r)), (2.6, s * (8.42 - r)), (-2.6, s * (8.42 - r))]], c, 0.0, 0.035, 0.05, GLOW, 0.005)
    a.solid += a.sweep([(0.0, 0), (0.0, 0.42), (0.10, 0.52), (0.44, 0.52), (0.60, 0.36), (0.66, -0.2), (0.2, -0.9), (-0.3, -1.7)], lambda i, e: [rgb("c8d0f0"), rgb("eef2ff"), rgb("eef2ff"), rgb("a8b2da"), rgb("5a5f9a"), rgb("3a3e70"), rgb("26284e")], METAL)
    a.solid += a.sweep([(0.16, 0.52), (0.17, 0.60), (0.35, 0.60), (0.36, 0.52)], lambda i, e: ends(a, i, cy, rgb("4a9aff"), rgb("ff4a6a"), 5), GLOW)
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = lathe([(0.0, -0.6), (0.30, -0.6), (0.46, -0.1), (0.46, 0.60), (0.38, 0.74), (0.0, 0.76)], 8, rgb("dfe5fb"), METAL) + ellipsoid((0, 0.76, 0), (0.22, 0.16, 0.22), 12, 5, ends(a, k, vi, rgb("4a9aff"), rgb("ff4a6a"), 5), GLOW, 0, 90)
        a.solid += put(q, x + mx * 0.30, z + mz * 0.30)
    # the sky below: stars, clouds of gas, planets
    a.floor += a.ground(rgb("0e0c2c"), -14, GLOW, -0.8, X=W + 12, Z=H + 12)
    for x, z in a.scatter(60, -0.5, 16, 3, 2.0, W + 6, H + 6):
        s = rnd.uniform(1.5, 4.0)
        c = rnd.choice(("2a1a5e", "1c2a6a", "4a1f6a", "162a5a"))
        a.floor += put(ellipsoid((0, 0, 0), (s, 0.02, s * 0.7), 16, 4, rgb(c), GLOW), x, z, rnd.uniform(0, 180), y=-13.5 + rnd.uniform(0, 0.4))
    for x, z in a.scatter(420, -0.4, 16, 9, 0.45, W + 4, H + 4):
        s = rnd.uniform(0.02, 0.075)
        a.floor += put(ellipsoid((0, 0, 0), (s, s, s), 6, 4, rgb(rnd.choice(("ffffff", "bfe0ff", "ffe8b0", "e8c0ff"))), GLOW), x, z, y=-12.5)

    def planet(r, c1, c2, ring_=None):
        g = ellipsoid((0, 0, 0), (r, r, r), 26, 16, c1, SKIN)
        PR.stripes(g, lambda c: math.floor((c.y + 0.25 * mnoise.noise(c * (1.6 / r))) / r * 4 + 10), [c1, c2, tuple(lerp(p, q, 0.4) for p, q in zip(c1, c2))])
        if ring_:
            g += lathe([(r * 1.35, 0.0), (r * 1.4, 0.03), (r * 1.9, 0.03), (r * 1.95, 0.0)], 34, ring_, SKIN).rot(rx=0)
        return g.rot(rx=24, rz=18)
    a.solid += put(planet(1.9, rgb("ff9a5a"), rgb("ffd28a"), rgb("ffe8b8")), -7.4, -13.4, y=-2.4) + put(planet(1.3, rgb("5ac8ff"), rgb("a8f0ff")), 8.6, -10.8, y=-2.0) + put(planet(1.6, rgb("c86aff"), rgb("ff9ae0")), 8.4, 11.6, y=-2.6) + put(planet(0.9, rgb("7affb0"), rgb("d8ffe0")), -8.6, 9.0, y=-1.6)
    for i, (x, z) in enumerate(a.scatter(26, 1.6, 9, 21, 2.0)):
        if min(math.hypot(x - p, z - q) for p, q in ((-7.4, -13.4), (8.6, -10.8), (8.4, 11.6), (-8.6, 9.0))) > 3.2:
            a.solid += put(PR.rock(rnd.uniform(0.3, 0.8), i, (rgb("4a4478"), rgb("a8a0d8")), 1.0), x, z, i * 47, 1, rnd.uniform(-2.4, -0.6))
    a.solid += put(PN.ship(), -8.7, -2.6, 150, 0.55, -0.4)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.45, 0.45, 1.0), (0.80, 0.65, 1.0)), 0.85, 2.7, (0.95, 0.92, 1.0)
    a.lamps += [(0, 1.6, 0, (0.65, 0.30, 1.0), 260, 0.8)]
    a.bump, a.grain = 0.06, 0.06
    return a


def neon(d):
    a = Arena("neon", d)
    mg, cy, yl, vi = rgb("ff2fa8"), rgb("1fe8ff"), rgb("ffd92e"), rgb("8a4bff")
    a.floor += flat(a.out(0.2), -0.03, rgb("2a1f66"))
    a.floor += pave(a.out(0.2), grid(1.0, 1.0), lambda r, x, z: tuple(v * r.uniform(0.92, 1.1) for v in (rgb("2c2478") if (round(x) + round(z)) % 2 else rgb("241c64"))), 0.035, 0, 0.2, PAINT, 0.02)
    a.floor += pave(a.out(0.2), grid(1.0, 1.0), lambda r, x, z: None, 0.0)
    for x in range(-6, 7):
        a.floor += pave(a.poly, [[(x + 0.5 - 0.02, -10), (x + 0.5 + 0.02, -10), (x + 0.5 + 0.02, 10), (x + 0.5 - 0.02, 10)]], rgb("6a4ae8"), 0.0, 0.004, 0.01, GLOW, 0.001)
    for z in range(-10, 10):
        a.floor += pave(a.poly, [[(-7, z + 0.5 - 0.02), (7, z + 0.5 - 0.02), (7, z + 0.5 + 0.02), (-7, z + 0.5 + 0.02)]], rgb("6a4ae8"), 0.0, 0.004, 0.01, GLOW, 0.001)
    for r0, r1, c, n in ((2.55, 2.70, cy, 48), (2.82, 2.90, mg, 48)):
        a.floor += pave(a.poly, rings([r0, r1], [n]), c, 0.0, 0.03, 0.05, GLOW, 0.005)
    for t in d["things"]:
        if t["t"] == "bumper":
            for r, c in ((t["r"] + 0.28, yl if t["x"] == 0 else mg),):
                a.floor += pave(a.poly, [[(x + t["x"], z - t["y"]) for x, z in q] for q in rings([r, r + 0.10], [28])], c, 0.0, 0.03, 0.05, GLOW, 0.005)

    def arrow(x, z, yaw, c):
        g = Geo()
        for k in range(3):
            o = k * 0.34
            g += slab([(-0.34, o), (0, o - 0.30), (0, o - 0.14), (-0.34, o + 0.16)], 0, 0.03, c, GLOW, 0.004) + slab([(0.34, o + 0.16), (0, o - 0.14), (0, o - 0.30), (0.34, o)], 0, 0.03, c, GLOW, 0.004)
        return put(g, x, z, yaw)
    for s, c in ((1, rgb("3a9aff")), (-1, rgb("ff3a5a"))):
        a.floor += pave(a.poly, [[(-2.1, s * 8.95), (2.1, s * 8.95), (2.1, s * 8.80), (-2.1, s * 8.80)]], c, 0.0, 0.03, 0.05, GLOW, 0.005)
        for x in (-4.4, 4.4):
            a.floor += arrow(x, s * 6.0, 0 if s > 0 else 180, c)
        a.floor += put(star_flat(0.62, c), 0, s * 7.2)
    a.solid += a.sweep([(0.0, 0), (0.0, 0.40), (0.08, 0.48), (0.50, 0.48), (0.60, 0.36), (0.60, -0.5)], rgb("4a3fb0"), PAINT, skip=("gap",))
    a.solid += a.sweep([(0.13, 0.48), (0.14, 0.62), (0.42, 0.62), (0.43, 0.48)], lambda i, e: ends(a, i, cy if i % 2 else mg, rgb("3a9aff"), rgb("ff3a5a"), 5.6), GLOW, skip=("gap", "kicker"))
    a.solid += a.sweep([(0.0, 0.10), (-0.10, 0.18), (-0.10, 0.52), (0.10, 0.68), (0.46, 0.68), (0.50, 0.48)], yl, GLOW, only=("kicker",))
    for k, ((x, z), (mx, mz)) in enumerate(zip(a.poly, a.miter)):
        q = lathe([(0.0, -0.2), (0.34, -0.2), (0.34, 0.66), (0.26, 0.76), (0.0, 0.78)], 14, rgb("5a4ac8"), PAINT) + ellipsoid((0, 0.80, 0), (0.21, 0.18, 0.21), 12, 5, (yl, cy, mg)[k % 3], GLOW, 0, 90)
        a.solid += put(q, x + mx * 0.28, z + mz * 0.28)
    rnd = random.Random(3)
    a.floor += a.ground(rgb("150e3a"), -0.55, d=0.5)
    for x in np.arange(-13, 13.5, 1.3):
        for z in np.arange(-20, 20.5, 1.3):
            if a.outside(x, z, 0.9):
                a.floor += slab([(x - 0.61, z - 0.61), (x + 0.61, z - 0.61), (x + 0.61, z + 0.61), (x - 0.61, z + 0.61)], -0.6, -0.5, rgb("1c1450") if (round(x / 1.3) + round(z / 1.3)) % 2 else rgb("181048"), SKIN, 0.02)

    def building(w, h, dd, c, lit, seed):
        r = random.Random(seed)
        g = rbox((0, h / 2, 0), (w, h, dd), 0.05, c, SKIN)
        for i in range(int(h / 0.55)):
            for j in range(int(w / 0.42)):
                if r.random() < 0.62:
                    x = (j + 0.5) * w / int(w / 0.42) - w / 2
                    g += rbox((x, 0.35 + i * 0.55, dd / 2 + 0.005), (0.22, 0.28, 0.02), 0.004, lit if r.random() < 0.7 else yl, GLOW)
                if r.random() < 0.4:
                    g += rbox(((j + 0.5) * w / int(w / 0.42) - w / 2, h + 0.004, (r.random() - 0.5) * dd * 0.6), (0.16, 0.02, 0.16), 0.004, lit, GLOW)
        for sx in (-1, 1):
            g += tube([(sx * w / 2, h, -dd / 2), (sx * w / 2, h, dd / 2)], 0.035, 5, lit, GLOW)
        for sz in (-1, 1):
            g += tube([(-w / 2, h, sz * dd / 2), (w / 2, h, sz * dd / 2)], 0.035, 5, lit, GLOW)
        return g
    spots = [(-8.6, -11.4, 2.6, 3.6), (-5.4, -13.2, 2.4, 2.6), (-2.3, -13.8, 2.2, 3.2), (0.8, -13.4, 2.4, 2.2), (4.0, -13.4, 2.4, 3.4), (7.4, -12.2, 2.6, 2.8), (9.0, -8.4, 2.0, 2.4), (-9.0, -7.6, 2.0, 2.0), (9.4, -4.4, 2.0, 1.7), (-9.4, -3.4, 2.0, 1.6),
             (9.2, 1.4, 1.9, 1.5), (-9.2, 1.8, 1.9, 1.4), (9.2, 6.6, 2.0, 1.4), (-9.2, 6.8, 2.0, 1.5), (-7.6, 11.4, 2.2, 1.1), (7.6, 11.6, 2.2, 1.2), (-3.0, 13.2, 2.4, 0.9), (2.2, 13.4, 2.4, 1.0), (-5.6, -17, 3.0, 5.0), (0, -17.4, 3.0, 4.4), (5.8, -17, 3.0, 5.2)]
    for i, (x, z, w, h) in enumerate(spots):
        a.solid += put(building(w, h, 2.0, (rgb("3a3090"), rgb("4a2f8a"), rgb("2f3a90"))[i % 3], (mg, cy, vi)[i % 3], i), x, z, 0, 1, -0.55)
    for i, (x, z) in enumerate(((-7.1, -5.4), (7.1, -5.6), (-7.2, 9.2), (7.2, 9.0))):
        a.solid += put(PN.neon_palm(3.4, PN.LIME if i % 2 else cy, mg if i % 2 else vi, i), x, z, i * 60, 0.8, -0.5)
    a.sky, a.sky_power, a.power, a.sun_color = ((0.50, 0.40, 1.0), (0.85, 0.50, 1.0)), 0.90, 2.0, (0.85, 0.85, 1.0)
    for x, z, c in ((-6.6, 0, (1.0, 0.85, 0.2)), (6.6, 0, (1.0, 0.85, 0.2))):
        a.lamps.append((x, 1.4, z, c, 90, 0.8))
    a.bump, a.grain = 0.02, 0.03
    return a


def star_flat(r, c):
    g = Geo()
    p = [((r if i % 2 == 0 else r * 0.46) * math.sin(i * math.pi / 5), -(r if i % 2 == 0 else r * 0.46) * math.cos(i * math.pi / 5)) for i in range(10)]
    for i in range(10):
        q = [(0, 0), p[i], p[(i + 1) % 10]]
        g += slab(q, 0, 0.03, c, GLOW, 0.002)
    return g


LIST = {"factory": factory, "candy": candy, "desert": desert, "storm": storm, "space": space, "neon": neon}

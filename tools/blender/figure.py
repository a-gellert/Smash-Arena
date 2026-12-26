"""Heroes: big-headed figurines on a round stand. The stand has the radius 1 and stands on y = 0, a hero looks along +Z.
Parts for art/materials/hero.vp: 0 stand, 1 body, 2 head, 3 right hand (-X) with the weapon, 4 left hand (+X),
5 springy things on the head, 6 cape or tail."""
import math

import geo as G
from geo import *  # noqa: F403

INK, STEEL, GOLD, WOOD = rgb("20202c"), rgb("d8deea"), rgb("ffc53a"), rgb("9a6238")
SKN, SKN2, DARKSKIN, PALE = rgb("ffc79a"), rgb("f0a878"), rgb("9a5f3c"), rgb("e8ecff")
WHT, BONE = rgb("fdfdff"), rgb("fff2d8")
LEATHER, FUR = rgb("7a4a2c"), rgb("b98a5a")
TOP = 0.34          # top of the stand
BIG = 1.16
HEAD = (0, 1.58, 0.0)
NECK = (0, 1.16, 0.0)
SH_R, SH_L = (-0.36, 1.03, 0.02), (0.36, 1.03, 0.02)


def ball(c, r, color, code=SKIN, n=18, m=11, p=2.0, vp=2.0):
    r = r if isinstance(r, tuple) else (r, r, r)
    return ellipsoid(c, r, n, m, color, code, power=p, vpower=vp)


def plate(pts, d, color, code=METAL, bevel=0.0, mid=None):
    """A flat figure in the plane XY, the thickness 2d along Z; points in order round the figure, all of them seen from `mid`."""
    cx, cy = mid or (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    k = 1 - bevel
    inner = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts]
    layers = [(inner, -d), (pts, -d * 0.35), (pts, d * 0.35), (inner, d)] if bevel else [(pts, -d), (pts, d)]
    g, n = Geo(), len(pts)
    for q, z in layers:
        g.v += [V(x, y, z) for x, y in q]
    for r in range(len(layers) - 1):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            g.f.append(((a, b, b + n, a + n), color, code))
    top = (len(layers) - 1) * n
    g.v += [V(cx, cy, -d), V(cx, cy, d)]
    c0 = len(g.v) - 2
    for i in range(n):
        g.f.append(((c0, (i + 1) % n, i), color, code))
        g.f.append(((c0 + 1, top + i, top + (i + 1) % n), color, code))
    return g


def stand(r=1.0):
    """The puck: dark body, a band of light in the colour of the team, a metal rim, the top takes the paint of the stand."""
    g = lathe([(0.0, 0.0), (0.86, 0.0), (0.97, 0.05)], 32, INK, SKIN)
    g += lathe([(0.97, 0.05), (1.0, 0.085), (1.0, 0.165), (0.985, 0.19)], 32, WHT, TEAM)
    g += lathe([(0.985, 0.19), (0.965, 0.20), (0.965, 0.235)], 32, WHT, TGLOW)
    g += lathe([(0.965, 0.235), (0.99, 0.255), (0.95, 0.315), (0.84, 0.33)], 32, WHT, STAND)
    g += lathe([(0.84, 0.33), (0.80, 0.30)], 32, INK, SKIN)
    g += lathe([(0.80, 0.30), (0.0, TOP)], 28, rgb("e8e2f4"), TEAM)
    return g


class Fig:
    def __init__(self):
        self.parts = {i: Geo() for i in range(7)}
        self.piv = {0: (0, 0, 0), 1: (0, TOP, 0), 2: NECK, 3: SH_R, 4: SH_L, 5: (0, 2.0, 0), 6: (0, 1.05, -0.25)}
        self.parts[0] += stand()

    def add(self, part, g):
        self.parts[part] += g
        return self

    # ------------------------------------------------------------ body
    def torso(self, c, c2=None, w=1.0, d=0.82, belly=1.0, code=SKIN, belt=None, buckle=GOLD, y0=0.56, robe=False):
        b = belly
        if robe:
            pr = [(0.0, TOP), (0.60, TOP), (0.63, TOP + 0.04), (0.55, 0.52), (0.42, 0.76), (0.36, 0.96), (0.27, 1.12), (0.14, 1.19), (0.0, 1.20)]
        else:
            pr = [(0.0, y0 - 0.05), (0.22, y0 - 0.05), (0.33, y0), (0.375 * b, 0.70), (0.385 * b, 0.86), (0.345, 1.02), (0.25, 1.13), (0.13, 1.19), (0.0, 1.20)]
        self.parts[1] += lathe(pr, 20, c, code, w, d)
        if c2:
            self.parts[1] += lathe([(TOP and 0.645, TOP), (0.665, TOP + 0.03), (0.645, TOP + 0.07), (0.60, TOP + 0.09)], 20, c2, SKIN, w, d) if robe else Geo()
        if belt:
            r = 0.40 if robe else 0.385 * b
            self.parts[1] += lathe([(r - 0.03, 0.70), (r + 0.03, 0.71), (r + 0.03, 0.80), (r - 0.03, 0.81)], 20, belt, SKIN, w, d)
            if buckle:
                self.parts[1] += rbox((0, 0.755, (r + 0.03) * d), (0.17, 0.13, 0.06), 0.02, buckle, METAL)
        return self

    def legs(self, c, boots=LEATHER, w=1.0, x=0.17):
        for s in (-1, 1):
            self.parts[1] += tube([(s * x * w, 0.62, 0), (s * (x + 0.03) * w, 0.44, 0.01)], [0.155, 0.135], 10, c, SKIN)
            self.parts[1] += ball((s * (x + 0.04) * w, TOP + 0.085, 0.05), (0.155, 0.10, 0.215), boots, SKIN, 12, 7, 2.3)
        return self

    def arm(self, s, hand, sleeve, skin=SKN, r=0.115, hr=0.135, pad=None, mid=None):
        """s: 1 left (+X), -1 right; hand: the point where it ends."""
        sh = Vector((s * 0.36, 1.03, 0.02))
        h = Vector(hand)
        m = Vector(mid) if mid else (sh + h) / 2 + Vector((s * 0.09, -0.05, -0.04))
        g = tube([sh, m, h], [r * 1.12, r, r * 0.88], 10, sleeve, SKIN)
        g += ball(h, hr, skin, SKIN, 12, 8)
        if pad:
            c, code, size = pad
            g += ball(sh + Vector((s * 0.05, 0.05, 0)), (size, size * 0.86, size), c, code, 14, 9)
        self.parts[3 if s < 0 else 4] += g
        return self

    def arms(self, sleeve, skin=SKN, right=(-0.55, 0.78, 0.30), left=(0.55, 0.78, 0.30), **k):
        return self.arm(-1, right, sleeve, skin, **k).arm(1, left, sleeve, skin, **k)

    # ------------------------------------------------------------ head
    def head(self, skin, r=(0.50, 0.465, 0.46), p=2.15, ears=True, chin=0.0):
        g = ball((0, 0, 0), r, skin, SKIN, 24, 14, p)
        if chin:
            g += ball((0, -r[1] * 0.45, r[2] * 0.12), (r[0] * 0.80, r[1] * 0.62 * chin, r[2] * 0.86), skin, SKIN, 18, 10)
        if ears:
            for s in (-1, 1):
                g += ball((s * r[0] * 0.98, -0.02, 0.0), (0.075, 0.105, 0.07), skin, SKIN, 10, 7)
        return self.h(g)

    def h(self, g, part=2):
        """Geometry about the middle of the head: placed and leaned back, so that the face is seen from above."""
        self.parts[part] += g.rot(rx=-15).move(*HEAD)
        return self

    def spring(self, g, piv):
        q = Geo()
        q.v = [Vector(piv)]
        q.rot(rx=-15).move(*HEAD)
        self.piv[5] = tuple(q.v[0])
        return self.h(g, 5)

    def cape(self, c, c2=None, w=0.50, L=0.80, flare=1.35, z=-0.30, collar=None):
        """A cloak behind the back, a little open to the sides."""
        g = Geo()
        for q, col, off in ((0, c, 0.0), (1, c2 or tuple(v * 0.62 for v in c), 0.035)):
            rings = []
            for i in range(7):
                t = i / 6
                y = 1.12 - L * t
                k = w * (1 + (flare - 1) * t)
                rings.append([V(math.sin(a) * k, y, z * (1 + 0.9 * t) + off + (1 - math.cos(a)) * 0.34 * (1 - 0.35 * t) + 0.03 * math.sin(a * 6) * t) for a in np.linspace(-1.35, 1.35, 13)])
            g += loft(rings, col, SKIN, closed=False, flip=q == 1)
        self.parts[6] += g
        self.piv[6] = (0, 1.10, z)
        if collar:
            self.parts[1] += torus((0, 1.13, 0.0), 0.27, 0.085, 18, 6, collar, SKIN, 1.05, 0.95)
        return self

    def pack(self):
        for i in range(1, 7):  # the figure is a little bigger than it was drawn
            self.parts[i].scale(BIG, pivot=(0, TOP, 0))
            x, y, z = self.piv[i]
            self.piv[i] = (x * BIG, TOP + (y - TOP) * BIG, z * BIG)
        P = [(g, i, self.piv[i]) for i, g in self.parts.items() if g.f]
        for g, i, _ in P:
            g.oriented()
        solid = bvh_of([g for g, _, _ in P])
        return join([tagged(arrays(g, 58, ao_with(g, solid, 0.30, 0.62, 0.0)), i, p) for g, i, p in P])


# =============================================================== FACES (about the middle of the head)
def eye(x, y, z, r=0.115, iris=rgb("3a2418"), white=WHT, tall=1.22, tilt=0, out=12, lid=None, look_=0.0):
    s = 1 if x > 0 else -1
    g = ball((0, 0, 0), (r, r * tall, r * 0.60), white, SKIN, 14, 9)
    g += ball((-s * r * 0.12 + look_, -r * 0.02, r * 0.30), (r * 0.70, r * tall * 0.78, r * 0.42), iris, SKIN, 12, 7)
    g += ball((-s * r * 0.12 + look_, -r * 0.02, r * 0.42), (r * 0.44, r * tall * 0.52, r * 0.35), rgb("14141a"), SKIN, 10, 6)
    g += ball((s * r * 0.12, r * 0.42, r * 0.64), (r * 0.21, r * 0.23, r * 0.12), (1, 1, 1), GLOW, 8, 5)
    if lid:
        g += ellipsoid((0, r * 0.10, 0), (r * 1.10, r * tall * 1.04, r * 0.74), 14, 6, lid, SKIN, 12, 90)
    return g.rot(rx=-4, ry=s * out, rz=s * tilt).move(x, y, z)


def glow_eye(x, y, z, r, c, tall=1.0, tilt=0, out=12):
    s = 1 if x > 0 else -1
    g = ball((0, 0, 0), (r, r * tall, r * 0.55), c, GLOW, 12, 7)
    g += ball((0, 0, r * 0.25), (r * 0.5, r * tall * 0.55, r * 0.42), tuple(min(1, v * 0.4 + 0.65) for v in c), GLOW, 9, 5)
    return g.rot(ry=s * out, rz=s * tilt).move(x, y, z)


def eyes(x=0.185, y=0.03, z=0.415, r=0.115, **k):
    return eye(-x, y, z, r, **k) + eye(x, y, z, r, **k)


def brows(c, x=0.19, y=0.215, z=0.42, L=0.21, tilt=16, r=0.034):
    """tilt > 0: angry"""
    g = Geo()
    for s in (-1, 1):
        g += tube([(-L / 2, 0, -0.01), (0, 0.022, 0.018), (L / 2, 0, -0.03 if s > 0 else -0.01)], r, 7, c, SKIN).rot(rz=s * tilt, ry=s * 16).move(s * x, y, z)
    return g


def mouth(w=0.20, y=-0.19, z=0.445, c=rgb("5a2430"), drop=0.05, r=0.018, teeth=False):
    if teeth:
        g = ball((0, y, z - 0.03), (w * 0.62, 0.075, 0.05), c, SKIN, 14, 7)
        g += rbox((0, y + 0.022, z + 0.004), (w * 0.86, 0.045, 0.05), 0.014, WHT, SKIN)
        return g
    pts = [(t * w / 2, y - drop * (1 - t * t), z - 0.05 * t * t) for t in np.linspace(-1, 1, 7)]
    return tube(pts, r, 6, c, SKIN)


def nose(c, r=0.065, y=-0.075, z=0.475):
    return ball((0, y, z), (r, r * 0.85, r), c, SKIN, 10, 7)


def beard(c, w=0.44, h=0.42, y=-0.20, z=0.16, point=0.0, braids=False):
    """A full beard under the face."""
    g = Geo()
    n = 9
    for i in range(n):
        a = lerp(-1.75, 1.75, i / (n - 1))
        k = math.cos(a * 0.62)
        L = h * (0.42 + 0.62 * k) + point * max(0, k - 0.7) * 2
        b = V(math.sin(a) * w, y + 0.13 * (1 - k), z + math.cos(a) * 0.27)
        g += tube([b + V(0, 0.09, -0.02), b + V(0, -L * 0.45, 0.05), b + V(-math.sin(a) * 0.10, -L, 0.03 - 0.02 * k)], [0.105, 0.115, 0.03], 8, c, SKIN)
    g += ball((0, y - 0.02, z + 0.16), (w * 0.72, h * 0.40, 0.20), c, SKIN, 14, 8)
    if braids:
        for s in (-1, 1):
            for k in range(3):
                g += ball((s * 0.17, y - h * 0.62 - k * 0.12, z + 0.27), 0.082 - k * 0.012, c, SKIN, 10, 6)
            g += torus((s * 0.17, y - h * 0.62 - 0.33, z + 0.27), 0.045, 0.024, 10, 5, GOLD, METAL)
    return g


def moustache(c, w=0.24, y=-0.145, z=0.47, up=0.04, r=0.055):
    g = Geo()
    for s in (-1, 1):
        g += tube([(s * 0.015, y, z), (s * w * 0.5, y - 0.035, z - 0.02), (s * w, y + up, z - 0.10)], [r, r * 0.9, 0.012], 8, c, SKIN)
    return g


def hair_cap(c, r=0.53, cut=12, y=0.02, front=0.0):
    """Hair over the skull, open at the face."""
    g = ellipsoid((0, y, -0.03), (r, r * 0.95, r * 0.95), 22, 9, c, SKIN, cut, 90)
    b = ellipsoid((0, y - 0.02, -0.06), (r * 0.98, r * 0.98, r * 0.92), 22, 10, c, SKIN, -50, 60)
    b.f = [f for f in b.f if b.fc(f[0]).z < 0.10]
    return g + b


def lock(pts, r, c, code=SKIN):
    """A strand: thick at the first point, sharp at the last."""
    n = len(pts)
    return tube(pts, [max(0.012, r * (1 - (i / (n - 1)) ** 1.6)) for i in range(n)], 8, c, code)


def horn(s, pts, r, c=BONE, bands=None):
    g = tube([(s * x, y, z) for x, y, z in pts], [max(0.012, r * (1 - (i / (len(pts) - 1)) ** 1.3)) for i in range(len(pts))], 10, c, SKIN)
    if bands:
        g += torus((0, 0, 0), r * 1.06, 0.03, 12, 5, bands, METAL).rot(rz=-s * 60).move(s * pts[0][0], pts[0][1], pts[0][2])
    return g


def star5(r, d, c, code=METAL, inner=0.45, n=5):
    return plate([((r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / n)) for i in range(n * 2)], d, c, code)


def leaf_ear(h, w, d, c, inner=None):
    rings = []
    for i in range(7):
        t = i / 6
        k = (1 - t ** 1.7) * (0.80 + 0.27 * math.sin(math.pi * min(t * 1.4, 1)))
        rings.append(ring(0, h * t, 0, max(w * k, 0.0), max(d * k, 0.0), 10))
    g = loft(rings, c, SKIN)
    if inner:
        g += loft([ring(0, h * (0.08 + 0.66 * i / 5), d * 0.5 * (1 - i / 5 * 0.6), w * 0.66 * (1 - (i / 5) ** 1.7), d * 0.6 * (1 - (i / 5) ** 1.7), 8) for i in range(6)], inner, SKIN)
    return g


# ================================================================= WEAPONS (the grip at the origin, up along +Y)
def sword(L=0.95, w=0.085, c=STEEL, guard=GOLD, grip=LEATHER, curve=0.0, gw=0.22):
    g = Geo()
    rings = []
    for i in range(7):
        t = i / 6
        k = w * (1 if t < 0.82 else max(0.02, (1 - t) / 0.18))
        z = curve * t * t
        rings.append([V(-k, 0.16 + L * t, z), V(0, 0.16 + L * t, z - 0.028), V(k, 0.16 + L * t, z), V(0, 0.16 + L * t, z + 0.028)])
    g += loft(rings, c, METAL, cap0=True, cap1=True).oriented()
    g += rbox((0, 0.14, 0), (gw * 2, 0.07, 0.09), 0.025, guard, METAL)
    g += tube([(0, -0.14, 0), (0, 0.12, 0)], 0.042, 8, grip, SKIN)
    g += ball((0, -0.17, 0), 0.06, guard, METAL, 10, 7)
    return g


def axe(L=0.95, c=STEEL, wood=WOOD, two=False, s=1.0):
    g = tube([(0, -0.30, 0), (0, L - 0.25, 0)], 0.045, 8, wood, SKIN)
    p = [(0.03, 0.12), (0.20, 0.20), (0.40, 0.33), (0.47, 0.06), (0.44, -0.18), (0.34, -0.30), (0.18, -0.10), (0.03, -0.10)]
    for q in ((1, -1) if two else (1,)):
        g += plate([(q * x * s, y * s) for x, y in p], 0.045, c, METAL, 0.16, (q * 0.25 * s, 0)).move(0, L - 0.42, 0)
    g += rbox((0, L - 0.42, 0), (0.13, 0.26, 0.13), 0.03, rgb("6a7086"), METAL)
    return g


def hammer(L=0.85, c=STEEL, wood=WOOD, s=1.0, band=GOLD):
    g = tube([(0, -0.25, 0), (0, L - 0.2, 0)], 0.048, 8, wood, SKIN)
    g += rbox((0, L - 0.12, 0), (0.58 * s, 0.32 * s, 0.32 * s), 0.05, c, METAL)
    for q in (-1, 1):
        g += rbox((q * 0.20 * s, L - 0.12, 0), (0.07, 0.35 * s, 0.35 * s), 0.02, band, METAL)
    return g


def staff(L=1.35, c=WOOD, r=0.04, y0=-0.45):
    return tube([(0, y0, 0), (0.012, y0 + L * 0.5, 0), (0, y0 + L, 0)], [r, r * 0.92, r * 1.1], 8, c, SKIN)


def crystal(c, r=0.13, h=0.36, code=GLASS):
    return loft([ring(0, -h * 0.5, 0, 0.002, 0.002, 6), ring(0, -h * 0.12, 0, r, r, 6), ring(0, h * 0.12, 0, r * 0.92, r * 0.92, 6), ring(0, h * 0.5, 0, 0.002, 0.002, 6)], c, code)


def round_shield(r=0.42, c=rgb("3f7fe8"), rimc=GOLD, boss=GOLD):
    """Faces +Z."""
    g = lathe([(0.0, 0.10), (r * 0.5, 0.085), (r * 0.9, 0.03), (r * 0.9, -0.03), (0.0, -0.02)], 22, c, SKIN)
    g += torus((0, 0.01, 0), r * 0.93, 0.05, 22, 6, rimc, METAL)
    g += ball((0, 0.10, 0), (r * 0.27, r * 0.20, r * 0.27), boss, METAL, 14, 7)
    return g.oriented().rot(rx=90)


def skull(s=1.0, c=BONE, eyes_=INK, glow=False):
    g = ball((0, 0.04, 0), (0.20, 0.19, 0.20), c, SKIN, 16, 10)
    g += rbox((0, -0.13, 0.06), (0.21, 0.13, 0.18), 0.04, c, SKIN)
    for q in (-1, 1):
        g += ball((q * 0.08, 0.02, 0.165), (0.058, 0.064, 0.05), eyes_, GLOW if glow else SKIN, 9, 6)
        g += rbox((q * 0.045, -0.16, 0.152), (0.018, 0.07, 0.02), 0.004, INK, SKIN)
    g += rbox((0, -0.16, 0.152), (0.018, 0.07, 0.02), 0.004, INK, SKIN)
    g += ball((0, -0.05, 0.19), (0.025, 0.035, 0.025), INK, SKIN, 6, 4)
    return g.scale(s)


def flame(c0, c1, h=0.5, r=0.16, code=GLOW):
    g = Geo()
    for k, c, z in ((1.0, c0, 0), (0.62, c1, 0.06)):
        rr = []
        for i in range(8):
            t = i / 7
            q = r * k * math.sin(math.pi * min(1, 0.20 + t * 0.80)) ** 0.8 * (1 - t * 0.4)
            rr.append(ring(0.05 * math.sin(t * 5), t * h * k, z, max(q, 0.001), max(q * 0.7, 0.001), 10))
        g += loft(rr, c, code, cap0=True)
    return g


def hood(c, inner=INK, r=0.58, back=0.34, open_=0.40, tip=True):
    """A deep hood; the face is left open."""
    g = Geo()
    o = ball((0, 0.03, -0.05), (r, r * 0.98, r * 0.98), c, SKIN, 26, 15)
    if tip:
        o.deform(lambda v: V(v.x, v.y + max(0, -v.z - 0.1) * 0.16 - max(0, v.y - 0.3) * 0.10, v.z - max(0, v.y) ** 2 * back * 1.4))
    keep = lambda q: not (q.z > 0.12 and (q.x / open_) ** 2 + ((q.y + 0.03) / (open_ * 1.06)) ** 2 < 0.80)
    i = o.copy().scale(0.94).paint(inner, SKIN)
    o.f = [f for f in o.f if keep(o.fc(f[0]))]
    i.f = [(tuple(reversed(a)), b, k) for a, b, k in i.f if keep(i.fc(a) / 0.94)]
    g += o
    g += i
    g += torus((0, 0, 0), 1.0, 0.085, 26, 6, c, SKIN).scale(open_ * 0.98, 0.8, open_ * 1.04).rot(rx=90).move(0, -0.03, 0.375)
    return g


def tagged(a, part=0, piv=(0, 0, 0)):
    n = len(a["pos"])
    a["uv"] = np.tile(np.array([part, piv[0]], np.float32), (n, 1))
    a["uv1"] = np.tile(np.array([piv[1], piv[2]], np.float32), (n, 1))
    return a


def join(parts):
    res = {q: np.concatenate([p[q] for p in parts]) for q in ("pos", "nrm", "col", "uv", "uv1")}
    base, tri = 0, []
    for p in parts:
        tri.append(p["tri"] + base)
        base += len(p["pos"])
    res["tri"] = np.concatenate(tri)
    return res


def ao_with(g, bvh, dist, strength, ground=0.0):
    out = []
    dirs = G._DIRS[::2]
    for p, n in zip(g.v, vertex_normals(g)):
        q = V(0, 0, 1).rotation_difference(n)
        o = p + n * 0.012
        hit = 0.0
        for d in dirs:
            w = q @ d
            loc, _, _, dd = bvh.ray_cast(o, w, dist)
            if loc is not None:
                hit += 1.0 - (dd / dist) ** 2 * 0.6
            elif w.y < -0.05 and ground is not None:
                t = (o.y - ground) / -w.y
                if 0 <= t < dist:
                    hit += 1.0 - (t / dist) ** 2 * 0.6
        out.append(1.0 - strength * hit / len(dirs))
    return out

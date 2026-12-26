"""Arenas: the floor becomes a picture (Cycles, straight from above), the walls and the scenery stay models.
Game space: x to the right, z towards the player (z = -y of src/data/arenas_db.lua), y up."""
import math
import random
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise as mnoise
from mathutils.geometry import tessellate_polygon

from geo import *  # noqa: F403
import geo as G
import look

W, H = 11.0, 18.0   # half size of the floor picture
PX = 48             # pixels in a unit


# ================================================================= DATA OF THE GAME
def load_walls():
    """Walls and things as the game knows them: tools/arenas.lua writes them down."""
    import json
    return json.load(open(os.path.join(REPO, "tools", "blender", "arenas.json"), encoding="utf-8"))


# ===================================================================== PLANE GEOMETRY
def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def clip(subject, cell):
    """Part of a polygon inside a convex cell; both are lists of (x, z)."""
    out = list(subject)
    if area(cell) < 0:
        cell = cell[::-1]
    for a, b in zip(cell, cell[1:] + cell[:1]):
        ex, ez = b[0] - a[0], b[1] - a[1]
        src, out = out, []
        if not src:
            break
        side = [ex * (p[1] - a[1]) - ez * (p[0] - a[0]) for p in src]
        for i, p in enumerate(src):
            q, sp, sq = src[i - 1], side[i], side[i - 1]
            if (sp >= 0) != (sq >= 0):
                t = sq / (sq - sp)
                out.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
            if sp >= 0:
                out.append(p)
    res = []
    for p in out:
        if not res or abs(p[0] - res[-1][0]) + abs(p[1] - res[-1][1]) > 1e-4:
            res.append(p)
    if len(res) > 1 and abs(res[0][0] - res[-1][0]) + abs(res[0][1] - res[-1][1]) < 1e-4:
        res.pop()
    return res


def shrink(cell, d):
    """A convex cell made smaller by d on every side."""
    if area(cell) < 0:
        cell = cell[::-1]
    out = cell
    n = len(cell)
    lines = []
    for i in range(n):
        a, b = cell[i], cell[(i + 1) % n]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1e-6:
            continue
        nx, nz = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        lines.append(((a[0] + nx * d, a[1] + nz * d), (b[0] + nx * d, b[1] + nz * d), nx, nz))
    for a, b, nx, nz in lines:
        far = 100
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz)
        dx, dz = dx / l, dz / l
        out = clip(out, [(a[0] - dx * far, a[1] - dz * far), (a[0] + dx * far, a[1] + dz * far), (a[0] + dx * far + nx * far, a[1] + dz * far + nz * far), (a[0] - dx * far + nx * far, a[1] - dz * far + nz * far)])
        if len(out) < 3:
            return []
    return out


def flat(poly, y, color, code=MATTE, holes=()):
    """A flat polygon, seen from above, with holes."""
    loops = [[Vector((x, z, 0)) for x, z in p] for p in (poly, *holes)]
    pts = [p for l in loops for p in l]
    g = Geo()
    g.v = [V(p.x, y, p.y) for p in pts]
    for t in tessellate_polygon(loops):
        a, b, c = (pts[i] for i in t)
        up = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        g.f.append((tuple(t) if up < 0 else tuple(reversed(t)), color, code))
    return g


def slab(poly, y0, y1, color, code=MATTE, bevel=0.05, side=None):
    """A stone of any shape: polygon (x, z), bevelled on top."""
    if len(poly) < 3:
        return Geo()
    if area(poly) < 0:
        poly = poly[::-1]
    cx, cz = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    r = max(0.05, min(math.hypot(p[0] - cx, p[1] - cz) for p in poly))
    k = max(0.3, 1 - bevel / r)
    top = [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in poly]
    g, n = Geo(), len(poly)
    g.v = [V(x, y0, z) for x, z in poly] + [V(x, y1 - bevel * 0.6, z) for x, z in poly] + [V(x, y1, z) for x, z in top]
    for lo, c in ((0, side or color), (n, color)):
        for i in range(n):
            j = (i + 1) % n
            g.f.append(((lo + j, lo + i, lo + i + n, lo + j + n), c, code))
    t = flat(top, y1, color, code)
    b = len(g.v)
    g.v += t.v
    g.f += [(tuple(i + b for i in f), c, q) for f, c, q in t.f]
    return g


def pave(poly, cells, color, gap=0.06, y=0.0, h=0.25, code=MATTE, bevel=0.05, jitter=0.0, seed=1):
    """Stones over the whole polygon. color: a colour or fn(rnd, x, z)."""
    rnd = random.Random(seed)
    g = Geo()
    for c in cells:
        q = shrink(c, gap / 2)
        if len(q) < 3:
            continue
        p = clip(poly, q)
        if len(p) < 3 or abs(area(p)) < 0.02:
            continue
        x, z = sum(a[0] for a in p) / len(p), sum(a[1] for a in p) / len(p)
        col = color(rnd, x, z) if callable(color) else color
        if col is None:
            continue
        g += slab(p, y - h, y + rnd.uniform(-jitter, jitter), col, code, bevel)
    return g


def grid(w, d, brick=0.0, rot=0.0, R=22.0, off=(0, 0)):
    """Rectangles w x d; brick: the shift of every other row, a share of w."""
    out = []
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    n, m = int(R / w) + 2, int(R / d) + 2
    for j in range(-m, m + 1):
        for i in range(-n, n + 1):
            x, z = (i + (brick if j % 2 else 0)) * w + off[0], j * d + off[1]
            out.append([(c * a - s * b, s * a + c * b) for a, b in ((x - w / 2, z - d / 2), (x + w / 2, z - d / 2), (x + w / 2, z + d / 2), (x - w / 2, z + d / 2))])
    return out


def planks(w, L, seed=1, R=22.0, along="z"):
    rnd = random.Random(seed)
    out = []
    n = int(R / w) + 1
    for i in range(-n, n + 1):
        t = -R + rnd.uniform(-L, 0)
        while t < R:
            l = L * rnd.uniform(0.7, 1.3)
            a = [(i * w - w / 2, t), (i * w + w / 2, t), (i * w + w / 2, t + l), (i * w - w / 2, t + l)]
            out.append(a if along == "z" else [(z, x) for x, z in a])
            t += l
    return out


def hexes(r, R=22.0):
    out = []
    dx, dz = r * math.sqrt(3), r * 1.5
    for j in range(-int(R / dz) - 1, int(R / dz) + 2):
        for i in range(-int(R / dx) - 1, int(R / dx) + 2):
            x, z = (i + (0.5 if j % 2 else 0)) * dx, j * dz
            out.append([(x + r * math.sin(math.radians(60 * k)), z + r * math.cos(math.radians(60 * k))) for k in range(6)])
    return out


def rings(radii, counts, seed=0, sx=1.0, sz=1.0):
    """Stones laid in circles."""
    out = []
    rnd = random.Random(seed)
    for (r0, r1), n in zip(zip(radii, radii[1:]), counts):
        o = rnd.random()
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + o) / n, 2 * math.pi * (i + 1 + o) / n
            k = 1 / math.cos((a1 - a0) / 2)
            m = (a0 + a1) / 2
            c = [(math.sin(a0) * r0, math.cos(a0) * r0), (math.sin(a1) * r0, math.cos(a1) * r0), (math.sin(a1) * r1, math.cos(a1) * r1), (math.sin(m) * r1 * k, math.cos(m) * r1 * k), (math.sin(a0) * r1, math.cos(a0) * r1)]
            if r0 < 0.01:
                c = c[1:]
            out.append([(x * sx, z * sz) for x, z in c])
    return out


def cobbles(size, seed=1, X=12.0, Z=19.0, relax=0.55):
    """Stones of irregular shape."""
    rnd = random.Random(seed)
    nx, nz = int(2 * X / size) + 1, int(2 * Z / size) + 1
    pt = {}
    for j in range(nz + 1):
        for i in range(nx + 1):
            pt[i, j] = (-X + (i + (0.5 if j % 2 else 0) + rnd.uniform(-1, 1) * 0.5 * relax) * size, -Z + (j + rnd.uniform(-1, 1) * 0.5 * relax) * size)
    out = []
    for (i, j), p in pt.items():
        c = [(p[0] - size * 1.4, p[1] - size * 1.4), (p[0] + size * 1.4, p[1] - size * 1.4), (p[0] + size * 1.4, p[1] + size * 1.4), (p[0] - size * 1.4, p[1] + size * 1.4)]
        for a in range(-2, 3):
            for b in range(-2, 3):
                q = pt.get((i + a, j + b))
                if q is None or q is p:
                    continue
                mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                nx_, nz_ = p[0] - q[0], p[1] - q[1]
                l = math.hypot(nx_, nz_)
                nx_, nz_ = nx_ / l, nz_ / l
                tx, tz = -nz_, nx_
                f = 50
                c = clip(c, [(mx - tx * f, mz - tz * f), (mx + tx * f, mz + tz * f), (mx + tx * f + nx_ * f, mz + tz * f + nz_ * f), (mx - tx * f + nx_ * f, mz - tz * f + nz_ * f)])
                if len(c) < 3:
                    break
            if len(c) < 3:
                break
        if len(c) >= 3:
            out.append(c)
    return out


# ============================================================================ ARENA
class Arena:
    def __init__(self, id_, data):
        self.id, self.data = id_, data
        w = data["walls"]
        self.poly = [(w[i], -w[i + 1]) for i in range(0, len(w), 2)]     # (x, z)
        self.kinds = [data["edges"].get(str(i + 1), data.get("wall") or {}).get("kind") for i in range(len(self.poly))]
        self.floor, self.solid = Geo(), Geo()
        self.sun, self.power, self.sun_color = (-0.45, 0.80, 0.42), 3.4, (1.0, 0.95, 0.85)
        self.sky = ((0.55, 0.75, 1.0), (1.0, 0.98, 0.95))
        self.sky_power = 0.95
        self.bump = 0.25
        self.grain = 0.10
        self.lamps = []
        s = 1 if area(self.poly) > 0 else -1
        n = len(self.poly)
        self.edges = []
        for i in range(n):
            a, b = self.poly[i], self.poly[(i + 1) % n]
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            tx, tz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            self.edges.append(dict(a=a, b=b, l=l, t=(tx, tz), n=(tz * s, -tx * s), kind=self.kinds[i]))  # n: outwards
        self.miter = []
        for i in range(n):
            p, q = self.edges[i - 1]["n"], self.edges[i]["n"]
            mx, mz = p[0] + q[0], p[1] + q[1]
            k = 2 / max(0.5, mx * mx + mz * mz)
            self.miter.append((mx * k, mz * k))

    def out(self, d):
        """The polygon of the walls moved outwards by d."""
        return [(p[0] + m[0] * d, p[1] + m[1] * d) for p, m in zip(self.poly, self.miter)]

    def sweep(self, profile, color, code=SKIN, skip=("gap",), only=None):
        """A wall: profile = [(distance outwards, height), ...] from the inside bottom over the top to the outside."""
        g = Geo()
        n = len(self.poly)
        for i in range(n):
            k = self.kinds[i]
            if (only and k not in only) or (not only and k in skip):
                continue
            j = (i + 1) % n
            col = color(i, self.edges[i]) if callable(color) else color
            row = []
            for q in (i, j):
                p, m = self.poly[q], self.miter[q]
                row.append([V(p[0] + m[0] * d, y, p[1] + m[1] * d) for d, y in profile])
            q = Geo()
            q.v = row[0] + row[1]
            c = len(profile)
            for r in range(c - 1):
                cc = col[r] if isinstance(col, list) else col
                q.f.append(((r, r + 1, c + r + 1, c + r), cc, code))
            q.f.append((tuple(range(c)), col[0] if isinstance(col, list) else col, code))
            q.f.append((tuple(range(2 * c - 1, c - 1, -1)), col[0] if isinstance(col, list) else col, code))
            # outwards from the solid
            fn = (q.v[1] - q.v[0]).cross(q.v[c] - q.v[0])
            nx, nz = self.edges[i]["n"]
            if fn.x * nx + fn.z * nz > 0:
                q.f = [(tuple(reversed(f)), a, b) for f, a, b in q.f]
            g += q
        return g

    def along(self, step, d=0.0, skip=("gap",), only=None, start=0.5):
        """Points along the walls: (x, z, angle to look outwards, number of the edge, place on it 0..1)."""
        for i, e in enumerate(self.edges):
            k = e["kind"]
            if (only and k not in only) or (not only and k in skip):
                continue
            n = max(1, round(e["l"] / step))
            for j in range(n):
                t = (j + start) / n
                x, z = lerp(e["a"][0], e["b"][0], t) + e["n"][0] * d, lerp(e["a"][1], e["b"][1], t) + e["n"][1] * d
                yield x, z, math.degrees(math.atan2(e["n"][0], e["n"][1])), i, t

    def outside(self, x, z, d=0.0):
        """Is the point further than d from the walls outside?"""
        c, best = False, 1e9
        n = len(self.poly)
        for i in range(n):
            (x1, z1), (x2, z2) = self.poly[i], self.poly[(i + 1) % n]
            if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
                c = not c
            t = clamp(((x - x1) * (x2 - x1) + (z - z1) * (z2 - z1)) / ((x2 - x1) ** 2 + (z2 - z1) ** 2))
            best = min(best, math.hypot(x - x1 - (x2 - x1) * t, z - z1 - (z2 - z1) * t))
        return (not c) and best > d

    def scatter(self, n, d0, d1, seed=1, gap=1.0, X=W, Z=H):
        """Free places around the walls between the distances d0 and d1."""
        rnd = random.Random(seed)
        got = []
        for _ in range(n * 40):
            if len(got) >= n:
                break
            x, z = rnd.uniform(-X, X), rnd.uniform(-Z, Z)
            if self.outside(x, z, d0) and not self.outside(x, z, d1) and all((x - a) ** 2 + (z - b) ** 2 > gap * gap for a, b in got):
                got.append((x, z))
        return got

    def ground(self, color, y=0.0, code=MATTE, d=0.0, X=W + 3, Z=H + 3):
        """Everything around the arena."""
        return flat([(-X, -Z), (X, -Z), (X, Z), (-X, Z)], y, color, code, [self.out(d)])

    def zones(self, kind):
        return [t for t in self.data["things"] if t["t"] == "zone" and t.get("kind") == kind]


def put(g, x, z, yaw=0.0, s=1.0, y=0.0):
    """A copy of a prop at the place."""
    q = g.copy()
    if s != 1.0:
        q.scale(s)
    return q.rot(ry=yaw).move(x, y, z)


def simplify(g, step=0.02):
    return g


# ============================================================================ PICTURES
def ground_material(a):
    m = look.material(name="ground")
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = N("ShaderNodeTexCoord")
    n1, n2 = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.9, 5
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 9.0, 6
    for n in (n1, n2):
        L(tc.outputs["Object"], n.inputs["Vector"])
    old = bs.inputs["Base Color"].links[0].from_socket
    mul = N("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs["Factor"].default_value = 1
    mr = N("ShaderNodeMapRange")
    ad = N("ShaderNodeMath")
    ad.operation = "ADD"
    L(n1.outputs["Fac"], ad.inputs[0])
    L(n2.outputs["Fac"], ad.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.6, 1.4
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - a.grain * 2, 1 + a.grain
    L(ad.outputs[0], mr.inputs["Value"])
    L(old, mul.inputs[6])
    L(mr.outputs[0], mul.inputs[7])
    L(mul.outputs[2], bs.inputs["Base Color"])
    b = N("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = a.bump, 0.06
    L(n2.outputs["Fac"], b.inputs["Height"])
    L(b.outputs[0], bs.inputs["Normal"])
    return m


def scene(a, w, h, samples, things=None):
    sc = look.scene(w, h, samples, sky=a.sky, sun=a.sun, power=a.power, transparent=False)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.color = a.sun_color
            o.data.angle = math.radians(9)
    for n in sc.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs[1].default_value = a.sky_power
    f = look.obj("floor", arrays(a.floor, 40), ground_material(a))
    s = look.obj("solid", arrays(a.solid, 44), look.material(name="solid"))
    for x, y, z, col, p, r in a.lamps:
        L = bpy.data.lights.new("lamp", "POINT")
        L.color, L.energy, L.shadow_soft_size = col, p, r
        o = bpy.data.objects.new("lamp", L)
        o.location = g2b((x, y, z))
        sc.collection.objects.link(o)
    return sc, f, s


def shoot_floor(a, path, samples=48, px=PX):
    """The picture of the floor: walls throw shadows and light but are not seen themselves."""
    w, h = int(2 * W * px), int(2 * H * px)
    sc, f, s = scene(a, w, h, samples)
    s.visible_camera = False
    c = bpy.data.cameras.new("top")
    c.type, c.ortho_scale = "ORTHO", 2 * H
    o = bpy.data.objects.new("top", c)
    o.location = (0, 0, 40)
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.filepath = path
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    bpy.ops.render.render(write_still=True)


def shoot_view(a, path, w=540, h=960, samples=24, tilt=56, heroes=(), wide=False):
    """A picture from the camera of the game, for a look at the whole."""
    sc, f, s = scene(a, w, h, samples)
    for i, (arr, x, z, team) in enumerate(heroes):
        look.obj("h%d" % i, arr, look.material(rgb("3a8cff" if team == 1 else "ff4a5e"), rgb("e8ecf8"), "t%d" % i), mat(x, 0, z, 14))
    t = math.radians(tilt)
    d = 38 if not wide else 26
    e = V(0, math.sin(t) * d, math.cos(t) * d + (0.6 if not wide else 0))
    cam = look.camera(sc, tuple(e), (0, 0, 0.6), fov=30)
    cam.data.sensor_fit = "HORIZONTAL" if not wide else "VERTICAL"
    cam.data.angle = math.radians(21.5 if not wide else 29)
    look.render(sc, path)

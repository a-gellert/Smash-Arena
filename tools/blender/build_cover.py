"""blender -b --factory-startup --python tools/blender/build_cover.py -- [wide square tall icon] [--draft]
Pictures for the store without any text -> dist/store_raw/*.png (transparent sky). The covers are put together by tools/gen_store.js."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *  # noqa: E402,F403
import look  # noqa: E402
import things as T  # noqa: E402
from build_heroes import LIST  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
only = [a for a in args if not a.startswith("--")]
draft = "--draft" in args
OUT = os.path.join(REPO, "dist", "store_raw")
os.makedirs(OUT, exist_ok=True)
MAKE = dict(LIST)
B, R = "3a8cff", "ff3f56"


def yard(back=26):
    """The floor of the training yard with its lines, the walls of the two teams at the sides."""
    g = Geo()
    n = 9
    for i in range(-n, n + 1):
        for k in range(-back // 2, 6):
            c = [rgb("dd9c56"), rgb("cf8b46"), rgb("e6ab66")][(i * 7 + k * 5) % 3]
            g += rbox((i * 2.0, -0.10, k * 2.0), (1.985, 0.2, 1.985), 0.03, c, SKIN)
    return g


# name, team, x, y, z, yaw, pitch, roll, scale: the face looks to +Z, the camera stands there
SHOTS = {
    "wide": dict(size=(1920, 1080), eye=(0, 3.3, 12.6), at=(0, 2.75, 0), fov=60, crew=[
        ("viking", B, -0.75, 0.75, 4.3, 16, -18, -13, 1.35),
        ("dragon", R, 4.0, 0.0, 0.6, -24, 0, 0, 1.75), ("tank", R, 1.95, 0.75, 3.7, -34, -24, -28, 0.95),
        ("paladin", B, -4.3, 0, 2.9, 26, 0, 0, 1.2), ("ice_mage", B, -6.6, 0, 0.8, 34, 0, 0, 1.3), ("king", B, -2.9, 0, -1.4, 18, 0, 0, 1.3), ("robot", B, -5.0, 0, -3.0, 24, 0, 0, 1.3),
        ("ninja", R, 6.3, 0.9, 3.4, -40, 18, 24, 1.0), ("jester", R, 1.2, 0, -2.0, -8, 0, 0, 1.3), ("slime", R, 7.2, 0, -0.3, -32, 0, 0, 1.2), ("witch", R, 6.6, 0, -4.2, -24, 0, 0, 1.3)], drum=(-0.6, -5.6)),
    "square": dict(size=(1200, 1200), eye=(0, 3.4, 13.0), at=(0, 2.95, 0), fov=44, crew=[
        ("viking", B, -0.75, 0.75, 4.3, 14, -18, -13, 1.4),
        ("dragon", R, 2.5, 0.0, 0.2, -20, 0, 0, 1.75), ("tank", R, 2.2, 0.7, 4.0, -34, -22, -28, 0.95),
        ("paladin", B, -3.2, 0, 2.0, 26, 0, 0, 1.15), ("ice_mage", B, -4.2, 0, -1.4, 28, 0, 0, 1.3), ("king", B, -1.5, 0, -2.0, 14, 0, 0, 1.3), ("jester", R, 5.2, 0, -2.4, -24, 0, 0, 1.2)], drum=(0.6, -6.5)),
    "tall": dict(size=(1080, 1920), eye=(0, 4.4, 17.5), at=(0, 3.1, 0), fov=46, crew=[
        ("viking", B, -0.5, 1.0, 6.0, 12, -18, -12, 1.5),
        ("dragon", R, 1.6, 0.5, 0.8, -16, 0, 0, 1.95), ("tank", R, 2.1, 0.5, 5.6, -34, -22, -28, 0.95),
        ("paladin", B, -2.6, 0, 3.4, 24, 0, 0, 1.2), ("ice_mage", B, -3.3, 0, -0.6, 26, 0, 0, 1.4), ("king", B, -1.2, 0, -2.2, 10, 0, 0, 1.45), ("ninja", R, -2.5, 4.3, 0.5, 24, 16, -22, 1.1), ("slime", R, 3.6, 0, 2.6, -30, 0, 0, 0.9)], drum=(0.4, -7.5)),
    "icon": dict(size=(1024, 1024), eye=(0, 2.35, 7.4), at=(0.02, 1.52, 0), fov=22, bare=True, crew=[("berserker", B, 0.0, 0.0, 0.0, 12, -10, -9, 1.12)]),
}

for name, q in SHOTS.items():
    if only and name not in only:
        continue
    w, h = q["size"]
    k = 0.5 if draft else 1.0
    sc = look.scene(int(w * k), int(h * k), 24 if draft else 110, transparent=True, sun=(-0.55, 0.75, 0.62), power=4.2)
    mats = {t: look.material(rgb(t), rgb("ffd23a"), "t" + t) for t in (B, R)}
    if not q.get("bare"):
        look.obj("yard", arrays(yard(), 40), mats[B])
    if "drum" in q:
        look.obj("drum", T.pack(T.bumper()), mats[R], mat(q["drum"][0], 0, q["drum"][1], 0, 1.25))
    for key, team, x, y, z, yaw, pitch, roll, s in q["crew"]:
        look.obj(key, MAKE[key]().pack(limit=99999), mats[team], mat(x, y, z, yaw, s, pitch, roll))
    look.camera(sc, q["eye"], q["at"], fov=q["fov"])
    look.render(sc, os.path.join(OUT, name + ".png"))
    print("COVER", name, flush=True)

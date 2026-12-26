"""blender -b --factory-startup --python tools/blender/build_things.py -- [names] [--preview=file.png]
Things of the arenas -> Smash Arena/art/models/things/*.glb"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *  # noqa: E402,F403
import things as T  # noqa: E402
import heroes_c  # noqa: E402
from build_heroes import model_file, sheet  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in args if a.startswith("--"))
only = [a for a in args if not a.startswith("--")]
ART = os.path.join(ROOT, "art", "models", "things")
os.makedirs(ART, exist_ok=True)
packs = {}
GLASS = ("bubble",)
for name, fn in T.LIST + [("frog", None)]:
    if only and name not in only:
        continue
    a = packs[name] = heroes_c.frog() if name == "frog" else T.pack(fn())
    if name in GLASS:
        a["col"][:, :3], a["col"][:, 3] = 1.0, 0.0  # alpha: how solid the glass is
    write_glb(os.path.join(ART, name + ".glb"), [(name, a)], step=1 / 1024)
    model_file(os.path.join(ART, name + ".model"), "/art/models/things/%s.glb" % name, "/art/materials/%s.material" % ("glass" if name in GLASS else "hero" if name == "frog" else "thing"))
    print("MODEL %s: %d verts, %d tris" % (name, len(a["pos"]), len(a["tri"])), flush=True)
if not only or "plane" in only:
    # a square from -1 to 1 for the floor and for the flat shaders; the picture lies as it is seen from above
    q = np.array([[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1]], np.float32)
    a = {"pos": q, "nrm": np.tile(np.array([0, 1, 0], np.float32), (4, 1)), "col": np.ones((4, 4), np.float32), "uv": np.stack([q[:, 0] * 0.5 + 0.5, q[:, 2] * 0.5 + 0.5], -1), "uv1": np.zeros((4, 2), np.float32), "tri": np.array([[0, 2, 1], [0, 3, 2]])}
    write_glb(os.path.join(ART, "plane.glb"), [("plane", a)], step=1 / 1024)
    for name, mat in (("disc", "disc"), ("light", "light"), ("shadow", "shadow"), ("back", "back")):
        model_file(os.path.join(ART, name + ".model"), "/art/models/things/plane.glb", "/art/materials/%s.material" % mat)
if "preview" in opt:
    sheet(opt["preview"], packs, 14, 48, 9, 230)

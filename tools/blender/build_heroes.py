"""blender -b --factory-startup --python tools/blender/build_heroes.py -- [names] [--preview=file.png] [--angle=20] [--tilt=52] [--dry]
Heroes -> Smash Arena/art/models/heroes/*.glb. The preview is a Cycles picture from the camera of the game."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import *  # noqa: E402,F403
import look  # noqa: E402

ART = os.path.join(ROOT, "art", "models", "heroes")
LIST = []
for m in ("heroes_a", "heroes_b", "heroes_c"):
    try:
        LIST += importlib.import_module(m).LIST
    except ModuleNotFoundError as e:
        if m not in str(e):
            raise


def model_file(path, glb, material):
    open(path, "w", newline="\n").write('mesh: "%s"\nname: "{{NAME}}"\nmaterials {\n  name: "default"\n  material: "%s"\n}\n' % (glb, material))


def sheet(path, packs, angle, tilt, cols=6, px=330, team=("3a8cff", "ff4a5e"), stand_="ffd23a"):
    n = len(packs)
    cols = min(cols, n)
    rows = (n + cols - 1) // cols
    sc = look.scene(px * cols, int(px * 1.12) * rows, 20, transparent=False)
    mats = [look.material(rgb(t), rgb(stand_), "t" + t) for t in team]
    t = math.radians(tilt)
    up = V(0, math.cos(t), -math.sin(t))  # up on the screen
    for i, (name, a) in enumerate(packs.items()):
        o = up * (-(i // cols) * 2.9)
        look.obj(name, a, mats[i % 2], mat((i % cols - (cols - 1) / 2) * 2.6, o.y, o.z, angle))
    mid = up * (-(rows - 1) * 1.45) + V(0, 0.95, 0)
    e = mid + V(0, math.sin(t), math.cos(t)) * 30
    look.camera(sc, tuple(e), tuple(mid), ortho=2.6 * cols if px * cols >= int(px * 1.12) * rows else 2.6 * 1.12 * rows)
    look.render(sc, path)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in args if a.startswith("--"))
    only = [a for a in args if not a.startswith("--")]
    os.makedirs(ART, exist_ok=True)
    packs = {}
    for name, fn in LIST:
        if only and name not in only:
            continue
        a = packs[name] = tidy(fn().pack())
        if "dry" not in opt:
            write_glb(os.path.join(ART, name + ".glb"), [(name, a)], step=1 / 512)
            model_file(os.path.join(ART, name + ".model"), "/art/models/heroes/%s.glb" % name, "/art/materials/hero.material")
        print("MODEL %s: %d verts, %d tris" % (name, len(a["pos"]), len(a["tri"])), flush=True)
    if "preview" in opt:
        sheet(opt["preview"], packs, float(opt.get("angle", 18)), float(opt.get("tilt", 52)), int(opt.get("cols", 6)), int(opt.get("px", 330)))


if __name__ == "__main__":
    main()

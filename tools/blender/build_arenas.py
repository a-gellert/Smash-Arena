"""blender -b --factory-startup --python tools/blender/build_arenas.py -- [names] [--view=dir] [--floor] [--model] [--samples=48]
The floor of an arena -> Smash Arena/art/arenas/<id>.jpg, walls and scenery -> art/models/arenas/<id>.glb"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import arena_kit as K  # noqa: E402
from geo import *  # noqa: E402,F403
from figure import ao_with, join, tagged  # noqa: E402

LIST = {}
for m in ("arenas_a", "arenas_b"):
    try:
        LIST.update(importlib.import_module(m).LIST)
    except ModuleNotFoundError as e:
        if m not in str(e):
            raise


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in args if a.startswith("--"))
    only = [a for a in args if not a.startswith("--")]
    data = K.load_walls()
    for name, fn in LIST.items():
        if only and name not in only:
            continue
        a = fn(data[name])
        a.solid.oriented()
        print("ARENA %s: floor %d tris, solid %d tris" % (name, a.floor.tris(), a.solid.tris()), flush=True)
        if "view" in opt:
            heroes = []
            if "heroes" in opt:
                import heroes_a, heroes_b, heroes_c
                fig = dict(heroes_a.LIST + heroes_b.LIST + heroes_c.LIST)
                for i, h in enumerate(("paladin", "ninja", "dragon", "cook")):
                    x, z = ((0, 7.4), (-3.0, 5.8), (3.0, 5.8), (0.6, 3.2))[i]
                    heroes.append((fig[h]().pack(), x, z, 1))
                for i, h in enumerate(("witch", "viking", "robot")):
                    x, z = ((0, -7.4), (-3.0, -5.8), (3.0, -5.8))[i]
                    heroes.append((fig[h]().pack(), x, z, 2))
            K.shoot_view(a, os.path.join(opt["view"], "arena_%s.png" % name), heroes=heroes, samples=int(opt.get("samples", 20)))
        if "floor" in opt:
            os.makedirs(os.path.join(ROOT, "art", "arenas"), exist_ok=True)
            K.shoot_floor(a, os.path.join(ROOT, "art", "arenas", name + ".jpg"), int(opt.get("samples", 48)))
        if "model" in opt:
            g = a.solid
            m = tagged(arrays(g, 44, ao_with(g, bvh_of([g, a.floor]), 0.9, 0.62, None)))
            path = os.path.join(ROOT, "art", "models", "arenas")
            os.makedirs(path, exist_ok=True)
            write_glb(os.path.join(path, name + ".glb"), [(name, dict(pos=m["pos"], nrm=m["nrm"], col=m["col"], tri=m["tri"]))], step=1 / 256)
            open(os.path.join(path, name + ".model"), "w", newline="\n").write('mesh: "/art/models/arenas/%s.glb"\nname: "{{NAME}}"\nmaterials {\n  name: "default"\n  material: "/art/materials/solid.material"\n}\n' % name)
            print("MODEL %s: %d verts" % (name, len(m["pos"])), flush=True)


if __name__ == "__main__":
    main()

"""One game object per model and objects with factories for all of them: python -B tools/objects.py
-> Smash Arena/art/objects/*.go, app/objects.go (heroes and things), app/arenas.go (proxies of the packs: arenas and music of battles, see src/view/packs.lua)"""
import glob
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Smash Arena"))
os.makedirs(os.path.join(ROOT, "art", "objects"), exist_ok=True)
open(os.path.join(ROOT, "art", "models", "things", "floor.model"), "w", newline="\n").write(
    'mesh: "/art/models/things/plane.glb"\nname: "{{NAME}}"\nmaterials {\n  name: "default"\n  material: "/art/materials/floor.material"\n  textures {\n    sampler: "tex0"\n    texture: "/art/materials/blank.png"\n  }\n}\n')


def go(folder, name, script=""):
    open(os.path.join(ROOT, "art", "objects", name + ".go"), "w", newline="\n").write('components {\n  id: "m"\n  component: "/art/models/%s/%s.model"\n}\n' % (folder, name))


def factories(names, extra=""):
    return "".join('embedded_components {\n  id: "%s"\n  type: "factory"\n  data: "prototype: \\"/art/objects/%s.go\\"\\n"\n  "%s"\n}\n' % (n, n, extra) for n in names)


def names(folder):
    return sorted(os.path.basename(p)[:-6] for p in glob.glob(os.path.join(ROOT, "art", "models", folder, "*.model")))


things = []
for f in ("heroes", "things"):
    for n in names(f):
        go(f, n)
        things.append(n)
open(os.path.join(ROOT, "app", "objects.go"), "w", newline="\n").write(factories(things))

# What is not needed at once is a collection behind a proxy: the build takes it out of the main archive (tools/build.py)
BASE = ("training",)
MUSIC = ("music_battle", "music_dark", "music_neon")
packs = os.path.join(ROOT, "app", "packs")
os.makedirs(packs, exist_ok=True)
proxies = ""
for n in names("arenas") + list(MUSIC):
    if n in MUSIC:
        body = 'components {\n  id: "s"\n  component: "/art/audio/%s.sound"\n}\n' % n
    else:
        body = 'components {\n  id: "m"\n  component: "/art/models/arenas/%s.model"\n}\ncomponents {\n  id: "place"\n  component: "/app/place.script"\n}\n' % n
        if n not in things and os.path.exists(os.path.join(ROOT, "art", "objects", n + ".go")):
            os.remove(os.path.join(ROOT, "art", "objects", n + ".go"))
    open(os.path.join(packs, n + ".go"), "w", newline="\n").write(body)
    open(os.path.join(packs, n + ".collection"), "w", newline="\n").write('name: "p_%s"\ninstances {\n  id: "a"\n  prototype: "/app/packs/%s.go"\n}\nscale_along_z: 0\n' % (n, n))
    proxies += 'embedded_components {\n  id: "%s"\n  type: "collectionproxy"\n  data: "collection: \\"/app/packs/%s.collection\\"\\n"\n  %s""\n}\n' % (n, n, "" if n in BASE else '"exclude: true\\n"\n  ')
open(os.path.join(ROOT, "app", "arenas.go"), "w", newline="\n").write(proxies)
print(len(things), "things,", len(names("arenas")), "arenas")

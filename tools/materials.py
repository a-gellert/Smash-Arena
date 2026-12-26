"""Materials of the game: python -B tools/materials.py -> art/materials/*.material"""
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Smash Arena", "art", "materials")
VEC = {
    "time": (0, 1, 0, 0), "sun_dir": (-0.45, 0.72, 0.53, 0), "sun_color": (1, 0.93, 0.80, 1), "sky_top": (0.10, 0.30, 0.85, 1), "sky_mid": (0.45, 0.72, 1, 1),
    "back": (0.2, 0.3, 0.5, 1), "amb_sky": (0.62, 0.74, 1, 0.22), "amb_ground": (0.56, 0.48, 0.46, 1),
}


def const(kind, name):
    if name in ("mtx_view", "mtx_proj"):
        return '%s_constants {\n  name: "%s"\n  type: CONSTANT_TYPE_%s\n}\n' % (kind, name, name[4:].upper().replace("PROJ", "PROJECTION"))
    return '%s_constants {\n  name: "%s"\n  type: CONSTANT_TYPE_USER\n  value {\n    x: %g\n    y: %g\n    z: %g\n    w: %g\n  }\n}\n' % ((kind, name) + tuple(VEC[name]))


def attr(name, v):
    return ('attributes {\n  name: "%s"\n  semantic_type: SEMANTIC_TYPE_NONE\n  double_values {\n%s  }\n  data_type: TYPE_FLOAT\n  vector_type: VECTOR_TYPE_VEC4\n'
            '  step_function: VERTEX_STEP_FUNCTION_INSTANCE\n}\n') % (name, "".join("    v: %g\n" % q for q in v))


def material(name, tag, vp, fp, vs, fs, attrs, sampler=None):
    s = 'name: "%s"\ntags: "%s"\nvertex_program: "/art/materials/%s.vp"\nfragment_program: "/art/materials/%s.fp"\nvertex_space: VERTEX_SPACE_LOCAL\n' % (name, tag, vp, fp)
    s += "".join(const("vertex", n) for n in vs) + "".join(const("fragment", n) for n in fs)
    if sampler:
        s += 'samplers {\n  name: "%s"\n  wrap_u: WRAP_MODE_CLAMP_TO_EDGE\n  wrap_v: WRAP_MODE_CLAMP_TO_EDGE\n  filter_min: FILTER_MODE_MIN_LINEAR\n  filter_mag: FILTER_MODE_MAG_LINEAR\n}\n' % sampler
    s += "".join(attr(n, v) for n, v in attrs)
    open(os.path.join(ROOT, name + ".material"), "w", newline="\n").write(s)


CAM = ["mtx_view", "mtx_proj"]
LIT = ["sun_dir", "sun_color", "sky_top", "sky_mid", "back", "amb_sky", "amb_ground"]
P = [("paint1", (1, 1, 1, 1)), ("paint2", (1, 1, 1, 1)), ("tint", (1, 1, 1, 0)), ("anim", (0, 0, 0, 0))]
FLAT = [("tint", (1, 1, 1, 1)), ("anim", (12, 0, 1, 0))]
material("hero", "model", "hero", "hero", CAM + ["time"], LIT, P)
material("thing", "model", "thing", "hero", CAM + ["time"], LIT, P)
material("solid", "model", "solid", "hero", CAM + ["time"], LIT, [("tint", (1, 1, 1, 0))])
material("floor", "model", "floor", "floor", CAM, ["back"], [], "tex0")
material("disc", "disc", "disc", "disc", CAM, ["time"], FLAT)
material("light", "glow", "disc", "disc", CAM, ["time"], FLAT)
material("back", "back", "back", "back", CAM, ["time"], [("tint", (0.3, 0.4, 0.9, 1))])
material("shadow", "shadow", "shadow", "shadow", CAM, [], [("tint", (0.04, 0.04, 0.12, 0.6))])
material("glass", "glow", "glass", "glass", CAM + ["time"], ["sun_dir", "sun_color", "sky_mid", "time"], [("tint", (1, 1, 1, 1)), ("anim", (0, 0, 0, 0))])

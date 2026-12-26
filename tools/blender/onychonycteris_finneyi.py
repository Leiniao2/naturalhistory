"""
Procedural Onychonycteris finneyi (early Eocene, ~52.5 Ma, Green River Formation,
Wyoming) in flight, wings spread, for map colonies. Built with nh_pal_bat.py.

The most primitive bat known, found in the same lake beds as Icaronycteris, with
a 30 cm wingspan and a mass of about 40 g. Unlike every other known bat it kept a
hooked claw on all five fingers of each wing (not just the thumb), broader and
less specialised wings, and an inner ear too small for echolocation: it flew
before bats learned to find their way by sound. Fur: brown (unknown), mottled.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/onychonycteris_finneyi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OnychonycterisFinneyi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bat as bat  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = bat.Spec(
    name="OnychonycterisFinneyi",
    span=1.05, chord=0.46, body=(0.075, 0.18, 0.07), head_r=0.062, snout=0.05, ear=0.06,
    tail=0.46, tail_membrane=0.2, index_claw=True,
    fur=(0.36, 0.27, 0.18), belly=(0.54, 0.45, 0.34), membrane=(0.22, 0.17, 0.14), bone=(0.15, 0.11, 0.09),
)


def extra_claws(s):
    """Onychonycteris is unique among bats in keeping a claw on all five wing digits,
    not just the thumb (and index, as in Icaronycteris): add claws on digits III-V,
    each shorter than the last out along the wing, matching bat.build()'s own bone layout."""
    out = []
    for sx in (-1, 1):
        wr = Vector((sx * 0.48 * s.span, -0.15, 0))
        wr.z = 0.06 * abs(wr.x) - 0.03 * math.sin(min(1.0, abs(wr.x) / s.span) * math.pi) + 0.005
        for k, (tx, ty) in enumerate(((s.span, -0.02), (0.80 * s.span, 0.20 * s.chord / 0.42),
                                       (0.55 * s.span, 0.40 * s.chord / 0.42))):
            tp = Vector((sx * tx, ty, 0))
            tp.z = 0.06 * tx - 0.03 * math.sin(min(1.0, tx / s.span) * math.pi) + 0.005
            mid = wr.lerp(tp, 0.72)
            r0 = 0.0036 - k * 0.0006
            out.append((nh.tube([tuple(mid), tuple(tp), tuple(tp + Vector((sx * 0.012, -0.010, 0.0)) * (1.0 - k * 0.15))],
                                 [r0, r0 * 0.6, 0.0], sides=5), s.bone))
    return out


def build():
    obj = bat.build(SPEC)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    col = bm.loops.layers.color.get("Col")
    for claw_bm, color in extra_claws(SPEC):
        vmap = {v: bm.verts.new(v.co) for v in claw_bm.verts}
        for f in claw_bm.faces:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf.smooth = False
            for loop in nf.loops:
                loop[col] = (color[0], color[1], color[2], 1.0)
        claw_bm.free()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return obj


# Face (nh_face_post), Myotis-like look-alike (as Icaronycteris: a simple-nosed, primitive bat
# without a nose leaf), but a slightly blunter, broader muzzle (more generalised, less refined
# than later bats) and smaller ears, consistent with its poorer echolocation.
FACE = dict(
    drop=[((0.040, -0.213, 0.027), 0.02)],
    eye=dict(at=(0.037, -0.252, 0.032), out=(1, -0.6, 0.35), r=0.0088, sink=0.4, lid=0.15, brow=0.3, bulge=0.15,
             iris=(0.035, 0.025, 0.02), skin=(0.36, 0.27, 0.18)),
    sculpt=[((0.0, -0.272, 0.030), (0.032, 0.036, 0.024), 0.007, (0, 0, 1)),
            ((0.032, -0.266, 0.006), (0.022, 0.032, 0.026), 0.006, (1, 0, 0)),
            ((0.026, -0.298, -0.005), (0.016, 0.028, 0.015), 0.004, (1, 0, 0))],
    nostrils=dict(at=(0.009, -0.335, 0.004), out=(0.6, -1, 0.2), r=0.0044, depth=0.8),
    lip=dict(path=[(-0.3370, -0.006), (-0.3170, -0.013), (-0.2850, -0.017), (-0.2550, -0.016)],
             width=0.0028, depth=0.002, x_min=0.005, col=(0.17, 0.12, 0.10)),
    paint=[((0.0, -0.334, 0.0), (0.019, 0.014, 0.017), (0.17, 0.13, 0.11))],
    ears=[dict(base=(0.038, -0.218, 0.044), up=(0.35, 0.35, 1), open=(1, -0.8, 0.0), length=0.060, width=0.026,
               cup=0.5, shape="round", coat=(0.22, 0.17, 0.14), inner=(0.28, 0.21, 0.18)),
          dict(base=(0.042, -0.228, 0.047), up=(0.3, 0.1, 1), open=(1, -0.8, 0.0), length=0.018, width=0.005,
               cup=0.3, shape="point", coat=(0.22, 0.17, 0.14), inner=(0.22, 0.17, 0.14))],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))

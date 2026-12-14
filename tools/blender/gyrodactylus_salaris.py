"""
Procedural salmon fluke (Gyrodactylus salaris) for map colonies (Swim style).

A monogenean flatworm only about half a millimetre long that lives on the skin and fins of
Atlantic salmon parr: a slender, translucent greyish body with a forked, two-lobed head (sticky
cephalic lobes it uses to loop along like a leech), and at the back a round attachment disc, the
opisthaptor, armed with a pair of big curved anchors (hamuli) joined by a bar and a ring of
sixteen tiny marginal hooklets. Inside the body sits a well-grown daughter embryo, with its own
anchors, which already carries a granddaughter inside it: the 'Russian doll' that lets numbers
explode. Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/gyrodactylus_salaris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gyrodactylus.fbx
Pivot at the body centre, faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

BODY = (0.72, 0.72, 0.66)
GUT = (0.58, 0.52, 0.42)
EMBRYO = (0.52, 0.50, 0.46)
EMBRYO_HOOK = (0.25, 0.20, 0.12)
HOOK = (0.30, 0.22, 0.10)
DISC = (0.80, 0.78, 0.72)
DISC_T = 0.86


def paint(t, xr, top):
    c = BODY
    # forked intestine beside the pharynx
    c = nh.lerp(c, GUT, fw.band(abs(xr), 0.45, 0.12, 0.06) * fw.band(t, 0.38, 0.22, 0.05) * 0.7)
    # pharynx bulb
    c = nh.lerp(c, GUT, (1 - nh.smoothstep(0.6, 1.0, math.hypot((t - 0.15) / 0.04, xr / 0.25))) * 0.7)
    # the daughter embryo, with its tiny anchors
    d = math.hypot((t - 0.55) / 0.13, xr / 0.55)
    c = nh.lerp(c, EMBRYO, (1 - nh.smoothstep(0.85, 1.0, d)) * 0.85)
    c = nh.lerp(c, EMBRYO_HOOK, (1 - nh.smoothstep(0.6, 1.0, math.hypot((t - 0.63) / 0.02, (abs(xr) - 0.12) / 0.08))))
    # the granddaughter inside it
    d2 = math.hypot((t - 0.52) / 0.05, xr / 0.25)
    c = nh.lerp(c, tuple(x * 0.8 for x in EMBRYO), (1 - nh.smoothstep(0.8, 1.0, d2)))
    if t > DISC_T:
        c = DISC
    return c


SPEC = fw.Spec(
    half_width=0.20,
    # fusiform (SEM, Commons 'Gyrodactylus salaris.png'): two cephalic lobes, a short neck,
    # widest at mid-body around the embryo, a narrow peduncle, then the round opisthaptor
    profile=[(0.0, 0.80), (0.03, 0.95), (0.07, 0.55), (0.12, 0.52), (0.30, 0.85), (0.50, 1.10),
             (0.66, 0.95), (0.79, 0.55), (0.84, 0.42), (0.865, 0.72), (0.89, 1.02), (0.93, 1.18), (0.965, 1.02), (0.985, 0.70), (1.0, 0.25)],
    top=0.70, belly=0.45, dome=2.0, rings=110, mottle=0.03, paint=paint,
    thick_profile=[(0.0, 0.5), (0.1, 0.9), (0.5, 1.0), (0.85, 0.7), (0.9, 0.35), (1.0, 0.3)],
    # split the head into two cephalic lobes: pull the midline of the front edge back
    deform=lambda t, xr, top, p: p + Vector((0, 0.13 * (1 - nh.smoothstep(0.0, 0.45, abs(xr))) * (1 - nh.smoothstep(0.0, 0.07, t)) * 1.5, 0)),
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    # opisthaptor armature: two large anchors + bar, 16 marginal hooklets round the disc rim
    yc = f.y0 + 0.93 * SPEC.length
    zc = f.hb(0.93) * -1.0 - 0.004
    for sd in (-1, 1):
        base = Vector((sd * 0.05, yc - 0.06, zc))
        # big hamuli (~0.14 of body length): shaft forward, then hooked back and down
        pts = [base, base + Vector((sd * 0.05, 0.10, -0.015)), base + Vector((sd * 0.035, 0.21, -0.05)),
               base + Vector((sd * -0.03, 0.25, -0.09))]
        mb.add(nh.tube(pts, [0.022, 0.018, 0.013, 0.0], sides=6), HOOK)
    mb.add(nh.tube([Vector((-0.05, yc - 0.05, zc)), Vector((0.05, yc - 0.05, zc))], [0.011, 0.011], sides=5), HOOK)
    R = f.w(0.93) * 0.92
    for k in range(16):
        a = k / 16 * math.tau
        p = Vector((math.cos(a) * R, yc + math.sin(a) * R * 0.9, zc + 0.01))
        q = p + Vector((math.cos(a) * 0.035, math.sin(a) * 0.03, -0.02))
        mb.add(nh.tube([p, q], [0.006, 0.0], sides=4), HOOK)
    return mb.to_object("Gyrodactylus", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Gyrodactylus", background=(0.08, 0.14, 0.16),
           views=((35, 35), (0, 90), (0, -70)))

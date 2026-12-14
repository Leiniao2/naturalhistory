"""
Procedural horned gopher (Ceratogaulus hatcheri, Late Miocene - Early Pliocene of
the North American Great Plains) for map colonies.

A burrowing mylagaulid rodent about 30 cm long, the smallest mammal known to
have carried horns: a pair of stout bony horns rising side by side, nearly
upright, from the back of the nasal bones (just in front of the eyes). Built
like its living relative the mountain beaver (Aplodontia): a low, rounded,
almost neckless body on very short legs, a broad blunt head, a stub tail, tiny
eyes and ears, and long curved spatulate digging claws on the front feet.
Sandy-brown fur. Dossier: tools/dossiers/animals/ceratogaulus_hatcheri.md.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ceratogaulus_hatcheri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CeratogaulusHatcheri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

CLAW = (0.30, 0.26, 0.21)


def claw(root, d, length, w, curl):
    """A long, curved, spatulate digging claw: flattened side to side at the root, broad and
    blunt at the tip, curling down and back."""
    pts, rad = [], []
    p, d = Vector(root), Vector(d).normalized()
    n = 6
    for i in range(n + 1):
        t = i / n
        pts.append(tuple(p))
        rad.append(w * (1.0 - 0.55 * t))
        d = (d + Vector((0, 0, -curl)) / n).normalized()
        p = p + d * (length / n)
    return nh.tube(pts, rad, sides=8, scale_xy=(1.0, 0.45))


def details(mb, L, surf):
    s = L.s
    # dark nose pad
    p, _n = surf.hit(L.h(0.95, 0, 0.0), L.F)
    mb.add(nh.ellipsoid(tuple(p), (0.017, 0.010, 0.012), subdivisions=2), (0.22, 0.15, 0.12))
    # big front digging claws: five long curved claws fanned over the front of each fore paw
    for sx, st in ((-1, -s.stride), (1, s.stride * 0.8)):   # the builder's front-foot positions
        x = sx * (s.girth[0] * 0.62)
        base = Vector((x, L.ys + st - 0.085, 0.026))
        for i, a in enumerate((-0.55, -0.27, 0.0, 0.27, 0.5)):
            ln = (0.075, 0.095, 0.10, 0.09, 0.065)[i]
            root = base + Vector((math.sin(a) * 0.034, 0, 0))
            mb.add(claw(root, (math.sin(a) * 0.25, -1, 0.1), ln, 0.008, 1.3), CLAW, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="CeratogaulusHatcheri",
    leg_f=0.04, leg_h=0.06, length=0.40, girth=(0.17, 0.16), belly=1.12, hump=0.12, hump_y=0.22,
    leg_r=(0.055, 0.06), leg_taper=0.8, foot="paw", foot_r=1.3, stride=0.05,
    neck_len=0.05, neck_angle=0, neck_r=(0.12, 0.105),
    head_len=0.19, head_r=(0.13, 0.105), snout_r=(0.09, 0.072), head_pitch=12, cranium=1.0, jaw=0.75,
    eye_t=0.42, eye_u=0.45, eye_r=0.010,
    ears="none",
    tail_len=0.09, tail_r=0.03, tail_droop=0.55,
    horns=[dict(t=0.55, s=sx * 0.045, u=0.40, len=0.11, r=0.028, dir=(sx * 0.32, 0.12, 1), bend=(sx * 0.05, 0.12, 0),
                tip=0.006, flat=0.6, color=(0.50, 0.42, 0.33)) for sx in (-1, 1)],
    coat=(0.58, 0.45, 0.31), dark=(0.40, 0.30, 0.20), pale=(0.78, 0.70, 0.56),
    shag=0.003, voxel=0.010, max_tris=3800,
    extra_details=details,
)

if __name__ == "__main__":
    q.main(SPEC)

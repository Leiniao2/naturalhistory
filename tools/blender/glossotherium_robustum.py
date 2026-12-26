"""
Procedural Glossotherium robustum (Pleistocene of South America) for map
colonies: a heavily built ground sloth up to 3 m long and about 1.5 tonnes,
with unusually powerful digging forelimbs.

A stocky, broad-shouldered quadruped, knuckle-walking on its forefeet, with
three huge, strongly curved digging claws on each hand (far bigger than a
typical ground sloth's), a blunt head on a thick neck and a heavy tapering
tail. Shaggy dark brown coat. Built with nh_neo_quad.py; the big digging
claws are added explicitly in extra_details(). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/glossotherium_robustum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GlossotheriumRobustum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

CLAW = (0.30, 0.27, 0.22)


def big_claws(mb, L, surf):
    """Three huge, strongly curved digging claws per forefoot, bigger than the builder's
    default knuckle claws, to sell this species' signature burrowing forelimbs."""
    s = L.s
    gy = s.girth[0]
    r = s.leg_r[0] * s.leg_taper
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        foot = Vector((x, L.ys + st, 0.0))
        for k, a in enumerate((-0.5, 0.0, 0.5)):
            root = foot + Vector((a * r * 1.1, -r * 1.5, r * 0.85))
            ln = 0.145 + (0.03 if k == 1 else 0.0)
            mb.add(q.bent_tube(root, (a * 0.2, -1.0, -0.2), ln, r * 0.40, bend=(0, 0.25, -1.9), tip_r=0.003, flat=0.72),
                   CLAW, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="GlossotheriumRobustum",
    leg_f=0.32, leg_h=0.34, length=0.95, girth=(0.31, 0.31), belly=1.15,
    leg_r=(0.11, 0.12), leg_taper=0.68, foot="knuckle", foot_r=1.3, stride=0.09,
    neck_len=0.21, neck_angle=14, neck_r=(0.21, 0.18),
    head_len=0.33, head_r=(0.115, 0.11), snout_r=(0.072, 0.068), head_pitch=24, jaw=1.2, cranium=0.95,
    eye_t=0.42, eye_u=0.48, eye_r=0.020,
    ears="round", ear_size=0.036,
    tail_len=0.40, tail_r=0.09, tail_droop=0.85,
    coat=(0.30, 0.23, 0.16), dark=(0.19, 0.14, 0.10), pale=(0.46, 0.38, 0.28), skin=(0.26, 0.21, 0.17),
    countershade=0.3, shag=0.013, voxel=0.019, max_tris=9500,
    extra_details=big_claws,
)

if __name__ == "__main__":
    q.main(SPEC)

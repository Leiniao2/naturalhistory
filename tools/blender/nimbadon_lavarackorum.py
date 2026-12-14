"""
Procedural Nimbadon lavarackorum (Middle Miocene of Riversleigh, Australia) for
map colonies: a sheep-sized, tree-climbing diprotodontid, a distant relative of
wombats and koalas.

A heavy, round-bodied marsupial with a big, short-snouted head, small round
ears, strong curved claws for climbing, almost no tail and thick brown fur.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/nimbadon_lavarackorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NimbadonLavarackorum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

def _coat(co, n, c, s):
    """Schouten 2012 / koala-wombat pattern: rufous-brown coat, darker back and face mask,
    cream chest and belly, dark hands and feet, black nose pad."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    off = (d - L.F * d.dot(L.F)).length
    if t > 0.9 and n.dot(L.F) > 0.35 and d.dot(L.U) > -s.snout_r[1] * 0.4:   # bare black nose pad (front face only)
        return nh.lerp(c, NOSE, nh.smoothstep(0.35, 0.7, n.dot(L.F)))
    if -0.1 < t < 0.85 and off < s.head_r[1] * 1.8:                # darker face
        c = nh.lerp(c, s.dark, 0.35)
    if co.z < s.leg_f * 0.30:                                       # dark hands and feet
        c = nh.lerp(c, s.dark, 0.7 * nh.smoothstep(s.leg_f * 0.30, s.leg_f * 0.12, co.z))
    if n.z < -0.15 and co.z > s.leg_f * 0.75 and co.y < L.yh:       # cream chest and belly
        c = nh.lerp(c, CREAM, 0.75 * nh.smoothstep(-0.15, -0.55, n.z))
    if abs(co.x) < s.girth[0] * 0.4 and co.y < L.ys + 0.05 and n.y < -0.3 and L.zf - s.girth[1] * 1.1 < co.z < L.zf + s.girth[1] * 0.2:
        c = nh.lerp(c, CREAM, 0.6 * nh.smoothstep(-0.3, -0.7, n.y))  # pale throat / chest bib
    return c


NOSE = (0.08, 0.07, 0.07)
CREAM = (0.80, 0.72, 0.58)


def _hand_claws(mb, L, surf):
    """Black et al. 2012: very large, recurved, laterally compressed manual claws (unguals ~4 cm,
    plus a keratin sheath): five long hooked claws on each hand, smaller ones on the feet."""
    s = L.s
    gy = s.girth[0]
    r = s.leg_r[0] * s.leg_taper * 1.15 * s.foot_r
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        foot = Vector((x, L.ys + st, 0.0))
        sole = foot + Vector((0, -r * 1.6, 0))
        for a in (-0.7, -0.35, 0.0, 0.35, 0.7):
            root = sole + Vector((math.sin(a) * r * 0.95, -math.cos(a) * r * 0.4 - r * 0.25, r * 0.42))
            mb.add(q.bent_tube(root, (math.sin(a) * 0.15, -1.0, 0.25), r * 0.7, r * 0.22,
                               bend=(0, 0.2, -1.5), tip_r=0.002, flat=1.0), q.CLAW, alpha=nh.HORN_ALPHA)


SPEC = q.Spec(
    name="NimbadonLavarackorum",
    # long, powerful forelimbs and shortened hindlimbs (FI 59 vs HI 50, IMI 119): the back is
    # highest at the shoulders and slopes down to a low rump
    leg_f=0.34, leg_h=0.26, length=0.60, girth=(0.22, 0.21), belly=1.05,
    leg_r=(0.085, 0.072), leg_taper=0.72, foot="plantigrade", foot_r=1.1, stride=0.08,
    neck_len=0.08, neck_angle=28, neck_r=(0.19, 0.15),
    # skull ~21 cm long, ~10.5 cm across the zygomatic arches, narrow bulbous rostrum
    head_len=0.25, head_r=(0.12, 0.105), snout_r=(0.06, 0.075), head_pitch=18, cranium=1.05, jaw=1.35,
    eye_t=0.38, eye_u=0.45,
    ears="round", ear_size=0.10,
    tail_len=0.05, tail_r=0.035, tail_droop=0.9,
    coat=(0.47, 0.31, 0.19), dark=(0.27, 0.18, 0.12), pale=(0.70, 0.60, 0.46),
    countershade=0.5, pattern=_coat, extra_details=_hand_claws,
    shag=0.008, voxel=0.016, max_tris=3000,
)

if __name__ == "__main__":
    q.main(SPEC)

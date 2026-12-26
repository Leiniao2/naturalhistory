"""
Procedural Dinohippus mexicanus (late Miocene - early Pliocene of Mexico and
the western USA), the horse genus closest to living Equus, for map colonies.

A one-toed, horse-shaped grazer on nh_neo_quad.py's generic quadruped with an
upright mane and dun colouring. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dinohippus_mexicanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DinohippusMexicanus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def dun_stripe(co, n, c, s):
    L = q.Layout(s)
    if L.ys - 0.05 < co[1] < L.yh + s.girth[0] and abs(co[0]) < 0.022 and n[2] > 0.5:
        c = nh.lerp(c, s.dark, 0.55 * (1 - abs(co[0]) / 0.022))
    return c


SPEC = q.Spec(
    name="DinohippusMexicanus",
    leg_f=0.68, leg_h=0.70, length=0.88, girth=(0.205, 0.25), belly=1.05,
    leg_r=(0.064, 0.068), leg_taper=0.45, foot="hoof", foot_r=1.1, stride=0.15,
    neck_len=0.55, neck_angle=46, neck_r=(0.195, 0.115),
    head_len=0.44, head_r=(0.082, 0.082), snout_r=(0.05, 0.05), head_pitch=46, jaw=1.1,
    eye_t=0.30, eye_u=0.30, eye_r=0.021, ears="point", ear_size=0.085,
    tail_len=0.42, tail_r=0.03, tail_tuft=0.05, tail_droop=0.9,
    mane=0.05, mane_col=(0.20, 0.15, 0.10),
    coat=(0.62, 0.48, 0.31), dark=(0.37, 0.27, 0.17), pale=(0.86, 0.79, 0.65),
    hoof_col=(0.18, 0.15, 0.12), countershade=0.55, pattern=dun_stripe,
    voxel=0.016, max_tris=5600,
)

if __name__ == "__main__":
    q.main(SPEC)

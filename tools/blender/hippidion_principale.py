"""
Procedural Hippidion principale (Pleistocene of the South American pampas), a
short-legged, stocky native-American-invader horse, for map colonies.

Stockier and shorter-legged than typical Equidae, with a deep nasal notch
hinting at a flexible upper lip. Built on nh_neo_quad.py's generic quadruped.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hippidion_principale.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HippidionPrincipale.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def dun_stripe(co, n, c, s):
    L = q.Layout(s)
    if L.ys - 0.05 < co[1] < L.yh + s.girth[0] and abs(co[0]) < 0.024 and n[2] > 0.5:
        c = nh.lerp(c, s.dark, 0.5 * (1 - abs(co[0]) / 0.024))
    return c


SPEC = q.Spec(
    name="HippidionPrincipale",
    leg_f=0.56, leg_h=0.58, length=0.86, girth=(0.225, 0.265), belly=1.1,
    leg_r=(0.066, 0.07), leg_taper=0.48, foot="hoof", foot_r=1.15, stride=0.13,
    neck_len=0.44, neck_angle=40, neck_r=(0.20, 0.125), lips=0.03,
    head_len=0.42, head_r=(0.085, 0.085), snout_r=(0.055, 0.058), head_pitch=44, jaw=1.1,
    eye_t=0.30, eye_u=0.30, eye_r=0.021, ears="point", ear_size=0.085,
    tail_len=0.38, tail_r=0.032, tail_tuft=0.05, tail_droop=0.9,
    mane=0.045, mane_col=(0.22, 0.17, 0.12),
    coat=(0.58, 0.44, 0.29), dark=(0.35, 0.25, 0.16), pale=(0.84, 0.77, 0.63),
    hoof_col=(0.18, 0.15, 0.12), countershade=0.55, pattern=dun_stripe,
    voxel=0.017, max_tris=5800,
)

if __name__ == "__main__":
    q.main(SPEC)

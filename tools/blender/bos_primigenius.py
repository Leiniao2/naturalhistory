"""
Procedural Bos primigenius (the aurochs; Pleistocene-historic Europe, Asia
and North Africa), ancestor of all cattle, for map colonies.

A huge wild ox on nh_neo_quad.py's generic quadruped, black with a pale
dorsal stripe and long forward-curving horns. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bos_primigenius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BosPrimigenius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def dorsal_stripe(co, n, c, s):
    """A pale stripe (the "eel stripe") along the spine, typical of the aurochs bull."""
    L = q.Layout(s)
    if L.ys - 0.05 < co[1] < L.yh + s.girth[0] and abs(co[0]) < 0.03 and n[2] > 0.55:
        c = nh.lerp(c, s.pale, 0.7 * (1 - abs(co[0]) / 0.03))
    return c


SPEC = q.Spec(
    name="BosPrimigenius",
    leg_f=0.76, leg_h=0.80, length=1.0, girth=(0.225, 0.255),
    leg_r=(0.065, 0.07), leg_taper=0.56, foot="hoof", stride=0.13,
    neck_len=0.38, neck_angle=20, neck_r=(0.145, 0.105),
    head_len=0.32, head_r=(0.082, 0.082), snout_r=(0.052, 0.052), head_pitch=42, jaw=1.1,
    eye_t=0.34, eye_u=0.30, eye_r=0.018, ears="point", ear_size=0.09,
    tail_len=0.42, tail_r=0.018, tail_tuft=0.03, tail_droop=0.95,
    mane=0.03, mane_col=(0.10, 0.08, 0.07),
    horns=[dict(t=0.05, s=sx * 0.11, u=0.45, len=0.34, r=0.028, dir=(sx * 0.55, -0.25, 0.55),
                bend=(sx * 0.35, 0.25, 0.30), tip=0.009,
                color=(0.72, 0.65, 0.52), tip_color=(0.12, 0.10, 0.08)) for sx in (-1, 1)],
    coat=(0.07, 0.06, 0.06), dark=(0.03, 0.025, 0.025), pale=(0.42, 0.36, 0.26),
    hoof_col=(0.10, 0.08, 0.07), countershade=0.3, pattern=dorsal_stripe,
    voxel=0.012, max_tris=5600,
)

if __name__ == "__main__":
    q.main(SPEC)

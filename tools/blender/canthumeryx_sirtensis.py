"""
Procedural Canthumeryx sirtensis (early Miocene of Libya and Kenya), one of
the earliest known giraffoids, for map colonies.

A deer-sized woodland browser on nh_neo_quad.py's generic quadruped: neck and
legs only modestly elongated (unlike its giraffid descendants), with small
skin-covered head bumps rather than true ossicones. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/canthumeryx_sirtensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CanthumeryxSirtensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="CanthumeryxSirtensis",
    leg_f=0.52, leg_h=0.56, length=0.62, girth=(0.125, 0.145),
    leg_r=(0.034, 0.037), leg_taper=0.56, foot="hoof", stride=0.11,
    neck_len=0.36, neck_angle=38, neck_r=(0.08, 0.058),
    head_len=0.24, head_r=(0.05, 0.054), snout_r=(0.030, 0.034), head_pitch=30, jaw=1.0,
    eye_t=0.35, eye_u=0.28, eye_r=0.013, ears="point", ear_size=0.075,
    tail_len=0.22, tail_r=0.014, tail_tuft=0.018, tail_droop=0.7,
    # small skin-covered bumps, not yet true bony ossicones: short, blunt, coat-coloured
    horns=[dict(t=0.10, s=sx * 0.07, u=0.55, len=0.035, r=0.014, dir=(sx * 0.2, 0.2, 0.95),
                bend=(0, 0, 0), tip=0.010, color=(0.55, 0.42, 0.28),
                tip_color=(0.55, 0.42, 0.28)) for sx in (-1, 1)],
    coat=(0.60, 0.46, 0.30), dark=(0.40, 0.29, 0.18), pale=(0.84, 0.77, 0.63),
    hoof_col=(0.19, 0.16, 0.13), countershade=0.55, voxel=0.0085, max_tris=3800,
)

if __name__ == "__main__":
    q.main(SPEC)

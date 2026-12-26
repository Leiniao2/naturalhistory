"""
Procedural Eotragus sansaniensis (early Miocene of Europe, Africa and Asia),
the oldest known bovid with true permanent horn cores, for map colonies.

A goat-sized woodland browser on nh_neo_quad.py's generic quadruped, with a
pair of short, slightly curved, permanent keratin-sheathed horns on both
sexes (the basic horn design every bovid still carries). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/eotragus_sansaniensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EotragusSansaniensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="EotragusSansaniensis",
    leg_f=0.38, leg_h=0.42, length=0.48, girth=(0.11, 0.125),
    leg_r=(0.026, 0.029), leg_taper=0.58, foot="hoof", stride=0.10,
    neck_len=0.22, neck_angle=32, neck_r=(0.062, 0.046),
    head_len=0.20, head_r=(0.044, 0.05), snout_r=(0.026, 0.030), head_pitch=32, jaw=1.0,
    eye_t=0.36, eye_u=0.28, eye_r=0.0115, ears="point", ear_size=0.06,
    tail_len=0.13, tail_r=0.011, tail_tuft=0.012, tail_droop=0.7,
    horns=[dict(t=0.10, s=sx * 0.085, u=0.55, len=0.095, r=0.013, dir=(sx * 0.35, 0.30, 0.89),
                bend=(sx * -0.1, 0.35, -0.25), tip=0.004,
                color=(0.26, 0.22, 0.17), tip_color=(0.14, 0.12, 0.10)) for sx in (-1, 1)],
    coat=(0.58, 0.44, 0.28), dark=(0.38, 0.27, 0.16), pale=(0.82, 0.75, 0.60),
    hoof_col=(0.18, 0.15, 0.12), countershade=0.55, voxel=0.0075, max_tris=3200,
)

if __name__ == "__main__":
    q.main(SPEC)

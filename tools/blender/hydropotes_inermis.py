"""
Procedural Hydropotes inermis (Chinese water deer; living, China and Korea)
for map colonies.

A small, hornless deer on nh_neo_quad.py's generic quadruped. Males carry
long curved tusk-like upper canines instead of antlers (Spec.tusks), the only
living deer with no antlers on either sex. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hydropotes_inermis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HydropotesInermis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="HydropotesInermis",
    leg_f=0.32, leg_h=0.35, length=0.44, girth=(0.085, 0.10),
    leg_r=(0.022, 0.024), leg_taper=0.58, foot="hoof", stride=0.09,
    neck_len=0.19, neck_angle=28, neck_r=(0.05, 0.038),
    head_len=0.17, head_r=(0.036, 0.04), snout_r=(0.021, 0.025), head_pitch=36, jaw=1.0,
    eye_t=0.36, eye_u=0.28, eye_r=0.0095, ears="round", ear_size=0.055,
    tail_len=0.06, tail_r=0.009, tail_tuft=0.0, tail_droop=0.5,
    # fang-like upper canines, the male's only weapon (no antlers at all in this species)
    tusks=[dict(t=0.86, s=sx * 0.055, u=-0.08, len=0.052, r=0.0065, tip=0.0015,
                dir=(sx * 0.25, 0.30, -0.92), bend=(0, 0.05, -0.05),
                color=(0.82, 0.78, 0.68)) for sx in (-1, 1)],
    coat=(0.50, 0.38, 0.24), dark=(0.33, 0.24, 0.15), pale=(0.80, 0.73, 0.60),
    hoof_col=(0.17, 0.14, 0.11), countershade=0.5, voxel=0.0065, max_tris=2800,
)

if __name__ == "__main__":
    q.main(SPEC)

"""
Procedural Diacodexis pakistanensis (early Eocene of Pakistan, Europe and
North America), the oldest known even-toed ungulate, for map colonies.

A rabbit-sized, deer-shaped forest browser on nh_neo_quad.py's plain generic
quadruped: no horns, hooved feet, a long thin tail (unlike most later
artiodactyls) and a fast, leaping build. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diacodexis_pakistanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DiacodexisPakistanensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="DiacodexisPakistanensis",
    leg_f=0.28, leg_h=0.32, length=0.42, girth=(0.075, 0.085),
    leg_r=(0.019, 0.021), leg_taper=0.6, foot="hoof", stride=0.08,
    neck_len=0.17, neck_angle=32, neck_r=(0.042, 0.032),
    head_len=0.15, head_r=(0.032, 0.036), snout_r=(0.018, 0.021), head_pitch=35, jaw=1.0,
    eye_t=0.38, eye_u=0.30, eye_r=0.009, ears="point", ear_size=0.045,
    tail_len=0.30, tail_r=0.009, tail_tuft=0.0, tail_droop=0.6,
    coat=(0.52, 0.38, 0.24), dark=(0.34, 0.24, 0.14), pale=(0.80, 0.72, 0.58),
    hoof_col=(0.18, 0.15, 0.12), countershade=0.55, voxel=0.006, max_tris=2600,
)

if __name__ == "__main__":
    q.main(SPEC)

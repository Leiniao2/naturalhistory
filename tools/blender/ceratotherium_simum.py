"""
Procedural Ceratotherium simum (white rhinoceros; living, African savanna)
for map colonies.

A large grazing rhino on nh_rhino.py's shared body/head loft, with a broad
square grazing lip and two keratin horns (a long front horn, a shorter one
behind it). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ceratotherium_simum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CeratotheriumSimum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

RHINO = r.Rhino(
    name="CeratotheriumSimum",
    body=[(0.90, 0.42, 0.60, 0.06), (0.84, 0.32, 0.78, 0.24), (0.70, 0.25, 0.90, 0.36),
          (0.50, 0.21, 0.98, 0.43), (0.20, 0.19, 1.02, 0.48), (-0.10, 0.18, 1.04, 0.49),
          (-0.40, 0.20, 1.05, 0.45), (-0.62, 0.25, 1.00, 0.38), (-0.80, 0.31, 0.90, 0.31),
          (-0.95, 0.37, 0.80, 0.25), (-1.05, 0.43, 0.72, 0.20)],
    low_full=0.40,
    head0=(0, -1.0, 0.78), head_pitch=38, head_len=0.70,
    head=[(-0.05, 0.17, 0.17, 0.15), (0.05, 0.20, 0.22, 0.20), (0.18, 0.21, 0.19, 0.27),
          (0.32, 0.20, 0.165, 0.24), (0.47, 0.175, 0.145, 0.19), (0.62, 0.15, 0.125, 0.15),
          (0.76, 0.145, 0.12, 0.125), (0.88, 0.15, 0.125, 0.115), (0.96, 0.155, 0.09, 0.105),
          (1.0, 0.13, 0.06, 0.07)],
    lip="square", ears=(0.16, 0.06, 0.07), eye_t=0.52, eye_u=0.03, eye_r=0.017,
    leg_y=(-0.52, 0.68), leg_x=0.32, leg_r=(0.165, 0.115, 0.125), wrist_z=0.22, stride=0.08,
    horns=[dict(t=0.90, u=0.12, len=0.55, base=0.09, width=0.065, dir=(-0.25, 0.97), bend=(0.3, 0.0),
                color=(0.42, 0.37, 0.30), tip_color=(0.28, 0.24, 0.19)),
           dict(t=0.65, u=0.14, len=0.18, base=0.06, width=0.05, dir=(-0.15, 1.0), bend=(0.2, 0.0),
                color=(0.42, 0.37, 0.30), tip_color=(0.28, 0.24, 0.19))],
    folds=[dict(a=(-0.30, 0.42), b=(-0.40, 1.00), w=0.05, depth=0.015),
           dict(a=(0.42, 0.40), b=(0.52, 0.92), w=0.05, depth=0.015)],
    tail_len=0.30,
    coat=(0.46, 0.44, 0.40), dark=(0.30, 0.28, 0.25), pale=(0.60, 0.57, 0.52), countershade=0.45,
    voxel=0.009, max_tris=14000,
)

if __name__ == "__main__":
    r.main(RHINO)

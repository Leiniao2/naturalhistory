"""
Procedural Dicerorhinus sumatrensis (Sumatran rhinoceros; living, Sumatra)
for map colonies.

The smallest living rhino, on nh_rhino.py's shared body/head loft, scaled
down, with two small horns and a shaggy reddish-brown coat (the only hairy
living rhino). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dicerorhinus_sumatrensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DicerorhinusSumatrensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

RHINO = r.Rhino(
    name="DicerorhinusSumatrensis",
    body=[(0.72, 0.40, 0.56, 0.055), (0.67, 0.30, 0.70, 0.21), (0.55, 0.24, 0.80, 0.32),
          (0.38, 0.205, 0.87, 0.38), (0.13, 0.185, 0.90, 0.42), (-0.10, 0.175, 0.91, 0.42),
          (-0.33, 0.19, 0.92, 0.38), (-0.50, 0.23, 0.87, 0.32), (-0.63, 0.28, 0.78, 0.26),
          (-0.75, 0.33, 0.70, 0.21), (-0.83, 0.38, 0.63, 0.17)],
    low_full=0.42,
    head0=(0, -0.80, 0.68), head_pitch=36, head_len=0.52,
    head=[(-0.05, 0.145, 0.15, 0.13), (0.05, 0.17, 0.19, 0.175), (0.18, 0.18, 0.17, 0.235),
          (0.32, 0.17, 0.145, 0.205), (0.47, 0.15, 0.13, 0.16), (0.62, 0.125, 0.11, 0.125),
          (0.76, 0.12, 0.105, 0.105), (0.88, 0.115, 0.10, 0.09), (0.96, 0.105, 0.075, 0.08),
          (1.0, 0.08, 0.05, 0.05)],
    lip="pointed", ears=(0.15, 0.055, 0.065), eye_t=0.52, eye_u=0.05, eye_r=0.013,
    leg_y=(-0.42, 0.55), leg_x=0.25, leg_r=(0.115, 0.082, 0.09), wrist_z=0.22, stride=0.08,
    horns=[dict(t=0.90, u=0.11, len=0.16, base=0.04, width=0.034, dir=(-0.3, 0.95), bend=(0.25, 0.0),
                color=(0.32, 0.27, 0.21), tip_color=(0.18, 0.15, 0.12)),
           dict(t=0.64, u=0.12, len=0.07, base=0.028, width=0.024, dir=(-0.15, 1.0), bend=(0.2, 0.0),
                color=(0.32, 0.27, 0.21), tip_color=(0.18, 0.15, 0.12))],
    folds=[dict(a=(-0.24, 0.40), b=(-0.32, 0.84), w=0.045, depth=0.016),
           dict(a=(0.32, 0.38), b=(0.40, 0.78), w=0.045, depth=0.016)],
    tail_len=0.22, shag=0.028, fringe=0.07, hump_hair=0.0,
    coat=(0.33, 0.21, 0.14), dark=(0.19, 0.12, 0.08), pale=(0.46, 0.33, 0.22), countershade=0.5,
    voxel=0.007, max_tris=10000,
)

if __name__ == "__main__":
    r.main(RHINO)

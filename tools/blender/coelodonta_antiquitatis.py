"""
Procedural woolly rhinoceros (Coelodonta antiquitatis, Pleistocene of northern
Eurasia) for map colonies.

A stocky, short-legged rhino with a shoulder hump, the head carried low (it
grazed the mammoth steppe), a very long, flattened front horn sweeping forward
and up from the nose and a smaller second horn between the eyes; small ears
and a short tail. A long shaggy coat, reddish-brown with a darker hump and
legs. Built with nh_rhino.py (one lofted body with skin folds cut in). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/coelodonta_antiquitatis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CoelodontaAntiquitatis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

RHINO = r.Rhino(
    name="CoelodontaAntiquitatis",
    # (y, belly z, back z, half-width): rounded rump, deep slung belly, the tall withers hump,
    # a short thick neck dropping to the low-carried head
    body=[(0.82, 0.73, 0.79, 0.055), (0.76, 0.58, 0.95, 0.242), (0.6, 0.51, 1.01, 0.341), (0.35, 0.48, 1.01, 0.385), (0.05, 0.46, 1.05, 0.396), (-0.22, 0.49, 1.13, 0.374), (-0.4, 0.53, 1.2, 0.341), (-0.56, 0.56, 1.16, 0.297), (-0.7, 0.58, 1.06, 0.264), (-0.82, 0.55, 0.96, 0.231), (-0.92, 0.53, 0.89, 0.209)],
    head0=(0, -0.86, 0.82), head_pitch=34, head_len=0.66,
    # (t, half-width, top, bottom): long skull with a raised occiput, deep jaw, broad square lip
    head=[(-0.05, 0.14, 0.14, 0.12), (0.05, 0.17, 0.17, 0.16), (0.25, 0.18, 0.14, 0.19), (0.45, 0.15, 0.115, 0.15),
          (0.65, 0.12, 0.11, 0.115), (0.82, 0.115, 0.115, 0.10), (0.95, 0.12, 0.08, 0.085), (1.0, 0.10, 0.05, 0.055)],
    lip="square", ears=(0.12, 0.045, 0.06), eye_t=0.50, eye_u=-0.01, eye_r=0.015,
    leg_y=(-0.40, 0.52), leg_x=0.21, leg_r=(0.13, 0.095, 0.10), stride=0.08,
    horns=[dict(t=0.86, u=0.115, len=0.85, base=0.11, width=0.045, dir=(-0.8, 0.6), bend=(0.75, 0.35),
                color=(0.52, 0.45, 0.36), tip_color=(0.30, 0.26, 0.21)),
           dict(t=0.52, u=0.115, len=0.22, base=0.065, width=0.04, dir=(-0.2, 1.0), bend=(0.6, 0.0),
                color=(0.52, 0.45, 0.36), tip_color=(0.30, 0.26, 0.21))],
    folds=[dict(a=(-0.24, 0.43), b=(-0.32, 1.05), w=0.05, depth=0.02),     # behind the shoulder
           dict(a=(0.32, 0.42), b=(0.42, 0.90), w=0.05, depth=0.02),       # in front of the thigh
           dict(a=(-0.74, 0.52), b=(-0.70, 1.0), w=0.04, depth=0.018),     # neck
           dict(a=(-0.85, 0.52), b=(-0.83, 0.90), w=0.035, depth=0.015)],
    tail_len=0.25, shag=0.03, fringe=0.08, hump_hair=0.03,
    coat=(0.42, 0.30, 0.19), dark=(0.26, 0.18, 0.11), pale=(0.55, 0.44, 0.32), countershade=0.5,
    muzzle=(0.30, 0.25, 0.21), horn_col=(0.26, 0.20, 0.15),
)

if __name__ == "__main__":
    r.main(RHINO)

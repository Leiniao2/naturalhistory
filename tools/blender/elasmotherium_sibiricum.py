"""
Procedural Elasmotherium sibiricum (Pleistocene of the Eurasian steppe) for map
colonies: the "Siberian unicorn".

A giant rhinoceros, about 2 m at the shoulder and up to 4 t, with a tall
shoulder hump, comparatively long legs for a rhino, a long head carried low and
a huge dome on the forehead that is reconstructed bearing a single long horn.
Shaggy brown coat for the cold steppe. Built with nh_rhino.py (one lofted body with skin folds cut in).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elasmotherium_sibiricum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ElasmotheriumSibiricum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402


def _rings(x, yf, yh, zf, zh):
    """Creases round the wrists and hocks."""
    out = []
    for sx in (-1, 1):
        for y, z in ((yf, zf), (yh, zh)):
            for dz in (0.0, 0.06):
                out.append(dict(kind="ring", c=(sx * x, y, 0), r=0.2, z=z + dz, w=0.02, depth=0.01))
    return out


RHINO = r.Rhino(
    name="ElasmotheriumSibiricum",
    # (y, belly z, back z, half-width): a towering shoulder hump falling away to a lower rump,
    # long body, comparatively long legs for a rhino
    body=[(1.1, 1.0, 1.08, 0.07), (1.02, 0.80, 1.22, 0.3), (0.85, 0.68, 1.29, 0.42), (0.5, 0.63, 1.33, 0.47), (0.1, 0.61, 1.43, 0.48), (-0.25, 0.64, 1.58, 0.46), (-0.5, 0.70, 1.76, 0.43), (-0.72, 0.75, 1.66, 0.38), (-0.9, 0.77, 1.42, 0.32), (-1.06, 0.80, 1.27, 0.28), (-1.18, 0.78, 1.16, 0.25)],
    head0=(0, -1.12, 1.02), head_pitch=34, head_len=0.92,
    # long head carried low, the great frontal dome above the eyes, a broad grazer's lip
    head=[(-0.05, 0.18, 0.18, 0.16), (0.05, 0.22, 0.24, 0.21), (0.25, 0.23, 0.29, 0.25), (0.40, 0.21, 0.31, 0.23),
          (0.55, 0.18, 0.22, 0.20), (0.70, 0.165, 0.16, 0.17), (0.85, 0.155, 0.13, 0.145), (0.95, 0.16, 0.105, 0.125),
          (1.0, 0.14, 0.07, 0.08)],
        lip="square", ears=(0.15, 0.055, 0.06), eye_t=0.56, eye_u=-0.02, eye_r=0.02,
    leg_y=(-0.56, 0.75), leg_x=0.29, leg_r=(0.165, 0.11, 0.13), stride=0.09,
    dome=(0.36, 0.13, 0.07),
    horns=[dict(t=0.36, u=0.31, len=1.0, base=0.2, width=0.17, dir=(-0.5, 0.87), bend=(0.12, 0.0), taper=1.15,
                color=(0.50, 0.44, 0.36), tip_color=(0.28, 0.24, 0.20))],
    folds=[dict(a=(-0.30, 0.62), b=(-0.42, 1.45), w=0.07, depth=0.03),     # behind the shoulder
           dict(a=(0.45, 0.62), b=(0.58, 1.20), w=0.07, depth=0.03),       # in front of the thigh
           dict(a=(-0.95, 0.78), b=(-0.90, 1.40), w=0.05, depth=0.025),    # neck
           dict(a=(-1.07, 0.78), b=(-1.04, 1.25), w=0.045, depth=0.02)] + _rings(0.29, -0.56, 0.75, 0.24, 0.30),
    tail_len=0.35, shag=0.012, fringe=0.04, hump_hair=0.02,
    coat=(0.45, 0.34, 0.23), dark=(0.28, 0.20, 0.13), pale=(0.60, 0.50, 0.38), countershade=0.5,
    muzzle=(0.32, 0.27, 0.22), max_tris=15000,
)

if __name__ == "__main__":
    r.main(RHINO)

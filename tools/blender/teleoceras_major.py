"""
Procedural Teleoceras major (Miocene of North America) for map colonies.

A hippo-like rhinoceros: a long, barrel-shaped body slung low on very short,
stout legs, a big head carried low with a single small conical horn on the tip
of the nose, and a short tail. Grey-brown, sparsely haired skin. Built with
nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/teleoceras_major.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TeleocerasMajor.fbx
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
            for dz in (0.0, 0.05):
                out.append(dict(kind="ring", c=(sx * x, y, 0), r=0.18, z=z + dz, w=0.018, depth=0.01))
    return out


RHINO = r.Rhino(
    name="TeleocerasMajor",
    # (y, belly z, back z, half-width): a long, wide barrel slung very low, an almost level back
    body=[(1.02, 0.44, 0.58, 0.04), (0.95, 0.30, 0.77, 0.27), (0.84, 0.24, 0.89, 0.39), (0.70, 0.21, 0.94, 0.44), (0.40, 0.19, 0.96, 0.47),
          (0.0, 0.17, 0.97, 0.48), (-0.35, 0.19, 1.00, 0.46), (-0.58, 0.24, 1.02, 0.40), (-0.76, 0.29, 0.95, 0.34),
          (-0.90, 0.33, 0.85, 0.29), (-1.00, 0.34, 0.78, 0.26)],
    head0=(0, -0.95, 0.66), head_pitch=22, head_len=0.66,
    # big, deep head; broad square lip; the small horn on the tip of the nose
    head=[(-0.05, 0.17, 0.16, 0.14), (0.05, 0.20, 0.19, 0.19), (0.25, 0.21, 0.17, 0.22), (0.45, 0.18, 0.14, 0.19),
          (0.65, 0.15, 0.12, 0.15), (0.82, 0.145, 0.12, 0.13), (0.95, 0.15, 0.10, 0.105), (1.0, 0.13, 0.065, 0.07)],
    lip="square", ears=(0.11, 0.045, 0.06), eye_t=0.50, eye_u=0.0, eye_r=0.016,
    leg_y=(-0.60, 0.74), leg_x=0.30, leg_r=(0.14, 0.10, 0.11), wrist_z=0.25, stride=0.06,
    horns=[dict(t=0.90, u=0.12, len=0.12, base=0.05, width=0.045, dir=(-0.3, 1.0), bend=(1.2, 0.0),
                color=(0.36, 0.32, 0.28), tip_color=(0.16, 0.14, 0.12))],
    folds=[dict(a=(-0.36, 0.20), b=(-0.46, 0.99), w=0.06, depth=0.03, lip=0.8),    # behind the shoulder
           dict(a=(0.48, 0.19), b=(0.60, 0.90), w=0.06, depth=0.03, lip=0.8),      # in front of the thigh
           dict(a=(-0.80, 0.30), b=(-0.76, 0.96), w=0.045, depth=0.025, lip=0.8),  # neck
           dict(a=(-0.91, 0.33), b=(-0.89, 0.86), w=0.04, depth=0.02, lip=0.8)] + _rings(0.30, -0.60, 0.74, 0.10, 0.13),
    tail_len=0.22,
    coat=(0.44, 0.41, 0.37), dark=(0.31, 0.29, 0.26), pale=(0.56, 0.53, 0.48), countershade=0.45,
    muzzle=(0.40, 0.37, 0.34),
)

if __name__ == "__main__":
    r.main(RHINO)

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
    # (y, belly z, back z, half-width): a deep, wide barrel slung very low on short legs, an almost
    # level back. Mounts (LA, Harvard) and restorations give snout-rump length : height 2.2-2.35.
    # From above an egg-shaped barrel: widest at mid-belly, narrower shoulders and hips, the
    # rump rounded off rather than cut square.
    body=[(0.88, 0.44, 0.60, 0.05), (0.84, 0.33, 0.75, 0.22), (0.76, 0.26, 0.86, 0.33), (0.62, 0.22, 0.93, 0.40),
          (0.36, 0.19, 0.96, 0.46), (0.02, 0.17, 0.97, 0.49), (-0.28, 0.19, 1.00, 0.46), (-0.48, 0.24, 1.02, 0.39),
          (-0.63, 0.29, 0.95, 0.32), (-0.75, 0.33, 0.86, 0.27), (-0.84, 0.35, 0.79, 0.24)],
    low_full=0.40,
    head0=(0, -0.80, 0.71), head_pitch=17, head_len=0.64,
    # big, deep head (skull ~ 0.24 of snout-rump length); broad square grazer's lip; the small
    # conical horn on the tip of the nose
    head=[(-0.05, 0.18, 0.17, 0.15), (0.05, 0.21, 0.20, 0.20), (0.25, 0.215, 0.18, 0.22), (0.45, 0.19, 0.15, 0.20),
          (0.65, 0.16, 0.13, 0.16), (0.82, 0.155, 0.12, 0.14), (0.93, 0.15, 0.105, 0.115), (1.0, 0.105, 0.055, 0.07)],
    lip="square", ears=(0.085, 0.05, 0.06), eye_t=0.50, eye_u=0.0, eye_r=0.017,
    leg_y=(-0.50, 0.62), leg_x=0.30, leg_r=(0.15, 0.105, 0.115), wrist_z=0.25, stride=0.06,
    horns=[dict(t=0.90, u=0.12, len=0.12, base=0.05, width=0.045, dir=(-0.3, 1.0), bend=(1.2, 0.0),
                color=(0.36, 0.32, 0.28), tip_color=(0.16, 0.14, 0.12))],
    # folds on the flanks only (they fade out below the spine, so no hoops round the barrel)
    folds=[dict(a=(-0.33, 0.22), b=(-0.40, 0.84), w=0.06, depth=0.022, lip=0.7),    # behind the shoulder
           dict(a=(0.42, 0.21), b=(0.50, 0.80), w=0.06, depth=0.02, lip=0.7),       # in front of the thigh
           dict(a=(-0.68, 0.32), b=(-0.66, 0.84), w=0.045, depth=0.02, lip=0.7)],   # neck
    # (no wrist / hock rings: on these short pillars they read as socks)
    tail_len=0.24,
    coat=(0.44, 0.41, 0.37), dark=(0.31, 0.29, 0.26), pale=(0.56, 0.53, 0.48), countershade=0.45,
    muzzle=(0.40, 0.37, 0.34),
    max_tris=13000,
)

if __name__ == "__main__":
    r.main(RHINO)

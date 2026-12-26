"""
Procedural Rhinoceros unicornis (Indian rhinoceros; living, northern India
and Nepal) for map colonies.

A single-horned rhino on nh_rhino.py's shared body/head loft, with deep skin
folds cut into the fused surface to look like riveted armour plates (the
species' signature), and a pointed, prehensile browsing lip rather than the
white rhino's square grazing lip. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/rhinoceros_unicornis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RhinocerosUnicornis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

RHINO = r.Rhino(
    name="RhinocerosUnicornis",
    body=[(0.86, 0.44, 0.63, 0.06), (0.80, 0.33, 0.80, 0.24), (0.66, 0.26, 0.92, 0.37),
          (0.46, 0.22, 1.00, 0.44), (0.16, 0.20, 1.04, 0.48), (-0.12, 0.19, 1.05, 0.48),
          (-0.40, 0.21, 1.06, 0.43), (-0.60, 0.26, 1.00, 0.36), (-0.76, 0.32, 0.90, 0.29),
          (-0.90, 0.38, 0.80, 0.24), (-1.0, 0.44, 0.72, 0.19)],
    low_full=0.40,
    head0=(0, -0.95, 0.78), head_pitch=36, head_len=0.66,
    head=[(-0.05, 0.165, 0.17, 0.15), (0.05, 0.195, 0.22, 0.20), (0.18, 0.205, 0.195, 0.27),
          (0.32, 0.195, 0.17, 0.235), (0.47, 0.17, 0.15, 0.185), (0.62, 0.145, 0.13, 0.145),
          (0.76, 0.14, 0.125, 0.12), (0.88, 0.135, 0.12, 0.105), (0.96, 0.125, 0.085, 0.09),
          (1.0, 0.09, 0.055, 0.055)],
    lip="pointed", ears=(0.17, 0.062, 0.075), eye_t=0.52, eye_u=0.04, eye_r=0.016,
    leg_y=(-0.50, 0.65), leg_x=0.30, leg_r=(0.155, 0.11, 0.12), wrist_z=0.22, stride=0.08,
    horns=[dict(t=0.90, u=0.12, len=0.28, base=0.07, width=0.055, dir=(-0.3, 0.95), bend=(0.3, 0.0),
                color=(0.30, 0.27, 0.22), tip_color=(0.18, 0.16, 0.13))],
    # deep folds cut like riveted armour plates: a broad fold behind the shoulder, one in front of
    # the thigh, a neck fold and a saddle fold over the back, each with an overhanging lip
    folds=[dict(a=(-0.28, 0.44), b=(-0.38, 1.02), w=0.08, depth=0.035, lip=0.8),
           dict(a=(0.40, 0.42), b=(0.50, 0.94), w=0.08, depth=0.032, lip=0.8),
           dict(a=(-0.70, 0.55), b=(-0.66, 1.00), w=0.05, depth=0.022, lip=0.6),
           dict(a=(0.05, 0.95), b=(-0.05, 1.03), w=0.06, depth=0.02, lip=0.6)],
    tail_len=0.26,
    coat=(0.42, 0.40, 0.37), dark=(0.26, 0.24, 0.22), pale=(0.56, 0.53, 0.49), countershade=0.4,
    fold_dark=0.30,
    voxel=0.0085, max_tris=14000,
)

if __name__ == "__main__":
    r.main(RHINO)

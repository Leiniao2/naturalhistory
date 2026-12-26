"""
Procedural Metamynodon planifrons (late Eocene - Oligocene of North America),
a hornless, hippo-like amphibious rhinoceros, for map colonies.

A low-slung, barrel-bodied rhino on nh_rhino.py's shared body/head loft (as
teleoceras_major.py, adapted): short legs, a long barrel body, no horn, and
eyes and nostrils set high on the skull for an amphibious, hippo-like life.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/metamynodon_planifrons.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MetamynodonPlanifrons.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

RHINO = r.Rhino(
    name="MetamynodonPlanifrons",
    # (y, belly z, back z, half-width): a deep, wide, hippo-like barrel slung low on short legs
    body=[(0.85, 0.46, 0.62, 0.06), (0.80, 0.34, 0.77, 0.23), (0.70, 0.27, 0.88, 0.35),
          (0.55, 0.23, 0.94, 0.42), (0.30, 0.20, 0.97, 0.47), (0.0, 0.18, 0.98, 0.49),
          (-0.30, 0.20, 1.00, 0.46), (-0.50, 0.25, 1.02, 0.40), (-0.65, 0.31, 0.95, 0.33),
          (-0.78, 0.37, 0.86, 0.27), (-0.86, 0.43, 0.80, 0.23)],
    low_full=0.42,
    head0=(0, -0.80, 0.70), head_pitch=15, head_len=0.62,
    # flattish head, eyes and nostrils set high (hippo-like): (t, half-width, top, bottom)
    head=[(-0.05, 0.18, 0.17, 0.15), (0.04, 0.20, 0.23, 0.20), (0.16, 0.215, 0.21, 0.29),
          (0.30, 0.225, 0.19, 0.28), (0.45, 0.195, 0.17, 0.23), (0.60, 0.16, 0.145, 0.17),
          (0.74, 0.148, 0.135, 0.135), (0.86, 0.152, 0.14, 0.125), (0.95, 0.155, 0.10, 0.115),
          (1.0, 0.125, 0.07, 0.08)],
    lip="square", ears=(0.14, 0.05, 0.06), eye_t=0.50, eye_u=0.14, eye_r=0.017,
    leg_y=(-0.46, 0.58), leg_x=0.30, leg_r=(0.155, 0.11, 0.12), wrist_z=0.22, stride=0.06,
    horns=[],  # hornless
    tail_len=0.22,
    coat=(0.40, 0.37, 0.33), dark=(0.27, 0.25, 0.22), pale=(0.52, 0.49, 0.44), countershade=0.45,
    voxel=0.009, max_tris=13000,
)

if __name__ == "__main__":
    r.main(RHINO)

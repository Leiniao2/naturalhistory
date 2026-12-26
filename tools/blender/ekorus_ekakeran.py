"""
Procedural Ekorus ekakeran (Late Miocene, Kenya) for map colonies. A wolf-sized hypercarnivorous mustelid built like a leopard: long legs, a deep chest and a long tail. Coat colour is unknown; a plain grey-brown is used.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ekorus_ekakeran.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EkorusEkakeran.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="EkorusEkakeran",
    leg_f=0.50, leg_h=0.48, length=0.80, girth=(0.14, 0.19), belly=0.95,
    leg_r=(0.055, 0.055), leg_taper=0.55, foot="paw", foot_r=1.05, stride=0.14,
    neck_len=0.14, neck_angle=12, neck_r=(0.13, 0.11),
    head_len=0.30, head_r=(0.075, 0.08), snout_r=(0.04, 0.045), head_pitch=14, eye_t=0.52, eye_u=0.6,
    ears="round", ear_size=0.05,
    tail_len=0.50, tail_r=0.04, tail_droop=0.55,
    coat=(0.42, 0.34, 0.25), dark=(0.26, 0.20, 0.14), pale=(0.65, 0.58, 0.46), countershade=0.45,
    shag=0.005, voxel=0.014, max_tris=5500,
)

if __name__ == "__main__":
    q.main(SPEC)

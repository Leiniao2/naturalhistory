"""
Procedural Agriotherium africanum (Late Miocene to Pliocene, South Africa) for map colonies. A huge, long-legged, short-faced bear with a high shoulder hump, a deep heavy muzzle and a stub tail; about 2 m long. Coat colour is inferred: dark brown.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/agriotherium_africanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AgriotheriumAfricanum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="AgriotheriumAfricanum",
    leg_f=0.50, leg_h=0.44, length=0.88, girth=(0.28, 0.30), belly=1.05, hump=0.22, hump_y=-0.30,
    leg_r=(0.10, 0.11), leg_taper=0.75, foot="plantigrade", foot_r=1.1, stride=0.14,
    neck_len=0.17, neck_angle=16, neck_r=(0.24, 0.20),
    head_len=0.34, head_r=(0.10, 0.10), snout_r=(0.055, 0.06), head_pitch=18, eye_t=0.52, eye_u=0.55,
    ears="round", ear_size=0.07,
    tail_len=0.08, tail_r=0.04, tail_droop=0.9,
    coat=(0.22, 0.16, 0.11), dark=(0.12, 0.09, 0.065), pale=(0.4, 0.31, 0.22), countershade=0.35,
    shag=0.016, voxel=0.018, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)

"""
Procedural Proailurus lemanensis (Late Oligocene to Early Miocene, Europe) for map colonies. The oldest true cat: a civet-like, long-bodied, short-legged animal with a long tail, larger than a house cat and partly arboreal. Coat colour is unknown.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proailurus_lemanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProailurusLemanensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="ProailurusLemanensis",
    leg_f=0.13, leg_h=0.13, length=0.50, girth=(0.07, 0.075), belly=0.95,
    leg_r=(0.028, 0.03), leg_taper=0.6, foot="paw", foot_r=1.1, stride=0.08,
    neck_len=0.08, neck_angle=16, neck_r=(0.055, 0.055),
    head_len=0.18, head_r=(0.045, 0.045), snout_r=(0.02, 0.022), head_pitch=14, eye_t=0.5, eye_u=0.6, eye_r=0.014,
    ears="round", ear_size=0.04,
    tail_len=0.50, tail_r=0.022, tail_droop=0.35,
    coat=(0.46, 0.37, 0.25), dark=(0.30, 0.23, 0.15), pale=(0.78, 0.7, 0.55), countershade=0.5,
    pattern=q.spots((0.28, 0.2, 0.12), freq=14.0, size=0.2, amount=0.5),
    shag=0.004, voxel=0.007, max_tris=4500,
)

if __name__ == "__main__":
    q.main(SPEC)

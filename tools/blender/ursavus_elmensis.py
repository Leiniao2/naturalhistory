"""
Procedural Ursavus elmensis (Early to Middle Miocene, Europe) for map colonies. The 'dawn bear': a small, fox-to-wolf sized, long-bodied, short-legged early bear with a longer tail than modern bears; the coat colour is unknown, so a plain brown is used.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ursavus_elmensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/UrsavusElmensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="UrsavusElmensis",
    leg_f=0.24, leg_h=0.24, length=0.55, girth=(0.14, 0.15), belly=1.0,
    leg_r=(0.05, 0.055), leg_taper=0.7, foot="plantigrade", foot_r=1.1, stride=0.09,
    neck_len=0.10, neck_angle=14, neck_r=(0.11, 0.10),
    head_len=0.22, head_r=(0.06, 0.065), snout_r=(0.032, 0.034), head_pitch=18, eye_t=0.5, eye_u=0.5,
    ears="round", ear_size=0.045,
    tail_len=0.20, tail_r=0.03, tail_droop=0.6,
    coat=(0.33, 0.25, 0.18), dark=(0.2, 0.15, 0.1), pale=(0.5, 0.4, 0.3), countershade=0.3,
    shag=0.007, voxel=0.012, max_tris=6000,
)

if __name__ == "__main__":
    q.main(SPEC)

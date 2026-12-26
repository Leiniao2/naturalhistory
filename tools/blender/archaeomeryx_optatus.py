"""
Procedural Archaeomeryx optatus (middle Eocene of Mongolia), the earliest
known ruminant, for map colonies.

A mouse-deer-sized forest browser on nh_neo_quad.py's plain generic
quadruped: hornless, hooved, long thin legs and tail, built for quick bounds
through undergrowth. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeomeryx_optatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeomeryxOptatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="ArchaeomeryxOptatus",
    leg_f=0.23, leg_h=0.26, length=0.33, girth=(0.062, 0.07),
    leg_r=(0.015, 0.017), leg_taper=0.6, foot="hoof", stride=0.07,
    neck_len=0.14, neck_angle=30, neck_r=(0.034, 0.026),
    head_len=0.12, head_r=(0.026, 0.03), snout_r=(0.015, 0.018), head_pitch=35, jaw=1.0,
    eye_t=0.38, eye_u=0.30, eye_r=0.0075, ears="point", ear_size=0.038,
    tail_len=0.10, tail_r=0.007, tail_tuft=0.0, tail_droop=0.7,
    coat=(0.48, 0.36, 0.23), dark=(0.30, 0.21, 0.12), pale=(0.78, 0.70, 0.56),
    hoof_col=(0.17, 0.14, 0.11), countershade=0.55, voxel=0.005, max_tris=2200,
)

if __name__ == "__main__":
    q.main(SPEC)

"""
Procedural Hesperocyon gregarius (Eocene to Oligocene, North America) for map colonies. The earliest well-known canid, a fox-sized, long-bodied, short-legged animal with a long tail, built like a civet; it kept retractable claws.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hesperocyon_gregarius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HesperocyonGregarius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="HesperocyonGregarius",
    leg_f=0.10, leg_h=0.10, length=0.45, girth=(0.06, 0.065), belly=0.95,
    leg_r=(0.025, 0.025), leg_taper=0.6, foot="paw", foot_r=1.1, stride=0.07,
    neck_len=0.07, neck_angle=14, neck_r=(0.05, 0.05),
    head_len=0.17, head_r=(0.04, 0.042), snout_r=(0.02, 0.022), head_pitch=14, eye_t=0.5, eye_u=0.55,
    ears="point", ear_size=0.04,
    tail_len=0.42, tail_r=0.02, tail_droop=0.4,
    coat=(0.42, 0.36, 0.28), dark=(0.28, 0.23, 0.17), pale=(0.7, 0.64, 0.52), countershade=0.5,
    shag=0.004, voxel=0.007, max_tris=4500,
)

if __name__ == "__main__":
    q.main(SPEC)

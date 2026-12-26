"""
Procedural Dromiciops gliroides (living, temperate forests of Chile and Argentina)
for map colonies: the monito del monte, a mouse-sized hibernating marsupial about
20 cm long including its tail.

A tiny, round-bodied, short-legged climber with big dark eyes, small rounded
ears, dense soft brown fur and a thick, fully furred prehensile tail that
stores fat for hibernation. Built with nh_neo_quad.py. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/dromiciops_gliroides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DromiciopsGliroides.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="DromiciopsGliroides",
    leg_f=0.075, leg_h=0.075, length=0.30, girth=(0.075, 0.08), belly=1.15,
    leg_r=(0.018, 0.019), leg_taper=0.65, foot="plantigrade", foot_r=1.1, stride=0.045,
    neck_len=0.05, neck_angle=5, neck_r=(0.04, 0.038),
    head_len=0.14, head_r=(0.045, 0.042), snout_r=(0.020, 0.018), head_pitch=6, jaw=1.0,
    eye_t=0.52, eye_u=0.5, eye_r=0.020,
    ears="round", ear_size=0.030,
    tail_len=0.42, tail_r=0.022, tail_droop=0.4, tail_tuft=0.0,
    coat=(0.34, 0.26, 0.19), dark=(0.20, 0.15, 0.11), pale=(0.56, 0.48, 0.38), skin=(0.30, 0.22, 0.18),
    countershade=0.45, shag=0.009, voxel=0.0045, max_tris=5500,
)

if __name__ == "__main__":
    q.main(SPEC)

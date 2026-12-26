"""
Procedural Moropus elatus (Miocene of North America), a horse/rhino relative
with clawed front feet, for map colonies.

A large, sloping-backed browser on nh_neo_quad.py's generic quadruped with
foot="knuckle" (claws on the forefeet, paws behind, as the builder's shared
knuckle-walking foot already provides). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/moropus_elatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MoropusElatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="MoropusElatus",
    leg_f=1.05, leg_h=0.78, length=1.05, girth=(0.235, 0.27),
    leg_r=(0.105, 0.115), leg_taper=0.6, foot="knuckle", stride=0.12,
    neck_len=0.40, neck_angle=28, neck_r=(0.185, 0.125),
    head_len=0.42, head_r=(0.085, 0.082), snout_r=(0.05, 0.05), head_pitch=42, jaw=1.1,
    eye_t=0.30, eye_u=0.30, eye_r=0.020, ears="point", ear_size=0.085,
    tail_len=0.20, tail_r=0.03, tail_tuft=0.0, tail_droop=0.7,
    coat=(0.46, 0.40, 0.32), dark=(0.29, 0.25, 0.20), pale=(0.68, 0.62, 0.52),
    hoof_col=(0.17, 0.15, 0.13), countershade=0.45, voxel=0.019, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)

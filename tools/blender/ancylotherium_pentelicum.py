"""
Procedural Ancylotherium pentelicum (late Miocene - early Pleistocene of
Greece, Africa and Asia), one of the last chalicotheres, for map colonies.

A large, claw-footed browser on nh_neo_quad.py's generic quadruped with
foot="knuckle", slightly bulkier and more grazing-adapted than Moropus.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ancylotherium_pentelicum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AncylotheriumPentelicum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="AncylotheriumPentelicum",
    leg_f=1.10, leg_h=0.84, length=1.12, girth=(0.25, 0.285),
    leg_r=(0.11, 0.12), leg_taper=0.6, foot="knuckle", stride=0.12,
    neck_len=0.44, neck_angle=26, neck_r=(0.20, 0.135),
    head_len=0.44, head_r=(0.09, 0.086), snout_r=(0.054, 0.054), head_pitch=42, jaw=1.1,
    eye_t=0.30, eye_u=0.30, eye_r=0.021, ears="point", ear_size=0.09,
    tail_len=0.22, tail_r=0.032, tail_tuft=0.0, tail_droop=0.7,
    coat=(0.50, 0.43, 0.33), dark=(0.32, 0.27, 0.20), pale=(0.72, 0.66, 0.55),
    hoof_col=(0.18, 0.16, 0.14), countershade=0.45, voxel=0.02, max_tris=7400,
)

if __name__ == "__main__":
    q.main(SPEC)

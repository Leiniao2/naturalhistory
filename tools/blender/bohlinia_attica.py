"""
Procedural Bohlinia attica (late Miocene of Greece and Turkey), a tall,
long-necked giraffid close to the living giraffe, for map colonies.

Reuses the giraffid body plan from samotherium_boissieri.py (long-cannon
legs and lofted giraffid head/face, both fully parametric via the Spec) at
taller, more giraffe-like proportions, with its own pair of long, simple,
backward-sweeping ossicones. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bohlinia_attica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BohliniaAttica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import samotherium_boissieri as sam  # noqa: E402 (sets q.leg_front/leg_hind/neck_head: giraffid body plan)

EYE_T, EYE_U = sam.EYE_T, sam.EYE_U
HEAD_LEN, HEAD_R1 = 0.50, 0.105

SPEC = q.Spec(
    name="BohliniaAttica",
    leg_f=1.35, leg_h=1.28, length=1.05, girth=(0.21, 0.26), hump=0.10, hump_y=-0.40,
    leg_r=(0.075, 0.082), leg_taper=0.5, foot="hoof", stride=0.17,
    neck_len=1.10, neck_angle=55, neck_r=(0.185, 0.095),
    head_len=HEAD_LEN, head_r=(0.095, HEAD_R1), snout_r=(0.062, 0.067), head_pitch=32,
    eye_t=EYE_T, eye_u=EYE_U * HEAD_LEN / HEAD_R1, eye_r=0.026, ears="none",
    tail_len=0.46, tail_r=0.027, tail_tuft=0.044, tail_droop=0.95,
    horns=[dict(material="bone", t=0.30, s=sx * 0.095, u=0.15, surface=False, len=0.28, r=0.030,
                dir=(sx * 0.28, 0.6, 0.78), bend=(0, 0.15, -0.05), tip=0.013, knob=0.015,
                color=(0.48, 0.30, 0.19), tip_color=(0.21, 0.15, 0.10)) for sx in (-1, 1)],
    coat=(0.68, 0.50, 0.28), dark=(0.42, 0.28, 0.15), pale=(0.90, 0.84, 0.70),
    shag=0.0, countershade=0.65, voxel=0.019, max_tris=7200,
)

if __name__ == "__main__":
    q.main(SPEC)

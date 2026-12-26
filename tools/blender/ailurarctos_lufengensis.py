"""
Procedural Ailurarctos lufengensis (Late Miocene, Yunnan, China) for map colonies. A bamboo-eating bear on the giant panda line: stocky, round-headed, with a pseudothumb for gripping stems. Its real coat is unknown; a dark brown body with a pale face is used.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ailurarctos_lufengensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AilurarctosLufengensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="AilurarctosLufengensis",
    leg_f=0.30, leg_h=0.30, length=0.62, girth=(0.20, 0.22), belly=1.1,
    leg_r=(0.075, 0.08), leg_taper=0.75, foot="plantigrade", foot_r=1.15, stride=0.10,
    neck_len=0.10, neck_angle=14, neck_r=(0.17, 0.15),
    head_len=0.26, head_r=(0.085, 0.085), snout_r=(0.04, 0.04), head_pitch=20, eye_t=0.52, eye_u=0.5,
    ears="round", ear_size=0.06,
    tail_len=0.07, tail_r=0.035, tail_droop=0.8,
    coat=(0.20, 0.15, 0.11), dark=(0.10, 0.08, 0.06), pale=(0.72, 0.66, 0.55), countershade=0.2,
    pattern=q.face((0.78, 0.74, 0.64), t0=0.35, amount=0.8),
    shag=0.012, voxel=0.015, max_tris=6500,
)

if __name__ == "__main__":
    q.main(SPEC)

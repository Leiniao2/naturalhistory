"""
Procedural Hapalops elongatus (Early-Middle Miocene, Santa Cruz Formation,
Patagonia) for map colonies: a small, early ground sloth about the size of a
large dog, tens of millions of years before its giant relatives.

A lightly built, long-clawed quadruped (knuckle-walking on its forefeet) with
flexible limbs that let it climb as well as walk, a short, blunt head, small
rounded ears and a shortish tapering tail. Shaggy reddish-brown coat. Built
with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hapalops_elongatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HapalopsElongatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="HapalopsElongatus",
    leg_f=0.22, leg_h=0.23, length=0.60, girth=(0.145, 0.15), belly=1.05,
    leg_r=(0.050, 0.055), leg_taper=0.65, foot="knuckle", foot_r=1.1, stride=0.09,
    neck_len=0.16, neck_angle=16, neck_r=(0.095, 0.085),
    head_len=0.24, head_r=(0.072, 0.068), snout_r=(0.042, 0.040), head_pitch=24, jaw=1.0, cranium=0.95,
    eye_t=0.40, eye_u=0.5, eye_r=0.017,
    ears="round", ear_size=0.032,
    tail_len=0.28, tail_r=0.045, tail_droop=0.8,
    coat=(0.42, 0.28, 0.18), dark=(0.27, 0.18, 0.11), pale=(0.60, 0.46, 0.32), skin=(0.32, 0.24, 0.18),
    countershade=0.3, shag=0.009, voxel=0.011, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)

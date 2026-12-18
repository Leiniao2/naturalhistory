"""
Procedural marsupial lion (Thylacoleo carnifex, Pleistocene of Australia) for
map colonies.

A leopard-sized but very heavily built predator, pound for pound one of the
strongest-biting mammals known: a short, deep, cat-like head with blade-like
cheek teeth, extremely powerful forelimbs (with a huge thumb claw), a long,
thick tail and plantigrade-ish hind feet. Tawny coat; the dark stripes across
the back follow an Aboriginal rock painting thought to show it.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/thylacoleo_carnifex.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThylacoleoCarnifex.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="ThylacoleoCarnifex",
    # front higher than the hips (back slopes down to a low rump), massive forelimbs
    leg_f=0.46, leg_h=0.36, length=0.70, girth=(0.20, 0.23),
    leg_r=(0.088, 0.072), leg_taper=0.78, foot="paw", foot_r=1.3, stride=0.12,
    neck_len=0.14, neck_angle=22, neck_r=(0.17, 0.15),
    # short, deep, broad cat-like head: blunt snout, heavy jaw (skull refs: shorter than a lion's)
    head_len=0.23, head_r=(0.13, 0.14), snout_r=(0.07, 0.075), head_pitch=24, jaw=1.4, cranium=1.15,
    ears="round", ear_size=0.065,
    tail_len=0.62, tail_r=0.07, tail_droop=0.45,
    coat=(0.50, 0.36, 0.20), dark=(0.30, 0.21, 0.12), pale=(0.74, 0.64, 0.48),
    pattern=q.back_stripes((0.14, 0.10, 0.07), freq=9.0, amount=0.85, y0=0.0, y1=1.0),
    shag=0.004, voxel=0.015,
)

if __name__ == "__main__":
    q.main(SPEC)

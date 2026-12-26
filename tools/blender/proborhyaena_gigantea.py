"""
Procedural Proborhyaena gigantea (Late Oligocene, Deseadan, Bolivia and Uruguay)
for map colonies: the largest sparassodont known, a bear-sized meat-eating
marsupial relative, about 2 m long.

A heavy, deep-chested predator with massive jaws (bone-cracking cheek teeth and
long canines), a broad bear-like head on a thick neck, stocky plantigrade legs
and a short, thick tail. Dark grizzled brown coat. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proborhyaena_gigantea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProborhyaenaGigantea.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="ProborhyaenaGigantea",
    leg_f=0.42, leg_h=0.40, length=0.82, girth=(0.25, 0.26), belly=1.1,
    leg_r=(0.088, 0.095), leg_taper=0.62, foot="plantigrade", foot_r=1.25, stride=0.08,
    neck_len=0.19, neck_angle=8, neck_r=(0.18, 0.17),
    head_len=0.42, head_r=(0.165, 0.155), snout_r=(0.10, 0.09), head_pitch=12, jaw=1.45, cranium=1.1,
    eye_t=0.42, eye_u=0.48, eye_r=0.026,
    ears="round", ear_size=0.06,
    tail_len=0.24, tail_r=0.05, tail_droop=0.65,
    coat=(0.34, 0.27, 0.20), dark=(0.21, 0.17, 0.12), pale=(0.48, 0.41, 0.32), skin=(0.26, 0.21, 0.17),
    countershade=0.25, shag=0.009, voxel=0.018, max_tris=9000,
)

if __name__ == "__main__":
    q.main(SPEC)

"""
Procedural Megalictis ferox (Early Miocene, North America) for map colonies. A jaguar-sized, long-bodied mustelid with a broad bone-crushing skull, short powerful limbs and a long tail. Coat colour is unknown; a dark brown is used.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megalictis_ferox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegalictisFerox.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="MegalictisFerox",
    leg_f=0.25, leg_h=0.26, length=1.0, girth=(0.17, 0.17), belly=1.0,
    leg_r=(0.075, 0.075), leg_taper=0.7, foot="plantigrade", foot_r=1.15, stride=0.11,
    neck_len=0.14, neck_angle=10, neck_r=(0.15, 0.13),
    head_len=0.30, head_r=(0.10, 0.095), snout_r=(0.055, 0.05), head_pitch=14, eye_t=0.48, eye_u=0.55,
    ears="round", ear_size=0.05,
    tail_len=0.55, tail_r=0.05, tail_droop=0.4,
    coat=(0.30, 0.22, 0.15), dark=(0.17, 0.12, 0.08), pale=(0.5, 0.4, 0.3), countershade=0.35,
    shag=0.006, voxel=0.015, max_tris=6000,
)

if __name__ == "__main__":
    q.main(SPEC)

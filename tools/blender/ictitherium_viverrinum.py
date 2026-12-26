"""
Procedural Ictitherium viverrinum (Late Miocene, Eurasia) for map colonies. A slender, long-legged, civet-like early hyena about 1.2 m long with a pointed muzzle and a bushy tail. Coat is inferred: tawny with faint dark stripes.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ictitherium_viverrinum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IctitheriumViverrinum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


SPEC = q.Spec(
    name="IctitheriumViverrinum",
    leg_f=0.40, leg_h=0.38, length=0.65, girth=(0.11, 0.15), belly=0.9,
    leg_r=(0.04, 0.042), leg_taper=0.55, foot="paw", foot_r=1.0, stride=0.12,
    neck_len=0.14, neck_angle=14, neck_r=(0.10, 0.09),
    head_len=0.26, head_r=(0.06, 0.065), snout_r=(0.028, 0.032), head_pitch=14, eye_t=0.52, eye_u=0.6,
    ears="point", ear_size=0.07,
    tail_len=0.42, tail_r=0.04, tail_droop=0.65, tail_tuft=0.04,
    coat=(0.55, 0.45, 0.31), dark=(0.30, 0.23, 0.15), pale=(0.8, 0.72, 0.58), countershade=0.5,
    pattern=q.back_stripes((0.22, 0.17, 0.11), freq=10.0, amount=0.55),
    shag=0.007, voxel=0.011, max_tris=5500,
)

if __name__ == "__main__":
    q.main(SPEC)

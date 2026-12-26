"""
Procedural Tapirus polkensis (late Miocene - early Pliocene of North
America), a small dwarf tapir, for map colonies.

Built the same way as tapirus_indicus.py (short trunk via Spec.trunk_len),
smaller, and in a plain brown coat (unlike the living Malayan tapir, no
fossil evidence for a saddle pattern). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tapirus_polkensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TapirusPolkensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="TapirusPolkensis",
    leg_f=0.40, leg_h=0.43, length=0.66, girth=(0.155, 0.18), belly=1.05,
    leg_r=(0.05, 0.054), leg_taper=0.6, foot="pillar", foot_r=0.9, stride=0.08,
    neck_len=0.14, neck_angle=8, neck_r=(0.115, 0.088),
    head_len=0.22, head_r=(0.058, 0.055), snout_r=(0.028, 0.031), head_pitch=42, jaw=1.1,
    trunk_len=0.10, trunk_r=0.025, trunk_curl=0.25,
    eye_t=0.32, eye_u=0.26, eye_r=0.0105, ears="round", ear_size=0.048,
    tail_len=0.05, tail_r=0.013, tail_tuft=0.0, tail_droop=0.5,
    coat=(0.38, 0.30, 0.21), dark=(0.23, 0.18, 0.12), pale=(0.58, 0.49, 0.37),
    hoof_col=(0.15, 0.13, 0.11), countershade=0.4, voxel=0.011, max_tris=3800,
)

if __name__ == "__main__":
    q.main(SPEC)

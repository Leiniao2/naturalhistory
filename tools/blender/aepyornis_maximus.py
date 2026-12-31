"""
Procedural elephant bird (Aepyornis maximus, Pleistocene - Holocene of Madagascar, extinct about
1000 years ago) for map colonies.

The heaviest bird known (Vorombe/Aepyornis giants reached perhaps 700 kg and about 3 m tall):
a huge, barrel-like body of loose, hair-like brown plumage, tiny vestigial wings hidden in it,
massive pillar legs with three thick toes, a long but stout neck usually carried forward and
a small head with a short, sharp, conical bill. Its eggs, over 30 cm long, were the largest of
any animal. Built with nh_neo_bigbird.py, standing (stride 0). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aepyornis_maximus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AepyornisMaximus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="AepyornisMaximus",
    detail=True,
    hip=1.12, body=(0.40, 0.58, 0.46), body_tilt=8, leg_r=0.125,
    neck=((0, -0.42, 0.34), (0, -0.58, 0.72), (0, -0.66, 1.00)), neck_r=(0.14, 0.085, 0.065),
    head_r=0.08, beak_len=0.20, beak_h=0.10, hook=0.0, wing=0.0, tail=0.10,
    feather=(0.40, 0.29, 0.18), dark=(0.24, 0.16, 0.09), pale=(0.55, 0.44, 0.31),
    beak_col=(0.42, 0.38, 0.31), leg_col=(0.40, 0.36, 0.30), eye_col=(0.15, 0.10, 0.06), stride=0.0,
    shag=0.03, hair=1.0, hair_len=0.17, max_tris=12000, voxel=0.016,
)

if __name__ == "__main__":
    q.main(SPEC)

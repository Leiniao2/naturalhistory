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
    hip=0.95, body=(0.42, 0.58, 0.48), body_tilt=6, leg_r=0.13,
    neck=((0, -0.45, 0.32), (0, -0.62, 0.70), (0, -0.72, 0.98)), neck_r=(0.18, 0.11, 0.075),
    head_r=0.075, beak_len=0.15, beak_h=0.075, hook=0.0, wing=0.0, tail=0.10,
    feather=(0.40, 0.29, 0.18), dark=(0.24, 0.16, 0.09), pale=(0.55, 0.44, 0.31),
    beak_col=(0.55, 0.50, 0.40), leg_col=(0.40, 0.36, 0.30), eye_col=(0.15, 0.10, 0.06), stride=0.0,
    shag=0.03, hair=1.0, hair_len=0.20, max_tris=12000, voxel=0.016,
)

if __name__ == "__main__":
    q.main(SPEC)

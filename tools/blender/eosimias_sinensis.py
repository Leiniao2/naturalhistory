"""
Procedural Eosimias sinensis (Shanxi, China, middle Eocene, ~45 Ma) for map colonies. Built with nh_primate.py (nh_pal_quad).

A tiny early anthropoid of ~70-140 g, pygmy-marmoset-sized, an insect and nectar eater that
climbed on all fours along branches, with a long tail and a short flat face. Coat unknown:
grey-brown above, paler below (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eosimias_sinensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EosimiasSinensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "EosimiasSinensis", 0.21,
    snout=0.34,
    eye=0.12,
    ear=0.16,
    tail_len=0.85,
    tail_r=0.026,
    coat=(0.5, 0.42, 0.3),
    back=(0.38, 0.31, 0.22),
    pale=(0.78, 0.7, 0.58),
    pale_amt=0.6,
    face_col=(0.55, 0.42, 0.36),
)


if __name__ == "__main__":
    P.run(SPEC)

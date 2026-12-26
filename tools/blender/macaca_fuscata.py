"""
Procedural Macaca fuscata (Japanese macaque) (Japan, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

A stocky monkey with a short stub tail, thick grey-brown winter fur and a bare red face, the
northernmost non-human primate. Males reach ~11 kg; it walks and runs on all fours on the
ground and in trees.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/macaca_fuscata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MacacaFuscata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "MacacaFuscata", 0.9,
    tail_len=0.12,
    tail_r=0.04,
    width=0.14,
    depth=0.145,
    coat=(0.5, 0.46, 0.4),
    back=(0.4, 0.37, 0.32),
    pale=(0.68, 0.64, 0.57),
    pale_amt=0.5,
    face_col=(0.72, 0.42, 0.38),
    snout=0.5,
    ear=0.17,
)


if __name__ == "__main__":
    P.run(SPEC)

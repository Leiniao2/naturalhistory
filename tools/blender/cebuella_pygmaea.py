"""
Procedural Cebuella pygmaea (pygmy marmoset) (western Amazonia, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The smallest true monkey, ~14 cm and ~100 g, a tawny, banded-tail gum feeder with a short
snout and a mane of fur around the face. Claw-like nails let it cling to trunks while it
gnaws holes for sap.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cebuella_pygmaea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CebuellaPygmaea.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "CebuellaPygmaea", 0.21,
    tail_len=0.85,
    tail_r=0.03,
    snout=0.3,
    eye=0.13,
    ear=0.06,
    mane=0.05,
    coat=(0.55, 0.42, 0.22),
    back=(0.4, 0.3, 0.15),
    pale=(0.78, 0.66, 0.42),
    pale_amt=0.6,
    face_col=(0.48, 0.36, 0.3),
)


if __name__ == "__main__":
    P.run(SPEC, rings=((0.34,0.27,0.17),(0.1,0.08,0.06),8))

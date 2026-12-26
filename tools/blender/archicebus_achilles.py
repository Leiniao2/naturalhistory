"""
Procedural Archicebus achilles (Hubei, China, early Eocene, ~55 Ma) for map colonies. Built with nh_primate.py (nh_pal_quad).

The oldest known primate skeleton, a tiny day-active tree dweller of ~20-30 g with a long
tail, big forward eyes and a short snout, the size of a mouse lemur and close to the
ancestor of tarsiers and monkeys. Coat colour unknown: brown above, pale below (inferred).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archicebus_achilles.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchicebusAchilles.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "ArchicebusAchilles", 0.15,
    snout=0.38,
    eye=0.17,
    ear=0.17,
    tail_len=1.0,
    tail_bush=0.1,
    nose_pad=0.0,
    muzzle_col=None,
    coat=(0.44, 0.35, 0.26),
    back=(0.33, 0.26, 0.19),
    pale=(0.78, 0.7, 0.58),
    pale_amt=0.7,
)


if __name__ == "__main__":
    P.run(SPEC)

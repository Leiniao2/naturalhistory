"""
Procedural Microcebus berthae (Madame Berthe's mouse lemur) (western Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The smallest living primate, ~9 cm long and ~30 g, a nocturnal reddish-brown mouse lemur with
huge dark eyes, big thin ears and a long tail, living in the dry forest of Kirindy.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/microcebus_berthae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MicrocebusBerthae.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "MicrocebusBerthae", 0.2,
    eye=0.24,
    eye_pos=(0.22, -0.5, 0.07),
    ear=0.42,
    snout=0.3,
    snout_r=(0.22, 0.11),
    tail_len=0.8,
    tail_bush=0.15,
    muzzle_col=None,
    nose_pad=0.5,
    coat=(0.62, 0.42, 0.25),
    back=(0.5, 0.3, 0.16),
    pale=(0.88, 0.82, 0.72),
    pale_amt=0.8,
    iris=(0.2, 0.12, 0.05),
)


if __name__ == "__main__":
    P.run(SPEC)

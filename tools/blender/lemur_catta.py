"""
Procedural Lemur catta (ring-tailed lemur) (southern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The ring-tailed lemur: ~2.2 kg, grey above and white below with a white face, black eye patches and
a long tail of 13 black-and-white rings carried upright like a flag.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/lemur_catta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LemurCatta.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "LemurCatta", 0.85,
    eye=0.15,
    iris=(0.75, 0.45, 0.1),
    ear=0.16,
    snout=0.55,
    tail_len=0.9,
    tail_r=0.05,
    tail_bush=0.55,
    tail_angle=40,
    tail_curl=-30,
    coat=(0.52, 0.48, 0.46),
    back=(0.5, 0.42, 0.38),
    pale=(0.93, 0.91, 0.87),
    pale_amt=0.95,
    mask=(0.05, 0.05, 0.05),
    muzzle_col=(0.1, 0.08, 0.08),
    nose_col=(0.06, 0.05, 0.05),
)


if __name__ == "__main__":
    P.run(SPEC, rings=((0.92,0.9,0.86),(0.07,0.07,0.07),13), tip=(0.07,0.07,0.07))

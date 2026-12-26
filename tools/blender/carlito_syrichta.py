"""
Procedural Carlito syrichta (Philippine tarsier) (Philippines, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

A hand-sized nocturnal insect hunter (~13 cm, ~130 g) with the largest eyes for its body of any
mammal, fixed in the skull, huge swivelling ears, extremely long hind legs and ankles for
vertical leaps of 3 m or more, and a long, nearly naked tail with a tufted tip.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/carlito_syrichta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarlitoSyrichta.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "CarlitoSyrichta", 0.37,
    eye=0.34,
    eye_pos=(0.27, -0.5, 0.08),
    head_w=0.62,
    head_h=0.56,
    snout=0.28,
    snout_r=(0.22, 0.12),
    ear=0.4,
    ear_angle=30,
    hind_r=0.07,
    shin=0.85,
    hock=0.28,
    shoulder=0.42,
    hip=0.56,
    length=0.34,
    tail_len=1.05,
    tail_r=0.018,
    tail_bush=0.0,
    tail_tuft=0.02,
    nose_pad=0.0,
    muzzle_col=None,
    coat=(0.55, 0.46, 0.35),
    back=(0.42, 0.34, 0.26),
    pale=(0.75, 0.68, 0.57),
    pale_amt=0.5,
    iris=(0.3, 0.2, 0.08),
    eye_sink=0.2,
    orbit_rim=0.1,
    brow=0.1,
)


if __name__ == "__main__":
    P.run(SPEC)

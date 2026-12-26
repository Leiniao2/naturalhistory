"""
Procedural Archaeolemur majori (monkey lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The 'monkey lemur': a baboon-like ground-living lemur of ~18-26 kg with a short robust face,
large flat incisors instead of a tooth comb, strong jaws for hard food, and sturdy limbs
for walking on the ground as well as in trees.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeolemur_majori.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeolemurMajori.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "ArchaeolemurMajori", 1.25,
    length=0.5,
    shoulder=0.58,
    hip=0.57,
    width=0.14,
    depth=0.15,
    fore_r=0.048,
    hind_r=0.055,
    snout=0.46,
    snout_r=(0.3, 0.2),
    nose_col=(0.1, 0.08, 0.08),
    nostril_style='side',
    tail_len=0.9,
    tail_r=0.034,
    tail_angle=-20,
    tail_curl=-20,
    ear=0.12,
    coat=(0.38, 0.34, 0.3),
    back=(0.28, 0.25, 0.22),
    pale=(0.65, 0.6, 0.52),
    pale_amt=0.5,
    face_col=(0.3, 0.25, 0.22),
    eye_fwd=0.5,
    iris=(0.5, 0.3, 0.1),
)


if __name__ == "__main__":
    P.run(SPEC)

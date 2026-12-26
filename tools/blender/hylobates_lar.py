"""
Procedural Hylobates lar (lar gibbon) (Southeast Asia, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

A slender, tailless lesser ape of ~5.5 kg with very long arms (the highest arm-to-leg ratio
among apes), built for swinging under branches. Buff-coloured form with a dark face
ringed in pale fur, here shown standing on all fours (it walks upright on the ground).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hylobates_lar.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HylobatesLar.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "HylobatesLar", 0.8,
    length=0.4,
    shoulder=0.82,
    hip=0.55,
    width=0.1,
    depth=0.11,
    fore_r=0.036,
    hind_r=0.044,
    stride=0.08,
    neck_len=0.1,
    snout=0.3,
    ear=0.1,
    tail_len=0.0,
    coat=(0.72, 0.58, 0.38),
    back=(0.6, 0.47, 0.3),
    pale=(0.85, 0.76, 0.58),
    pale_amt=0.5,
    face_col=(0.14, 0.11, 0.1),
    eye=0.11,
)


if __name__ == "__main__":
    P.run(SPEC)

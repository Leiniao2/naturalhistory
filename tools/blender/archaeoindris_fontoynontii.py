"""
Procedural Archaeoindris fontoynontii (giant sloth lemur) (central Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

The largest known lemur, gorilla-sized at ~160 kg: a massive, long-limbed leaf-eater with a
heavy skull, a short muzzle and no tail, that climbed trees to feed but also came down to
walk on the ground.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeoindris_fontoynontii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeoindrisFontoynontii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Monkey", "ArchaeoindrisFontoynontii", 2.2,
    length=0.5,
    shoulder=0.6,
    hip=0.56,
    width=0.15,
    depth=0.18,
    belly=1.1,
    fore_r=0.052,
    hind_r=0.058,
    shin=0.75,
    foot_r=0.04,
    snout=0.4,
    snout_r=(0.32, 0.22),
    ear=0.1,
    tail_len=0.0,
    coat=(0.3, 0.22, 0.17),
    back=(0.22, 0.16, 0.12),
    pale=(0.5, 0.4, 0.32),
    pale_amt=0.4,
    face_col=(0.2, 0.16, 0.13),
    eye=0.09,
    nose_col=(0.08, 0.06, 0.05),
    eye_fwd=0.6,
    iris=(0.35, 0.22, 0.08),
)


if __name__ == "__main__":
    P.run(SPEC)

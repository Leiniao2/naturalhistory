"""
Procedural Palaeopropithecus ingens (sloth lemur) (Madagascar, Holocene (subfossil)) for map colonies. Built with nh_primate.py (nh_pal_quad).

A sloth lemur of ~45-55 kg: very long arms and hook-shaped hands and feet for hanging upside
down beneath branches, short legs, a vestigial tail and a leaf-eating dentition, moving
slowly through the dry forests of western Madagascar.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeopropithecus_ingens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeopropithecusIngens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "PalaeopropithecusIngens", 1.7,
    length=0.5,
    shoulder=0.82,
    hip=0.46,
    width=0.13,
    depth=0.15,
    fore_r=0.046,
    hind_r=0.046,
    shin=0.7,
    stride=0.07,
    snout=0.62,
    snout_r=(0.27, 0.15),
    ear=0.1,
    tail_len=0.06,
    tail_r=0.03,
    tail_bush=0.0,
    eye=0.12,
    nose_pad=0.6,
    muzzle_col=(0.15, 0.1, 0.08),
    coat=(0.36, 0.22, 0.17),
    back=(0.26, 0.15, 0.12),
    pale=(0.55, 0.4, 0.3),
    pale_amt=0.5,
    iris=(0.4, 0.25, 0.08),
)


if __name__ == "__main__":
    P.run(SPEC)

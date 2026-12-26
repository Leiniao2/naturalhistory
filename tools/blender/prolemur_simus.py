"""
Procedural Prolemur simus (greater bamboo lemur) (eastern Madagascar, living) for map colonies. Built with nh_primate.py (nh_pal_quad).

The greater bamboo lemur: ~2.7 kg, grey-brown with white ear tufts and cheeks, a short broad
muzzle and strong teeth to split giant bamboo, a specialist that eats the shoots and pith
of toxic bamboo.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/prolemur_simus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProlemurSimus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_primate as P  # noqa: E402

SPEC = P.make(
    "Strep", "ProlemurSimus", 0.85,
    snout=0.38,
    snout_flat=1.25,
    snout_r=(0.26, 0.14),
    ear=0.14,
    tail_len=0.8,
    tail_bush=0.5,
    coat=(0.46, 0.43, 0.37),
    back=(0.36, 0.33, 0.28),
    pale=(0.82, 0.78, 0.7),
    pale_amt=0.7,
    muzzle_col=(0.2, 0.17, 0.15),
    iris=(0.6, 0.4, 0.1),
)


if __name__ == "__main__":
    P.run(SPEC)

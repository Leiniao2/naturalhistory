"""
Procedural Dinofelis barlowi (Pliocene to Early Pleistocene, Africa) for map colonies.

A robust, jaguar-sized false sabre-tooth: heavy forelimbs, a powerful neck, stout upper canines only moderately long and a short tail. Coat colour unknown; dark tawny with faint spots is used.
Built with nh_sabretooth.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dinofelis_barlowi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DinofelisBarlowi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="DinofelisBarlowi",
    withers=0.88, croup=0.74, length=1.0, girth=1.06,
    fore=1.12, hind=0.95, paw=0.95, neck=1.0, head=0.9, head_z=0.03, muzzle=0.0,
    sabre=0.11, sabre_depth=0.03, sabre_flat=0.55,
    tail=((0, 0.0, 0.0), (0, 0.09, -0.06), (0, 0.15, -0.16), (0, 0.18, -0.25)), tail_r=(0.05, 0.044, 0.036, 0.032),
    coat=(0.50, 0.38, 0.24), coat_dark=(0.38, 0.28, 0.17), pale=(0.74, 0.66, 0.52),
    spots=0.3, spot=(0.2, 0.14, 0.09), tail_tip=0.4,
)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))

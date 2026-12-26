"""
Procedural Megantereon cultridens (Late Pliocene to Middle Pleistocene, Eurasia and Africa) for map colonies.

A jaguar-sized, forest-edge sabre-tooth with very powerful forelimbs, a short back and a short tail, long flattened upper canines reaching below the chin and a large chin flange.
Built with nh_sabretooth.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megantereon_cultridens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegantereonCultridens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="MegantereonCultridens",
    withers=0.86, croup=0.72, length=0.98, girth=1.0,
    fore=1.08, hind=0.9, paw=0.9, neck=0.95, head=0.88, head_z=0.04, muzzle=0.03,
    sabre=0.22, sabre_depth=0.024, sabre_flat=0.32,
    tail=((0, 0.0, 0.0), (0, 0.08, -0.06), (0, 0.13, -0.15), (0, 0.15, -0.23)), tail_r=(0.05, 0.042, 0.034, 0.03),
    coat=(0.60, 0.46, 0.30), coat_dark=(0.46, 0.34, 0.22), pale=(0.82, 0.74, 0.60),
    spots=0.25, spot=(0.30, 0.21, 0.13), tail_tip=0.3,
)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))

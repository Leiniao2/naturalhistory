"""
Procedural Homotherium latidens (Pleistocene, Eurasia and Africa) for map colonies.

A lion-sized scimitar-toothed cat with a sloping back, long forelimbs, a thick neck and short, broad, serrated upper canines; built for pursuit in open country.
Built with nh_sabretooth.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homotherium_latidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomotheriumLatidens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="HomotheriumLatidens",
    withers=0.96, croup=0.68, length=1.08, girth=1.0,
    fore=1.0, hind=0.9, paw=0.95, neck=0.9, head=0.88, head_z=0.0, muzzle=0.02,
    sabre=0.15, sabre_depth=0.034, sabre_flat=0.28,
    tail=((0, 0.0, 0.0), (0, 0.08, -0.05), (0, 0.13, -0.13)), tail_r=(0.05, 0.042, 0.034),
    coat=(0.66, 0.54, 0.38), coat_dark=(0.52, 0.41, 0.28), pale=(0.86, 0.80, 0.66),
    spots=0.0, tail_tip=0.3,
)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))

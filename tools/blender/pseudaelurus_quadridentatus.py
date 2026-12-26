"""
Procedural Pseudaelurus quadridentatus (Miocene, Eurasia and North America) for map colonies.

A cougar-sized early cat, about 30 kg: lithe, long-tailed and long-bodied with no sabres, the stem of both big cats and sabre-tooths. Plain tawny coat (real pattern unknown).
Built with nh_sabretooth.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pseudaelurus_quadridentatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PseudaelurusQuadridentatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402

SPEC = st.Spec(
    name="PseudaelurusQuadridentatus",
    withers=0.74, croup=0.72, length=1.08, girth=0.86,
    fore=0.9, hind=0.9, paw=0.86, neck=0.8, head=0.82, head_z=0.0, muzzle=0.0,
    sabre=0.03, sabre_depth=0.012, sabre_flat=0.5,
    tail=((0, 0.0, 0.0), (0, 0.18, -0.04), (0, 0.36, -0.14), (0, 0.5, -0.30), (0, 0.55, -0.45)), tail_r=(0.05, 0.043, 0.038, 0.034, 0.03),
    coat=(0.62, 0.48, 0.32), coat_dark=(0.47, 0.35, 0.22), pale=(0.85, 0.77, 0.62),
    spots=0.0, tail_tip=0.3,
)

if __name__ == "__main__":
    st.main(SPEC, ground=(0.48, 0.47, 0.30))

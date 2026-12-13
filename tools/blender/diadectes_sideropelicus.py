"""
Procedural Diadectes sideropelicus (Early Permian diadectid, ~3 m) for map colonies.

One of the first large plant-eating land vertebrates: a heavy, barrel-shaped body slung
low between short, massive sprawling legs, a short, deep, blunt head with peg-like front
teeth and a short thick tail. Olive-brown with paler belly and faint darker bands.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diadectes_sideropelicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Diadectes.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Diadectes",
    # Long, low barrel and a long tapering tail (~0.4 of length: AMNH mount of D. sideropelicus,
    # Diadectes_Scale.svg); body height ~0.23 of length; the trunk broad but not a ball.
    torso=[
        (-0.40, 0.240, 0.100, 0.088),
        (-0.32, 0.245, 0.130, 0.110),
        (-0.18, 0.255, 0.180, 0.130),
        (0.00, 0.260, 0.195, 0.135),
        (0.18, 0.250, 0.175, 0.122),
        (0.32, 0.230, 0.120, 0.092),
        (0.48, 0.190, 0.075, 0.064),
        (0.66, 0.140, 0.045, 0.040),
        (0.84, 0.095, 0.022, 0.021),
        (0.95, 0.070, 0.0, 0.0),
    ],
    # short, deep, blunt skull (~0.15 of length) with a near-vertical snout front
    head=[
        (-0.37, 0.272, 0.100, 0.092),
        (-0.45, 0.275, 0.094, 0.090),
        (-0.52, 0.265, 0.082, 0.080),
        (-0.575, 0.250, 0.064, 0.062),
        (-0.600, 0.240, 0.038, 0.040),
        (-0.612, 0.235, 0.0, 0.0),
    ],
    jaw=[
        (-0.40, 0.215, 0.08, 0.035),
        (-0.55, 0.205, 0.058, 0.028),
        (-0.60, 0.210, 0.0, 0.0),
    ],
    teeth=[(-0.605, -0.56, 3, 0.012, 0.006, True)],
    fore=pt.Limb(y=-0.24, z=0.19, x=0.15, upper=0.14, lower=0.15, sprawl=0.75, r=0.065,
                 foot=(0.050, 0.055, 0.018), toe_len=0.035, toe_r=0.013, claw=0.6),
    hind=pt.Limb(y=0.22, z=0.19, x=0.14, upper=0.15, lower=0.15, sprawl=0.72, r=0.072,
                 foot=(0.055, 0.065, 0.018), toe_len=0.04, toe_r=0.014, claw=0.6),
    eye=(0.076, -0.48, 0.305, 0.021), brow=0.4, nostril=(0.03, -0.595, 0.27),
    back=(0.34, 0.29, 0.17), flank=(0.50, 0.42, 0.27), belly=(0.74, 0.68, 0.50), mark=(0.22, 0.20, 0.13),
    pattern="bands", pattern_freq=16.0, pattern_amount=0.4,
    voxel=0.008, max_tris=10000, drop=0.03,
)

if __name__ == "__main__":
    pt.main(SPEC)

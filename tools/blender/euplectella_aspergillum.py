"""
Procedural Venus' flower basket (Euplectella aspergillum) for the map, Fixed style.

A deep-sea glass sponge: a tall, slightly flared, almost cylindrical lattice tube of fused
silica spicules, pale glassy white with a fine woven net pattern standing for the criss-crossing
spicule bundles, anchored to the muddy bottom by a tuft of long basal spicules. A small pair of
glassy shrimp-coloured dots mark the symbiotic shrimp pair caught inside the lattice.
Built on the shared Vauxia branch/hollow-tube plan (nh_vauxia.py). Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/euplectella_aspergillum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/VenusFlowerBasket.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vauxia as vx  # noqa: E402

PALETTE = dict(
    body=(0.88, 0.90, 0.92),
    shade=(0.70, 0.74, 0.78),
    fibre=(0.97, 0.98, 1.00),
    pore=(0.55, 0.60, 0.66),
    rim=(0.95, 0.96, 0.98),
    vent=(0.40, 0.44, 0.50),
    holdfast=(0.80, 0.78, 0.74),
)

BRANCHES = [
    vx.Branch(parent=-1, t=0.0, azim=0.0, tilt=2.0, length=1.05, r0=0.085, r1=0.11,
              upturn=0.9, start=(0.0, 0.0), depth=0.55),
]

HOLDFAST = [
    ((0.0, 0.0, 0.0), (0.03, 0.03, 0.05)),
    ((0.03, 0.01, -0.01), (0.012, 0.012, 0.09), 0.3),
    ((-0.025, 0.015, -0.01), (0.010, 0.010, 0.08), 1.1),
    ((0.01, -0.03, -0.01), (0.010, 0.010, 0.085), 2.0),
    ((-0.02, -0.02, -0.01), (0.009, 0.009, 0.07), 2.8),
]


def build():
    obj = vx.build("VenusFlowerBasket", BRANCHES, HOLDFAST, PALETTE,
                    wall=0.018, voxel=0.009, max_tris=5200, net_freq=20.0, seed=5, mud=None)
    return obj


if __name__ == "__main__":
    nh.run(build, "VenusFlowerBasket", ground=(0.30, 0.28, 0.26), background=(0.02, 0.05, 0.10),
           views=((30, 15), (0, 70), (-90, 5)))

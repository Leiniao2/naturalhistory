"""
Procedural yellow lattice sponge (Clathrina clathrus) for the map, Fixed style.

A small calcareous sponge: a loose, tangled cushion of many thin, anastomosing yellow tubes
growing from a shared base, with no single dominant growth direction. Built on the shared
Vauxia branch/hollow-tube plan (nh_vauxia.py), using many short, wandering, low-upturn
branches so the voxel fuse welds them into one tangled mass.
Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/clathrina_clathrus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/YellowLatticeSponge.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vauxia as vx  # noqa: E402

PALETTE = dict(
    body=(0.92, 0.78, 0.22),
    shade=(0.70, 0.56, 0.14),
    fibre=(0.98, 0.90, 0.50),
    pore=(0.55, 0.42, 0.10),
    rim=(0.96, 0.86, 0.40),
    vent=(0.42, 0.32, 0.08),
    holdfast=(0.60, 0.48, 0.16),
)


def make_branches(rng, n=22):
    branches = []
    for i in range(n):
        azim = rng.uniform(0, 360)
        tilt = rng.uniform(25, 70)
        length = rng.uniform(0.14, 0.26)
        r0 = rng.uniform(0.014, 0.020)
        start = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
        branches.append(vx.Branch(parent=-1, t=0.0, azim=azim, tilt=tilt, length=length,
                                   r0=r0, r1=r0 * 0.8, upturn=0.15, start=start, depth=0.2))
    return branches


def build():
    rng = random.Random(8)
    branches = make_branches(rng)
    holdfast = [((0.0, 0.0, 0.0), (0.09, 0.09, 0.02))]
    obj = vx.build("YellowLatticeSponge", branches, holdfast, PALETTE,
                    wall=0.007, voxel=0.011, max_tris=4200, net_freq=34.0, seed=8, mud=None)
    return obj


if __name__ == "__main__":
    nh.run(build, "YellowLatticeSponge", ground=(0.28, 0.24, 0.20), background=(0.01, 0.05, 0.09),
           views=((30, 25), (0, 75), (-90, 10)))

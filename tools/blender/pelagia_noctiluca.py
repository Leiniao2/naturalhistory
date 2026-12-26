"""
Procedural mauve stinger (Pelagia noctiluca) for the map (Swim style).

A small, warty, mauve-to-brown bell with long trailing tentacles and four long frilled oral
arms. Built on the shared round-bell medusa plan (nh_vg2_medusa.py), with the warty-bell option
and trailing marginal tentacles switched on.
Pivot at the body centre (mid-height of the bell).

Usage:
  blender --background --python tools/blender/pelagia_noctiluca.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MauveStinger.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vg2_medusa as med  # noqa: E402

SPEC = med.MedusaSpec(
    seed=9,
    profile=[(0.0, 0.17), (0.06, 0.165), (0.12, 0.15), (0.17, 0.12), (0.20, 0.07), (0.21, 0.0)],
    bell_col=(0.56, 0.38, 0.52),
    bell_edge=(0.74, 0.52, 0.70),
    subumb_col=(0.42, 0.26, 0.40),
    warty=True,
    wart_col=(0.36, 0.18, 0.30),
    margin_tent=(16, 0.02, 0.003),
    trail_tent=(8, 0.65, 0.006),
    oral_arms=(4, 0.55, 0.022),
    oral_col=(0.62, 0.30, 0.50),
    manubrium_col=(0.50, 0.28, 0.46),
    roughness=0.35,
)


def build():
    return med.build(SPEC, "MauveStinger")


if __name__ == "__main__":
    nh.run(build, "MauveStinger", background=(0.02, 0.08, 0.16), views=((30, 20), (0, 70), (-90, 5)))

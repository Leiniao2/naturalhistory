"""
Procedural moon jelly (Aurelia aurita) for the map (Swim style).

A broad, flat, saucer-shaped bell, translucent pale blue-white, with four pale orange
horseshoe-shaped gonads visible through the top. A dense fringe of hundreds of short, fine
tentacles lines the margin, and four short frilled oral arms trail beneath the centre.
Built on the shared round-bell medusa plan (nh_vg2_medusa.py).
Pivot at the body centre (mid-height of the bell).

Usage:
  blender --background --python tools/blender/aurelia_aurita.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MoonJelly.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vg2_medusa as med  # noqa: E402

SPEC = med.MedusaSpec(
    seed=3,
    profile=[(0.0, 0.10), (0.10, 0.095), (0.20, 0.08), (0.30, 0.05), (0.37, 0.02), (0.40, 0.0)],
    bell_col=(0.86, 0.90, 0.95),
    bell_edge=(0.95, 0.97, 1.00),
    subumb_col=(0.74, 0.80, 0.88),
    gonads=True,
    gonad_col=(0.90, 0.62, 0.30),
    margin_tent=(90, 0.07, 0.0028),
    trail_tent=(0, 0.0, 0.0),
    oral_arms=(4, 0.11, 0.028),
    oral_col=(0.80, 0.70, 0.82),
    manubrium_col=(0.78, 0.68, 0.78),
    roughness=0.3,
)


def build():
    return med.build(SPEC, "MoonJelly")


if __name__ == "__main__":
    nh.run(build, "MoonJelly", background=(0.03, 0.14, 0.20), views=((30, 20), (0, 80), (-90, 5)))

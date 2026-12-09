"""
Procedural diving bell spider (Argyroneta aquatica) for map colonies (Swim style).

The only spider that lives its whole life under water: a brown cephalothorax and legs, and a
dark, velvety abdomen wrapped in a film of trapped air that shines like quicksilver, so the
abdomen reads as a silver bubble. Long, slightly hairy hind legs (fringes on legs III and IV
used for swimming). Built with nh_ar_living_spider. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/argyroneta_aquatica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DivingBellSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "DivingBellSpider"
SILVER = (0.80, 0.84, 0.88)
SILVER_DARK = (0.38, 0.42, 0.48)
BROWN = (0.36, 0.24, 0.14)


def air_film(co, n, u, c):
    # quicksilver: bright where it faces the light/sky, dull blue-grey below, a sharp highlight
    k = nh.smoothstep(-0.6, 0.8, n.z * 0.7 + n.dot(sp.LIGHT_DIR) * 0.5)
    col = nh.lerp(SILVER_DARK, SILVER, k)
    if n.dot(sp.LIGHT_DIR) > 0.88:
        col = (0.98, 0.98, 1.0)
    return col


PARAMS = dict(
    base=0.10,
    ceph=(0.085, 0.11, 0.05),
    abd=(0.12, 0.20, 0.11), abd_lift=0.03,
    leg_r=0.015, leg_taper=0.4,
    legs=((-0.8, -0.55, 0.48, 0.22), (-0.3, -0.22, 0.56, 0.22),
          (0.2, 0.18, 0.56, 0.20), (0.7, 0.62, 0.50, 0.22)),
    palp_len=0.10, palp_r=0.013,
    cheli=(0.026, 0.04, 0.03),
    ceph_col=(0.42, 0.28, 0.15), ceph_dark=(0.16, 0.10, 0.06),
    abd_col=SILVER, abd_fn=air_film,
    leg_col=BROWN, leg_ring=(0.24, 0.15, 0.08),
    fringe=((0.26, 0.18, 0.12), 1.6),
    gloss=0.3, hairy=0.2,
)

if __name__ == "__main__":
    sp.run(PARAMS, NAME, grounded=False, background=(0.10, 0.22, 0.26),
           views=((35, 30), (0, 75), (-90, 10)))

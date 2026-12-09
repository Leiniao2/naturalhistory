"""
Procedural fringed jumping spider (Portia fimbriata) for map colonies.

A jumping spider: a high, box-shaped cephalothorax with the enormous, forward-facing pair of
principal eyes across its front (smaller eyes along the sides), a narrower, oval abdomen, and
long legs with dark fringes of hair on the tibiae (the "fringed" of its name) that, with its
mottled brown, tan and white colouring, make it look like a scrap of dead leaf. Hairy
pedipalps with pale tips. Built with nh_ar_living_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/portia_fimbriata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/FringedJumpingSpider.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ar_living_spider as sp  # noqa: E402

BROWN = (0.26, 0.17, 0.10)
TAN = (0.62, 0.46, 0.28)
WHITE = (0.86, 0.82, 0.74)
DARK = (0.09, 0.06, 0.04)


def abd(co, n, u, c):
    # mottled leaf-litter pattern: tan chevrons and white tufts on a brown ground
    if n.z > 0.2:
        if abs(u.x) < 0.25 and math.sin(u.y * 9.0) > 0.4:
            return TAN
        if 0.45 < abs(u.x) < 0.75 and -0.6 < u.y < 0.4 and math.sin(u.y * 7.0 + 1.0) > 0.5:
            return WHITE
    return c


PARAMS = dict(
    base=0.10,
    ceph=(0.12, 0.14, 0.09), ceph_box=0.3, ceph_front_h=0.35,
    abd=(0.095, 0.20, 0.08), abd_lift=0.0,
    leg_r=0.017, leg_taper=0.45,
    legs=((-0.8, -0.50, 0.42, 0.24), (-0.3, -0.18, 0.52, 0.22),
          (0.2, 0.15, 0.52, 0.22), (0.7, 0.52, 0.44, 0.26)),
    palp_len=0.12, palp_r=0.018,
    cheli=(0.03, 0.035, 0.035),
    ceph_col=(0.20, 0.13, 0.08), ceph_dark=DARK,
    abd_col=BROWN, abd_fn=abd,
    leg_col=(0.40, 0.29, 0.18), leg_ring=TAN,
    fringe=((0.14, 0.09, 0.05), 1.8),
    gloss=0.15, hairy=0.4,
    eyes="jumping", eye_col=(0.03, 0.03, 0.03), eye_shine=(0.65, 0.68, 0.62),
)

if __name__ == "__main__":
    sp.run(PARAMS, "FringedJumpingSpider", ground=(0.40, 0.33, 0.22),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

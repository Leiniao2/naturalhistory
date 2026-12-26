"""
Procedural labyrinth spider (Agelena labyrinthica, female) for map colonies.

A funnel-weaving spider of grassy meadows: a yellow-brown cephalothorax marked
with two broad dark longitudinal stripes, a pointed oval abdomen with a herringbone
pattern of pale chevrons, and long, slender, finely banded legs built for a
sudden, very fast dash. It sits in the mouth of a silk-lined funnel retreat
woven into the back of a large flat sheet web spread over grass, and shoots
out along the sheet the instant an insect lands on it, faster than almost
any other spider can move, hauling its catch back down into the funnel.
Built with nh_ar_living_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/agelena_labyrinthica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LabyrinthSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ar_living_spider as sp  # noqa: E402

TAN = (0.56, 0.42, 0.24)
DARKSTRIPE = (0.22, 0.15, 0.08)
CHEVRON = (0.74, 0.62, 0.42)


def abd(co, n, u, c):
    # a herringbone pattern of pale chevrons down the pointed abdomen's back
    if n.z > 0.2 and abs(u.y) < 0.92:
        f = (u.y * 6.0) % 1.0
        band = abs(u.x) < 0.55 - 0.30 * abs((f - 0.5) * 2)
        if band and f < 0.45:
            return CHEVRON
    return c


PARAMS = dict(
    base=0.095,
    ceph=(0.082, 0.100, 0.050),
    ceph_front_h=0.05,
    abd=(0.095, 0.165, 0.085), abd_lift=0.015,
    leg_r=0.015, leg_taper=0.42,
    legs=((-0.78, -0.62, 0.62, 0.26), (-0.28, -0.26, 0.74, 0.28),
          (0.22, 0.14, 0.68, 0.26), (0.72, 0.60, 0.60, 0.30)),
    palp_len=0.09, palp_r=0.013,
    cheli=(0.022, 0.032, 0.026),
    ceph_col=TAN, ceph_dark=DARKSTRIPE,
    abd_col=TAN, abd_fn=abd,
    leg_col=(0.50, 0.37, 0.20), leg_ring=DARKSTRIPE, leg_ring_w=0.10,
    leg_bands=((0.58, 0.44, 0.26), DARKSTRIPE, 4),
    gloss=0.3, hairy=0.15,
    eye_col=(0.03, 0.03, 0.02), eye_shine=(0.55, 0.55, 0.45),
)


if __name__ == "__main__":
    sp.run(PARAMS, "LabyrinthSpider", ground=(0.34, 0.38, 0.20),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

"""
Procedural southern black widow (Latrodectus mactans, female) for map colonies.

A cobweb spider: a small black cephalothorax, a huge, glossy, jet-black spherical abdomen
carried high and tipped up, with the red hourglass on its underside (shown where the belly
curves up at the sides and rear) and a small red spot above the spinnerets, and eight long,
thin, shiny black legs, the first and fourth pairs longest. Built with nh_ar_living_spider.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/latrodectus_mactans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SouthernBlackWidow.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ar_living_spider as sp  # noqa: E402

BLACK = (0.035, 0.03, 0.035)
RED = (0.85, 0.06, 0.04)


def abd(co, n, u, c):
    # red hourglass on the belly: two triangles meeting at a narrow waist, ventral only;
    # a small red spot on top just above the spinnerets
    # only on the downward-facing belly (n.z < -0.55), never wrapping up the front or sides
    if n.z < -0.55:
        w = 0.06 + 0.42 * abs(u.y + 0.05)
        if abs(u.x) < w and abs(u.y + 0.05) < 0.62 and abs(u.y + 0.05) > 0.04:
            return RED
    if 0.45 < u.y < 0.9 and abs(u.x) < 0.22 and u.z > 0.1:
        return RED
    return c


PARAMS = dict(
    base=0.10,
    ceph=(0.075, 0.09, 0.045),
    abd=(0.19, 0.20, 0.18), abd_lift=0.11, abd_tilt=0.35,
    leg_r=0.014, leg_taper=0.35,
    legs=((-0.8, -0.62, 0.52, 0.34), (-0.3, -0.25, 0.60, 0.30),
          (0.2, 0.10, 0.46, 0.24), (0.7, 0.58, 0.50, 0.36)),
    palp_len=0.09, palp_r=0.012,
    cheli=(0.02, 0.03, 0.025),
    ceph_col=(0.06, 0.05, 0.05), ceph_dark=(0.015, 0.012, 0.012),
    abd_col=BLACK, abd_fn=abd,
    leg_col=(0.05, 0.04, 0.04), leg_ring=(0.03, 0.025, 0.025),
    gloss=0.9,
    eye_col=(0.08, 0.02, 0.02),
)

if __name__ == "__main__":
    sp.run(PARAMS, "SouthernBlackWidow", ground=(0.62, 0.56, 0.42),
           views=((35, 30), (0, 75), (-90, 10), (20, -35)))

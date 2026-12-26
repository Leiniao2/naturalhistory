"""
Procedural European purse-web spider (Atypus affinis, female) for map colonies.

A mygalomorph spider related to tarantulas: dark glossy brown-black, with
downward-pointing chelicerae (mygalomorphs strike straight down, not
sideways), a small cluster of eyes on a low tubercle, short stout legs built
for digging rather than running, and a plump oval abdomen. It never leaves
its silk-lined burrow, which continues above ground as a closed silken tube
camouflaged with soil and leaf litter; it waits inside and bites straight
through the tube wall at anything that lands on it, then cuts an opening
with saw-toothed jaws to drag the prey in.
Built with nh_ar_living_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/atypus_affinis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PursewebSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ar_living_spider as sp  # noqa: E402

DARK = (0.055, 0.045, 0.045)
BROWN = (0.12, 0.09, 0.08)

PARAMS = dict(
    base=0.095,
    ceph=(0.070, 0.085, 0.045),
    abd=(0.080, 0.125, 0.075), abd_lift=0.01,
    leg_r=0.016, leg_taper=0.45,
    legs=((-0.75, -0.42, 0.46, 0.20), (-0.25, -0.16, 0.52, 0.22),
          (0.25, 0.10, 0.50, 0.20), (0.75, 0.42, 0.46, 0.22)),
    palp_len=0.085, palp_r=0.014, palp_walk=True,
    cheli=(0.026, 0.040, 0.034), cheli_forward=0.05,
    ceph_col=DARK, ceph_dark=(0.02, 0.016, 0.016),
    abd_col=BROWN, abd_fn=None,
    leg_col=(0.075, 0.06, 0.055), leg_ring=(0.04, 0.032, 0.03),
    gloss=0.55, hairy=0.1,
    eyes="tarantula", eye_col=(0.03, 0.03, 0.03), eye_shine=(0.4, 0.4, 0.38),
)


if __name__ == "__main__":
    sp.run(PARAMS, "PursewebSpider", ground=(0.30, 0.26, 0.18),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

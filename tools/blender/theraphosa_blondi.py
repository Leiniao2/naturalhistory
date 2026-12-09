"""
Procedural Goliath birdeater (Theraphosa blondi), the largest tarantula, for map colonies.

A heavy, hairy, brown mygalomorph: a broad, low cephalothorax with the eyes bunched on a small
central tubercle, big chelicerae pushed forward, leg-like pedipalps reaching the ground like a
fifth pair of legs, a large egg-shaped abdomen, and eight thick, evenly long legs with paler
rings at the joints. Matte, fuzzy brown colouring. Built with nh_ar_living_spider.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/theraphosa_blondi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GoliathBirdeater.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ar_living_spider as sp  # noqa: E402

BROWN = (0.30, 0.19, 0.12)
DARK = (0.16, 0.10, 0.07)
PALE = (0.62, 0.45, 0.32)


def abd(co, n, u, c):
    # a little darker on top toward the rear, with a faint bald (urticating hair) patch
    if n.z > 0.5 and u.y > -0.1 and abs(u.x) < 0.35:
        return tuple(x * 0.75 for x in c)
    return c


PARAMS = dict(
    base=0.07,
    ceph=(0.15, 0.16, 0.055), ceph_front_h=0.15,
    abd=(0.18, 0.22, 0.15), abd_lift=0.045,
    leg_r=0.034, leg_taper=0.55,
    legs=((-0.75, -0.42, 0.55, 0.20), (-0.25, -0.12, 0.66, 0.22),
          (0.25, 0.20, 0.64, 0.20), (0.75, 0.52, 0.54, 0.23)),
    palp_len=0.22, palp_r=0.030, palp_walk=True,
    cheli=(0.050, 0.065, 0.045), cheli_forward=0.03,
    ceph_col=(0.32, 0.22, 0.14), ceph_dark=DARK,
    abd_col=BROWN, abd_fn=abd,
    leg_col=BROWN, leg_ring=PALE,
    gloss=0.08, hairy=0.35,
    eyes="tarantula",
)

if __name__ == "__main__":
    sp.run(PARAMS, "GoliathBirdeater")

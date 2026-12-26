"""
Procedural Carolina wolf spider (Hogna carolinensis, female) for map colonies.

The largest wolf spider in North America: a mottled brown, hairy cephalothorax and
abdomen (no web-spinner's slender build - a sturdy, ground-running hunter), dark
underside, and eight stout legs built for speed and pouncing, not silk. Its most
distinctive feature is its eyes: a front row of four small ones, then an enormous
forward-facing pair that reflect light like headlights at night, and two more
medium eyes further back on top of the head. Built with nh_ar_living_spider, with
the oversized posterior median eyes added by hand (as portia_fimbriata.py adds its
own extra eye region).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hogna_carolinensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarolinaWolfSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

BROWN = (0.30, 0.21, 0.13)
DARK = (0.10, 0.07, 0.045)
TAN = (0.52, 0.40, 0.26)
BELLY = (0.09, 0.065, 0.05)
EYE_SHINE = (0.85, 0.80, 0.55)   # the famous reflective eye-shine


def abd(co, n, u, c):
    # a pale, dark-edged dorsal chevron/spear pattern down the mottled brown back
    if n.z > 0.15:
        band = abs(u.x) < 0.30 - 0.22 * max(0.0, u.y)
        if band and -0.75 < u.y < 0.75:
            return TAN if ((u.y * 6) % 1.0) < 0.55 else BROWN
    if n.z < -0.3:
        return BELLY
    return c


PARAMS = dict(
    base=0.11,
    ceph=(0.105, 0.125, 0.068),
    abd=(0.125, 0.175, 0.105), abd_lift=0.015,
    leg_r=0.021, leg_taper=0.40,
    legs=((-0.75, -0.50, 0.56, 0.24), (-0.25, -0.20, 0.64, 0.26),
          (0.25, 0.14, 0.62, 0.24), (0.75, 0.54, 0.58, 0.28)),
    palp_len=0.10, palp_r=0.016,
    cheli=(0.026, 0.038, 0.030),
    ceph_col=BROWN, ceph_dark=DARK,
    abd_col=BROWN, abd_fn=abd,
    leg_col=(0.26, 0.19, 0.12), leg_ring=DARK, leg_ring_w=0.16,
    gloss=0.12, hairy=0.4,
    eye_col=(0.03, 0.03, 0.02), eye_shine=EYE_SHINE,
)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, ceph_c, _ = sp.build_spider(p)
    cx, cy, cz = p["ceph"]
    top = cz
    front = ceph_c + Vector((0, -cy * 0.95, 0))
    # the two huge posterior median "headlight" eyes, set back and up from the small front row
    for s in (-1, 1):
        sp.spider_eye(mb, front + Vector((s * cx * 0.38, cy * 0.30, top * 0.78)), cx * 0.26, p, (s * 0.3, -0.7, 0.5))
    # a smaller posterior lateral pair further back on top of the head
    for s in (-1, 1):
        sp.spider_eye(mb, ceph_c + Vector((s * cx * 0.80, cy * 0.05, top * 0.95)), cx * 0.11, p, (s, 0.1, 0.6))
    return sp.finish(mb, "CarolinaWolfSpider", p["base"] + p["ceph"][2] * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "CarolinaWolfSpider", ground=(0.34, 0.30, 0.20),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

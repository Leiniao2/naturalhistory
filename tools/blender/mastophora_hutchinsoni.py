"""
Procedural bolas spider (Mastophora hutchinsoni, female) for map colonies.

A squat, lumpy orb-weaver of eastern North America that gave up spinning a web: by
day it sits motionless on a twig, cream, brown and white mottled, looking exactly
like a bird dropping; by night it releases a chemical blend that mimics the sex
pheromone of its moth prey almost exactly, luring males in, then swings a single
silk line tipped with a ball of glue - its "bolas" - to strike and stick them from
the air. Its legs are short and held close to its round body, nothing like a typical
spider's long, splayed stance. Built with nh_ar_living_spider. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/mastophora_hutchinsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BolasSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

CREAM = (0.80, 0.72, 0.58)
BROWN = (0.38, 0.28, 0.18)
WHITE = (0.90, 0.87, 0.78)


def abd(co, n, u, c):
    # a lumpy, bird-dropping-like mottle: pale cream ground with brown blotches and white flecks
    if n.z > -0.1:
        import math
        k = math.sin(u.x * 11.0 + u.y * 3.0) + math.sin(u.y * 7.0 - u.x * 2.0)
        if k > 0.7:
            return BROWN
        if k < -1.1:
            return WHITE
    return c


PARAMS = dict(
    base=0.085,
    ceph=(0.038, 0.042, 0.028),
    abd=(0.145, 0.170, 0.135), abd_lift=0.045, abd_tilt=0.10,
    leg_r=0.0105, leg_taper=0.4,
    # short legs held close to the body, not splayed out like a web-builder's
    legs=((-0.65, -0.14, 0.22, 0.14), (-0.15, -0.02, 0.26, 0.14),
          (0.25, 0.04, 0.24, 0.13), (0.65, 0.16, 0.20, 0.15)),
    palp_len=0.045, palp_r=0.008,
    cheli=(0.012, 0.018, 0.015),
    ceph_col=CREAM, ceph_dark=BROWN,
    abd_col=CREAM, abd_fn=abd,
    leg_col=(0.52, 0.40, 0.26), leg_ring=BROWN, leg_ring_w=0.18,
    gloss=0.15, hairy=0.1,
    eye_col=(0.03, 0.03, 0.02), eye_shine=(0.4, 0.38, 0.3),
)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, ceph_c, abd_c = sp.build_spider(p)
    # a pair of blunt dorsal humps on the lumpy abdomen (seen in photos), picking up the mottle
    ax, ay, az = p["abd"]
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(abd_c + Vector((s * ax * 0.42, -ay * 0.15, az * 0.55)),
                               (ax * 0.30, ay * 0.28, az * 0.30), 10, 7), sp.glossy(CREAM, BROWN, 0.1))
    return sp.finish(mb, "BolasSpider", p["base"] + p["ceph"][2] * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "BolasSpider", ground=(0.26, 0.30, 0.18),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

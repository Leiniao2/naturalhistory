"""
Procedural rufous net-casting spider (Deinopis subrufa, now Asianopis subrufa) for map
colonies.

A slender, stick-like spider of Australian bushland, mottled grey-brown to look like a
dead twig by day, when it hangs motionless, stretched out thin. By night it weaves a
small rectangular net of fine, stretchy, sticky silk, holds it spread between its long
front legs, and hangs head-down over the ground waiting with the net ready; when an
insect walks beneath it the spider snaps the net down over it like a casting hand net.
Its two posterior median eyes are the largest of any spider's, each gathering about
2000 times more light than a jumping spider's, giving it exceptional night vision.
Built with nh_ar_living_spider, with a stretched body and the giant downward-facing
eyes added by hand (as portia_fimbriata.py adds its own extra eye region).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/deinopis_subrufa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NetCastingSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

GREY = (0.42, 0.37, 0.30)
DARK = (0.18, 0.15, 0.11)
TWIG = (0.52, 0.44, 0.33)


def abd(co, n, u, c):
    if n.z > 0.1 and abs(u.y) < 0.85 and (u.y * 8) % 1.0 < 0.5:
        return TWIG
    return c


PARAMS = dict(
    base=0.085,
    ceph=(0.045, 0.110, 0.038),
    abd=(0.050, 0.260, 0.052), abd_lift=0.005,
    leg_r=0.0105, leg_taper=0.35,
    # legs I and II held far forward and long (to carry the net); III short and splayed; IV back
    legs=((-0.85, -1.05, 0.46, 0.20), (-0.35, -0.70, 0.56, 0.22),
          (0.30, 0.10, 0.40, 0.16), (0.80, 0.55, 0.42, 0.22)),
    palp_len=0.065, palp_r=0.009,
    cheli=(0.015, 0.024, 0.020),
    ceph_col=GREY, ceph_dark=DARK,
    abd_col=GREY, abd_fn=abd,
    leg_col=(0.40, 0.35, 0.27), leg_ring=DARK, leg_ring_w=0.14,
    gloss=0.08, hairy=0.25,
    eye_col=(0.03, 0.025, 0.02), eye_shine=(0.6, 0.55, 0.4),
)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, ceph_c, _ = sp.build_spider(p)
    cx, cy, cz = p["ceph"]
    top = cz
    front = ceph_c + Vector((0, -cy * 0.95, 0))
    # the two enormous posterior median eyes, close together on top of the head, facing down
    # and forward, as it hangs head-down over the ground at night
    for s in (-1, 1):
        sp.spider_eye(mb, front + Vector((s * cx * 0.42, cy * 0.15, top * 0.55)), cx * 0.52, p, (s * 0.2, -0.3, -0.9))
    for s in (-1, 1):  # small anterior and posterior lateral eyes
        sp.spider_eye(mb, front + Vector((s * cx * 0.85, -cy * 0.05, top * 0.20)), cx * 0.12, p, (s, -1, 0.1))
        sp.spider_eye(mb, ceph_c + Vector((s * cx * 0.90, cy * 0.35, top * 0.70)), cx * 0.10, p, (s, 0.3, 0.2))
    return sp.finish(mb, "NetCastingSpider", p["base"] + p["ceph"][2] * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "NetCastingSpider", ground=(0.30, 0.26, 0.18),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

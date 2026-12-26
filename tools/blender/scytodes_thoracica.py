"""
Procedural spitting spider (Scytodes thoracica, female) for map colonies.

A small, pale yellow spider with dark mottled markings, easily told apart from other
spiders by its cephalothorax: unusually tall and domed, because it is almost filled
by the paired glands that make both its venom and its glue in one organ, and by its
eyes, only six instead of eight, in three close-set pairs at the front. It does not
chase or trap prey: it rocks its body and sprays a zigzag of sticky, venom-laced silk
from its fangs over an insect from several body-lengths away, gluing it to the
ground before walking up to bite it. Long, thin, pale legs. Built with
nh_ar_living_spider, with the extra-tall domed carapace and six-eyed cluster added
by hand. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/scytodes_thoracica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SpittingSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

PALE = (0.80, 0.72, 0.52)
DARK = (0.32, 0.24, 0.14)


def abd(co, n, u, c):
    if n.z > 0.1 and abs(u.x) < 0.5 and (u.y * 3.0) % 1.0 < 0.4:
        return DARK
    return c


PARAMS = dict(
    base=0.075,
    # very tall, domed cephalothorax (houses the combined venom/glue glands)
    ceph=(0.062, 0.068, 0.072), ceph_front_h=0.15,
    abd=(0.060, 0.090, 0.055), abd_lift=0.01,
    leg_r=0.010, leg_taper=0.45,
    legs=((-0.78, -0.55, 0.62, 0.30), (-0.28, -0.22, 0.70, 0.32),
          (0.22, 0.12, 0.64, 0.30), (0.72, 0.50, 0.56, 0.34)),
    palp_len=0.07, palp_r=0.010,
    cheli=(0.015, 0.022, 0.020),
    ceph_col=PALE, ceph_dark=(0.42, 0.33, 0.20),
    abd_col=PALE, abd_fn=abd,
    leg_col=(0.72, 0.64, 0.46), leg_ring=DARK, leg_ring_w=0.10,
    gloss=0.3, hairy=0.05,
    eye_col=(0.04, 0.03, 0.02), eye_shine=(0.5, 0.45, 0.35),
)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, ceph_c, _ = sp.build_spider(p)
    cx, cy, cz = p["ceph"]
    top = cz * (1.0 + p["ceph_front_h"] * 0.6)
    front = ceph_c + Vector((0, -cy * 0.95, 0))
    # six eyes in three close-set pairs along the front edge (not the usual eight)
    for s in (-1, 1):
        for dy, dz, r in ((0.0, 0.30, 0.040), (0.10, 0.42, 0.036), (0.18, 0.52, 0.034)):
            sp.spider_eye(mb, front + Vector((s * cx * (0.22 + dy), -cy * 0.02, top * dz)), cx * r, p, (0, -1, 0.6))
    return sp.finish(mb, "SpittingSpider", p["base"] + p["ceph"][2] * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "SpittingSpider", ground=(0.30, 0.26, 0.18),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

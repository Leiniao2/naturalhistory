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
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402


def leg_joints(p, s, i):
    """Hip, knee, ankle and foot of leg i on side s, as nh_ar_living_spider.build_spider places them."""
    cx, cy, cz = p["ceph"]
    ax, ay, az = p["abd"]
    base = p["base"]
    ceph_c = Vector((0.0, -ay * 0.6 - cy * 0.25, base + cz))
    hy_f, reach, splay, knee_h = p["legs"][i]
    hip = Vector((s * cx * 0.85, ceph_c.y + hy_f * cy * 0.8, base + cz * 0.5))
    foot = Vector((s * splay, hip.y + reach, 0.0))
    knee = Vector((s * (cx + (splay - cx) * 0.40), hip.y + reach * 0.38, base + knee_h))
    ankle = Vector((s * (cx + (splay - cx) * 0.80), hip.y + reach * 0.80, base + knee_h * 0.35))
    return hip, knee, ankle, foot


def hair_fringe(mb, a, b, r, depth, col, up=0.35):
    """A flat brush of long hairs along the segment a->b: a thin, leaf-shaped blade standing
    below (and a lower one above) the leg, like the fringes seen on the living spider."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    down = side.cross(d).normalized()
    if down.z > 0:
        down = -down
    L = (b - a).length
    for k, sgn in ((1.0, 1.0), (up, -1.0)):
        if k <= 0:
            continue
        c = a.lerp(b, 0.5) + down * sgn * (r + depth * k * 0.5)
        blade = nh.uv_ellipsoid((0, 0, 0), (r * 0.35, L * 0.42, depth * k * 0.55), 8, 6)
        m = Matrix((side, d, down * sgn)).transposed().to_4x4()
        m.translation = c
        nh.transform(blade, m)
        mb.add(blade, col)

BROWN = (0.26, 0.17, 0.10)
TAN = (0.62, 0.46, 0.28)
WHITE = (0.86, 0.82, 0.74)
PALE = (0.80, 0.70, 0.52)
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
    abd=(0.085, 0.155, 0.075), abd_lift=0.01,
    leg_r=0.017, leg_taper=0.45,
    # knees held high (photos): a spiky, stilted stance
    legs=((-0.8, -0.50, 0.42, 0.33), (-0.3, -0.18, 0.52, 0.30),
          (0.2, 0.15, 0.52, 0.30), (0.7, 0.52, 0.44, 0.34)),
    palp_len=0.12, palp_r=0.018,
    cheli=(0.03, 0.035, 0.035),
    ceph_col=(0.20, 0.13, 0.08), ceph_dark=DARK,
    abd_col=BROWN, abd_fn=abd,
    leg_col=(0.40, 0.29, 0.18), leg_ring=TAN,
    fringe=None,   # flat hair fringes added below, on legs I and II only
    gloss=0.15, hairy=0.4,
    eyes="jumping", eye_col=(0.03, 0.03, 0.03), eye_shine=(0.65, 0.68, 0.62),
)

FRINGE = (0.12, 0.08, 0.05)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, _, _ = sp.build_spider(p)
    r = p["leg_r"]
    cx, cy, cz = p["ceph"]
    ay = p["abd"][1]
    ceph_c = Vector((0.0, -ay * 0.6 - cy * 0.25, p["base"] + cz))
    top = cz * (1.0 + p["ceph_front_h"] * 0.6)
    for s in (-1, 1):
        # the high eye region: the posterior eyes sit on the raised carapace corners, not in the air
        mb.add(nh.uv_ellipsoid(ceph_c + Vector((s * cx * 0.66, -cy * 0.05, top * 0.45)),
                               (cx * 0.26, cy * 0.34, top * 0.42), 10, 7), sp.glossy(p["ceph_col"], DARK, 0.15))
        # dark fringes of long hair on the tibiae of the front legs (bigger on I), a thin one on the femur of I
        for i, depth in ((0, 0.075), (1, 0.05), (2, 0.03), (3, 0.03)):
            hip, knee, ankle, foot = leg_joints(p, s, i)
            hair_fringe(mb, knee.lerp(ankle, 0.08), knee.lerp(ankle, 0.85), r * 0.8, depth, FRINGE, up=0.45)
        hip, knee, ankle, foot = leg_joints(p, s, 0)
        hair_fringe(mb, hip.lerp(knee, 0.35), hip.lerp(knee, 0.9), r * 0.8, 0.035, FRINGE, up=0.5)
        # pale, tufted pedipalps held in front of the face (conspicuous in photos)
        pl = p["palp_len"]
        pfront = ceph_c + Vector((0, -cy * (1.0 + p["ceph_box"]) * 0.97, 0))
        root = pfront + Vector((s * cx * 0.45, cy * 0.05, -cz * 0.35))
        for t, rr in ((0.55, 0.22), (0.85, 0.26)):
            c = root + Vector((s * pl * 0.3, -pl * 0.85, pl * 0.2)) * t
            mb.add(nh.uv_ellipsoid(c, (pl * rr * 0.8, pl * rr, pl * rr * 0.9), 8, 6), sp.glossy(PALE, TAN, 0.1, 0.4))
        # whitish and tan tufts on the carapace and abdomen (dead-leaf scraps)
        for (dx, dy, dz, rr, col) in ((0.55, 0.25, 0.85, 0.22, WHITE), (0.3, 0.6, 0.75, 0.18, TAN)):
            mb.add(nh.uv_ellipsoid(ceph_c + Vector((s * cx * dx, cy * dy, cz * dz)), (cx * rr, cy * rr * 0.8, cz * rr * 0.6), 8, 5),
                   sp.glossy(col, None, 0.1, 0.5))
    return sp.finish(mb, "FringedJumpingSpider", p["base"] + p["ceph"][2] * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "FringedJumpingSpider", ground=(0.40, 0.33, 0.22),
           views=((35, 30), (0, 75), (-90, 10), (0, 15)))

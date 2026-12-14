"""
Procedural diving bell spider (Argyroneta aquatica) for map colonies (Swim style).

The only spider that lives its whole life under water: a brown cephalothorax and legs, and a
dark, velvety abdomen wrapped in a film of trapped air that shines like quicksilver, so the
abdomen reads as a silver bubble. Long, slightly hairy hind legs (fringes on legs III and IV
used for swimming). Built with nh_ar_living_spider. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/argyroneta_aquatica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DivingBellSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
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

NAME = "DivingBellSpider"
SILVER = (0.80, 0.84, 0.88)
SILVER_DARK = (0.38, 0.42, 0.48)
BROWN = (0.36, 0.24, 0.14)


def air_film(co, n, u, c):
    # quicksilver: bright where it faces the light/sky, dull blue-grey below, a sharp highlight
    k = nh.smoothstep(-0.6, 0.8, n.z * 0.7 + n.dot(sp.LIGHT_DIR) * 0.5)
    col = nh.lerp(SILVER_DARK, SILVER, k)
    if n.dot(sp.LIGHT_DIR) > 0.88:
        col = (0.98, 0.98, 1.0)
    return col


PARAMS = dict(
    base=0.10,
    ceph=(0.095, 0.135, 0.055),
    abd=(0.115, 0.175, 0.10), abd_lift=0.03,
    leg_r=0.015, leg_taper=0.4,
    legs=((-0.8, -0.55, 0.48, 0.22), (-0.3, -0.22, 0.56, 0.22),
          (0.2, 0.18, 0.56, 0.20), (0.7, 0.62, 0.50, 0.22)),
    palp_len=0.10, palp_r=0.013,
    cheli=(0.026, 0.04, 0.03),
    ceph_col=(0.42, 0.28, 0.15), ceph_dark=(0.16, 0.10, 0.06),
    abd_col=SILVER, abd_fn=air_film,
    leg_col=BROWN, leg_ring=(0.24, 0.15, 0.08),
    fringe=None,   # swimming-hair fringes added below, on legs III and IV only
    gloss=0.3, hairy=0.2,
)

FRINGE = (0.30, 0.21, 0.13)


def build():
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, _, _ = sp.build_spider(p)
    r = p["leg_r"]
    for s in (-1, 1):
        # rows of long swimming hairs on the tibiae and metatarsi of legs III and IV
        for i in (2, 3):
            hip, knee, ankle, foot = leg_joints(p, s, i)
            hair_fringe(mb, knee.lerp(ankle, 0.1), knee.lerp(ankle, 0.9), r * 0.7, 0.022, FRINGE, up=0.6)
            hair_fringe(mb, ankle.lerp(foot, 0.1), ankle.lerp(foot, 0.75), r * 0.5, 0.016, FRINGE, up=0.6)
    return sp.finish(mb, NAME, p["base"] + p["ceph"][2] * 0.5, False)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.10, 0.22, 0.26), views=((35, 30), (0, 75), (-90, 10)))

"""
Procedural camel spider (Galeodes arabs, a solifuge) for map colonies.

A solifuge: a big, high, rounded head (propeltidium) carrying two small eyes on a central
tubercle and, in front, the enormous pair of pincer-jaws (chelicerae) pointing forward, each
with an upper and a lower toothed finger tipped dark red-brown; long, thick, leg-like
pedipalps held out in front with pale sucker tips; thin first legs held up as feelers; three
pairs of long walking legs; and a large, soft, segmented abdomen. Sandy yellow-tan and hairy,
the abdomen darker grey-brown on top. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/galeodes_arabs.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CamelSpider.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "CamelSpider"
SAND = (0.86, 0.58, 0.30)            # G. arabs: orange-tan prosoma and legs (r01, r03)
SAND_DARK = (0.45, 0.33, 0.18)
ABD_TOP = (0.26, 0.24, 0.26)          # dark grey abdomen dorsum
JAW = (0.72, 0.52, 0.30)
JAW_TIP = (0.30, 0.12, 0.06)
PALP_TIP = (0.95, 0.90, 0.78)
EYE = (0.03, 0.03, 0.03)

BASE = 0.11


def hairy(c, d=None):
    return sp.glossy(c, d or tuple(x * 0.5 for x in c), gloss=0.1, hairy=0.35)


def build():
    mb = nh.MeshBuilder()
    # ---- head (propeltidium): high and rounded, and the small thoracic segments behind it
    head = Vector((0, -0.20, BASE + 0.085))
    mb.add(nh.uv_ellipsoid(head, (0.115, 0.11, 0.085), 18, 10, deform=lambda n: 0.8 if n.z < 0 else 1.0),
           hairy(SAND))
    for i, (y, w) in enumerate(((-0.095, 0.075), (-0.055, 0.07))):
        mb.add(nh.uv_ellipsoid((0, y, BASE + 0.05), (w, 0.035, 0.04), 12, 6), hairy(SAND))
    # eye tubercle
    t = head + Vector((0, -0.075, 0.075))
    mb.add(nh.uv_ellipsoid(t, (0.022, 0.018, 0.016), 8, 5), hairy(SAND_DARK))
    for s in (-1, 1):
        mb.add(nh.ellipsoid(t + Vector((s * 0.011, -0.008, 0.008)), (0.009,) * 3, 2), EYE)

    # ---- chelicerae: huge, forward, each with an upper and a lower finger
    for s in (-1, 1):
        root = Vector((s * 0.058, -0.25, BASE + 0.075))
        mid = root + Vector((s * 0.006, -0.15, 0.010))
        mb.add(nh.tube([root - Vector((0, -0.04, 0)), root, mid, mid + Vector((0, -0.05, -0.005))],
                       [0.052, 0.072, 0.066, 0.046], sides=12, scale_xy=(0.8, 1.0)), hairy(JAW))
        jaw_end = mid + Vector((0, -0.05, 0))

        def finger(z_dir):
            pts = [jaw_end + Vector((0, 0, 0.016 * z_dir)), jaw_end + Vector((0, -0.05, 0.034 * z_dir)),
                   jaw_end + Vector((0, -0.11, 0.026 * z_dir)), jaw_end + Vector((0, -0.14, -0.004 * z_dir))]
            return pts
        up, lo = finger(1), finger(-1)
        mb.add(nh.tube(up, [0.026, 0.020, 0.013, 0.0], sides=6),
               nh.horn_gradient(up[0], up[-1], JAW, JAW_TIP, 0.1))
        mb.add(nh.tube(lo, [0.023, 0.018, 0.012, 0.0], sides=6),
               nh.horn_gradient(lo[0], lo[-1], JAW, JAW_TIP, 0.1))
        # teeth on the inner edges
        for k in range(3):
            a = up[1].lerp(up[2], k / 2.5)
            mb.add(nh.tube([a, a + Vector((0, 0, -0.016))], [0.005, 0.0], sides=4), JAW_TIP)

    # ---- pedipalps: long, thick, leg-like, reaching forward, sucker tips
    for s in (-1, 1):
        root = Vector((s * 0.09, -0.24, BASE + 0.03))
        pts = [root, root + Vector((s * 0.10, -0.10, 0.10)), root + Vector((s * 0.15, -0.36, 0.11)),
               root + Vector((s * 0.18, -0.62, 0.07)), Vector((s * 0.24, -0.98, 0.02))]
        sp.segment_leg(mb, pts, [0.028, 0.027, 0.025, 0.022, 0.020], hairy(SAND), SAND_DARK, 7)
        mb.add(nh.ellipsoid(pts[-1] + Vector((0, -0.005, 0.0)), (0.022, 0.026, 0.018), 2), PALP_TIP)

    # ---- legs: I thin feelers held up and forward, II-IV long walking legs
    for s in (-1, 1):
        root = Vector((s * 0.10, -0.19, BASE + 0.03))
        pts = [root, root + Vector((s * 0.14, -0.04, 0.09)), root + Vector((s * 0.24, -0.20, 0.07)),
               root + Vector((s * 0.30, -0.36, 0.0)), Vector((s * 0.37, -0.50, 0.004))]
        sp.segment_leg(mb, pts, [0.016, 0.014, 0.012, 0.009, 0.005], hairy(SAND), SAND_DARK, 6)
        for k, (hy, reach, splay, kh, rr) in enumerate(((-0.12, -0.06, 0.60, 0.13, 0.018),
                                                        (-0.07, 0.18, 0.64, 0.13, 0.019),
                                                        (-0.03, 0.50, 0.58, 0.15, 0.021))):
            hip = Vector((s * 0.085, hy, BASE + 0.03))
            foot = Vector((s * splay, hy + reach, 0.0))
            knee = Vector((s * splay * 0.42, hy + reach * 0.35, BASE + kh))
            ankle = Vector((s * splay * 0.80, hy + reach * 0.78, BASE + kh * 0.35))
            sp.segment_leg(mb, [hip, knee, ankle, foot], [rr, rr * 0.95, rr * 0.7, rr * 0.35],
                           hairy(SAND), SAND_DARK, 6)

    # ---- abdomen: big, soft, segmented, darker on top
    ac = Vector((0, 0.22, BASE + 0.065))
    ax, ay, az = 0.105, 0.27, 0.080

    smooth_sand = sp.glossy(SAND, tuple(x * 0.5 for x in SAND), gloss=0.1)

    def abd_col(co, n):
        v = (co.y - ac.y) / ay
        c = smooth_sand(co, n)
        if n.z > 0.25:
            c = nh.lerp(c, ABD_TOP, 0.85)
        if ((v + 1.0) * 4.5) % 1.0 < 0.18:
            c = tuple(x * 0.6 for x in c)
        return c

    def abd_def(n):
        return (0.85 if n.z < 0 else 1.0) * (1.0 + 0.045 * max(0.0, math.cos((n.y * 0.5 + 0.5) * 9 * math.pi)) - 0.02) * (1.0 - 0.12 * max(0.0, n.y) ** 2)
    mb.add(nh.uv_ellipsoid(ac, (ax, ay, az), 20, 40, deform=abd_def), abd_col)
    return sp.finish(mb, NAME, BASE + 0.03)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.80, 0.68, 0.48), views=((35, 30), (0, 75), (-90, 10), (0, 15)))

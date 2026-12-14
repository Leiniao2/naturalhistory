"""
Procedural Confuciusornis sanctus (Early Cretaceous bird, Jehol Biota, north-eastern China), flying.

A crow-sized early bird and the oldest known with a toothless horny beak. Its wings still
carried three clawed fingers (the big thumb claw shows at the wrist), it had a short tail
stump (pygostyle) and many specimens, probably males, bear a pair of very long ribbon-like
tail feathers. Melanosomes suggest a patchwork of dark and brownish plumage with paler
spots on the wings and neck.
Pivot at the body centre, faces -Y, wings spread.

Usage:
  blender --background --python tools/blender/confuciusornis_sanctus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Confuciusornis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402

DARK = (0.14, 0.11, 0.09)
BROWN = (0.42, 0.28, 0.17)
PALE = (0.82, 0.76, 0.66)
BEAK = (0.20, 0.18, 0.16)


def body_paint(co, n):
    c = cc.countershade(n, BROWN, BROWN, DARK)
    c = nh.lerp(c, PALE, 0.5 * nh.smoothstep(-0.3, -0.7, n.z))  # paler underside
    return cc.mottle(c, co, 0.1)


def wing_col(co, n):
    x = abs(co.x)
    c = nh.lerp(BROWN, DARK, nh.smoothstep(0.25, 0.5, x))
    c = nh.lerp(c, PALE, 0.35 * (1 - nh.smoothstep(0.15, 0.35, x)) * (0.5 + 0.5 * math.sin(co.y * 40.0)))
    k = 0.5 + 0.5 * math.sin(x * 60.0)
    return tuple(v * (0.85 + 0.25 * k) for v in c)


def make():
    axis = [(0.20, 0.0, 0.0, 0.0), (0.17, 0.0, 0.02, 0.015), (0.10, 0.0, 0.06, 0.055),
            (-0.02, 0.0, 0.075, 0.075), (-0.12, 0.02, 0.06, 0.06), (-0.18, 0.05, 0.035, 0.035),
            (-0.23, 0.07, 0.04, 0.04), (-0.28, 0.065, 0.03, 0.03), (-0.33, 0.055, 0.0, 0.0)]
    f = fl.Flier(name="Confuciusornis", axis=axis, paint=body_paint, eye=(0.028, -0.245, 0.085, 0.009),
                 eye_col=(0.2, 0.12, 0.06), disp=cc.fuzz_disp(0.003, 60.0), voxel=0.008)
    up = Vector((0, 0, 1))

    def wing(mb, sx):
        # short secondaries in a ragged fan along the arm, then very long primaries (>3.5x the
        # hand, longer than in any living bird) fanning from the hand into a long, broad tip
        arm = cc.polyline([(sx * 0.04, -0.08, 0.03), (sx * 0.16, -0.11, 0.05), (sx * 0.28, -0.115, 0.065)], 26)
        pairs = []
        for i, p in enumerate(arm):
            t = i / (len(arm) - 1)
            d = Vector((sx * (0.03 + 0.4 * t ** 2), 1.0, 0.0)).normalized()
            k = 0.12 + 0.05 * math.sin(math.pi * min(1.0, 0.15 + 0.8 * t)) ** 0.7
            k *= 1.0 if i % 2 == 0 else 0.92
            pairs.append((p, p + d * k + up * (-0.04 * k)))
        mb.add(cc.ribbon(pairs, 0.006, normal_hint=up), wing_col)
        for j in range(11):
            u = j / 10
            root = Vector((sx * (0.24 + 0.09 * u), -0.115 + 0.004 * u, 0.064 + 0.008 * u))
            d = Vector((sx * (0.75 + 0.55 * u), 0.85 - 0.85 * u, 0.04 + 0.03 * u)).normalized()
            L = 0.20 + 0.13 * math.sin(math.pi * min(1.0, 0.25 + 0.8 * u)) ** 0.6
            side = d.cross(up).normalized()
            pr = []
            for q in range(6):
                v = q / 5
                c = root + d * L * v
                w = (0.046 - 0.010 * u) * (0.6 + 0.4 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * v))) * (1 - 0.6 * v ** 3)
                pr.append((c - side * w * 0.35, c + side * w))
            mb.add(cc.ribbon(pr, 0.004, normal_hint=up), wing_col)

    def crisp(mb, f):
        for sx in (1, -1):
            wing(mb, sx)
        mb.add(nh.ellipsoid((0, -0.31, 0.055), (0.016, 0.04, 0.016), subdivisions=2), BEAK)
        # tail fan stub and the two long ribbon feathers
        mb.add(cc.ribbon([((-0.03, 0.16, 0.0), (0.03, 0.16, 0.0)), ((-0.05, 0.26, 0.0), (0.05, 0.26, 0.0))],
                         0.006), DARK)
        for sx in (1, -1):
            pts = cc.bezier_pts((sx * 0.01, 0.17, 0.0), (sx * 0.03, 0.45, -0.02), (sx * 0.05, 0.80, 0.01), 12)
            pairs = []
            for i, p in enumerate(pts):
                w = 0.004 if i < 9 else 0.016
                pairs.append((p - Vector((w, 0, 0)), p + Vector((w, 0, 0))))
            mb.add(cc.ribbon(pairs, 0.004), DARK)
            # big curved claw of the first finger at the wrist
            base = Vector((sx * 0.20, -0.12, 0.058))
            mb.add(cc.cone(base, base + Vector((sx * 0.005, -0.035, -0.012)), 0.007, sides=6), cc.CLAW)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "Confuciusornis")

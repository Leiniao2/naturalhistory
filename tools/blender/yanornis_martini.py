"""
Procedural Yanornis martini (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning, China),
flying. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

An early ornithuromorph (the branch leading to modern birds), chicken-sized with a long, low
snout lined with many small teeth in both jaws, a fairly long neck, a modern-looking
fan of tail feathers on a short pygostyle and long wings. Specimens with fish in the stomach
show it fished along the Jehol lakes. Colours unknown: brownish grey above with dark
flight-feather tips, a dark brown head, white below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/yanornis_martini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/YanornisMartini.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_birds_mesozoic_flier as mf  # noqa: E402

BACK = (0.48, 0.44, 0.38)
DARK = (0.13, 0.11, 0.10)
WHITE = (0.92, 0.91, 0.88)
HEAD = (0.30, 0.22, 0.16)
SNOUT = (0.36, 0.30, 0.24)


def body_paint(co, n):
    if co.y < -0.33:
        return SNOUT
    c = cc.countershade(n, WHITE, nh.lerp(BACK, WHITE, 0.4), BACK, lo=-0.5, mid=0.0, hi=0.6)
    if co.y < -0.22:   # dark head, white chin
        c = nh.lerp(c, HEAD, nh.smoothstep(-0.22, -0.26, co.y) * nh.smoothstep(-0.4, 0.1, n.z))
    return cc.mottle(c, co, 0.05)


def make():
    axis = [(0.16, 0.02, 0.0, 0.0), (0.14, 0.02, 0.02, 0.012), (0.09, 0.015, 0.05, 0.045),
            (0.0, 0.0, 0.072, 0.068), (-0.09, 0.01, 0.062, 0.058), (-0.16, 0.04, 0.035, 0.036),
            (-0.23, 0.06, 0.032, 0.033), (-0.28, 0.07, 0.040, 0.040), (-0.32, 0.066, 0.030, 0.030),
            (-0.36, 0.058, 0.017, 0.019), (-0.42, 0.048, 0.010, 0.011), (-0.46, 0.043, 0.0, 0.0)]
    f = fl.Flier(name="YanornisMartini", axis=axis, paint=body_paint, eye=(0.032, -0.295, 0.083, 0.010),
                 eye_col=(0.20, 0.12, 0.05), disp=cc.fuzz_disp(0.002, 60.0), voxel=0.007, max_tris=8000)
    wing_col = mf.barred(BACK, DARK, WHITE, tip_x=(0.42, 0.62))
    up = Vector((0, 0, 1))

    def wing(mb, sx):
        # long, pointed ornithuromorph wing of separate feathers: a ragged fan of coverts and
        # secondaries along the arm, then 10 primaries packed into a swept, pointed tip (no slab)
        arm = cc.polyline([(sx * 0.04, -0.075, 0.03), (sx * 0.20, -0.115, 0.055), (sx * 0.36, -0.10, 0.07)], 30)
        pairs = []
        for i, p in enumerate(arm):
            t = i / (len(arm) - 1)
            d = Vector((sx * (0.03 + 0.35 * t ** 2), 1.0, 0.0)).normalized()
            k = 0.13 + 0.06 * math.sin(math.pi * min(1.0, 0.15 + 0.8 * t)) ** 0.7
            k *= 1.0 if i % 2 == 0 else 0.92
            pairs.append((p, p + d * k + up * (-0.04 * k)))
        mb.add(cc.ribbon(pairs, 0.006, normal_hint=up), wing_col)
        for j in range(10):
            u = j / 9
            root = Vector((sx * (0.32 + 0.10 * u), -0.105 + 0.01 * u, 0.068 + 0.01 * u))
            d = Vector((sx * (0.55 + 0.9 * u), 1.0 - 0.55 * u, 0.04 + 0.03 * u)).normalized()
            L = 0.20 + 0.15 * u - 0.05 * u ** 4
            side = d.cross(up).normalized()
            pr = []
            for q in range(6):
                v = q / 5
                c = root + d * L * v
                w = (0.032 - 0.008 * u) * (0.6 + 0.4 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * v))) * (1 - 0.6 * v ** 3)
                pr.append((c - side * w * 0.35, c + side * w))
            mb.add(cc.ribbon(pr, 0.004, normal_hint=up), wing_col)
    f.tubes += mf.tucked_legs((0.035, 0.03, -0.03), 0.12, 0.010)

    def crisp(mb, f):
        for sx in (1, -1):
            wing(mb, sx)
        mf.fan(mb, (0, 0.12, 0.02), 0.12, 75.0, 8, 0.035, nh.lerp(BACK, DARK, 0.3))
        for sx in (1, -1):
            mf.toes(mb, (0.028, 0.10, -0.096), 0.035, 0.005, (0.45, 0.38, 0.28), sx)
        # many small teeth along both jaws
        cc.teeth_row(mb, [(sx * 0.010, -0.45 + 0.014 * k, 0.040 + 0.002 * k) for k in range(7) for sx in (1, -1)],
                     0.007, 0.0022, down=True, color=(0.95, 0.92, 0.84))
        cc.teeth_row(mb, [(sx * 0.009, -0.44 + 0.014 * k, 0.046 + 0.002 * k) for k in range(6) for sx in (1, -1)],
                     0.006, 0.002, down=False, color=(0.95, 0.92, 0.84))
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "YanornisMartini")

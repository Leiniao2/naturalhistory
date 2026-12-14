"""
Procedural Longipteryx chaoyangensis (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning,
China), flying. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

An enantiornithine ("opposite bird"), about 15 cm long: a big head on a short body, a long,
slender snout with a few large, hooked teeth only at its tip, long wings (its name means
"long wing") with small wrist claws, and a short tail. It has been compared to a kingfisher.
Colours unknown: glossy blue-black above, as melanosomes show in some related
enantiornithines, a white throat and belly.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/longipteryx_chaoyangensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LongipteryxChaoyangensis.fbx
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

GLOSS = (0.10, 0.16, 0.26)
BLACK = (0.05, 0.06, 0.08)
WHITE = (0.90, 0.89, 0.85)
SNOUT = (0.22, 0.20, 0.19)


def body_paint(co, n):
    if co.y < -0.30:
        return SNOUT
    c = cc.countershade(n, WHITE, nh.lerp(GLOSS, WHITE, 0.15), GLOSS, lo=-0.5, mid=-0.1, hi=0.5)
    if -0.30 < co.y < -0.20 and n.z < 0.1:   # white throat up to the eye
        c = nh.lerp(c, WHITE, 0.8 * nh.smoothstep(0.1, -0.3, n.z))
    return cc.mottle(c, co, 0.05)


def make():
    axis = [(0.13, 0.015, 0.0, 0.0), (0.11, 0.015, 0.02, 0.01), (0.07, 0.012, 0.045, 0.04),
            (0.0, 0.0, 0.065, 0.06), (-0.08, 0.01, 0.058, 0.055), (-0.14, 0.035, 0.040, 0.042),
            (-0.20, 0.055, 0.055, 0.055), (-0.255, 0.055, 0.045, 0.045), (-0.29, 0.048, 0.022, 0.026),
            (-0.34, 0.040, 0.012, 0.015), (-0.40, 0.034, 0.008, 0.010), (-0.43, 0.030, 0.0, 0.0)]
    f = fl.Flier(name="LongipteryxChaoyangensis", axis=axis, paint=body_paint, eye=(0.040, -0.225, 0.072, 0.012),
                 eye_col=(0.10, 0.06, 0.04), disp=cc.fuzz_disp(0.002, 70.0), voxel=0.007, max_tris=7000)
    # long, fairly pointed wings: a covert/secondary feather fan plus separate primaries
    wing_col = mf.barred(GLOSS, BLACK, nh.lerp(GLOSS, WHITE, 0.4), tip_x=(0.36, 0.60))
    up = Vector((0, 0, 1))

    def wing(mb, sx):
        arm = cc.polyline([(sx * 0.045, -0.07, 0.03), (sx * 0.16, -0.10, 0.045), (sx * 0.27, -0.10, 0.058),
                           (sx * 0.34, -0.085, 0.065)], 30)
        pairs = []
        for i, p in enumerate(arm):
            t = i / (len(arm) - 1)
            d = Vector((sx * (0.04 + 0.45 * t ** 2), 1.0, 0.0)).normalized()
            k = 0.15 - 0.03 * t
            k *= 1.0 if i % 2 == 0 else 0.93
            pairs.append((p, p + d * k + up * (-0.025 * k)))
        mb.add(cc.ribbon(pairs, 0.006, normal_hint=up), wing_col)
        for j in range(9):
            u = j / 8
            root = Vector((sx * (0.28 + 0.07 * u), -0.10 + 0.012 * u, 0.062 + 0.004 * u))
            d = Vector((sx * (0.50 + 0.50 * u), 0.70 - 0.45 * u, 0.0)).normalized()
            L = 0.15 + 0.20 * u ** 0.8
            side = d.cross(up).normalized()
            pr = []
            for q in range(6):
                v = q / 5
                c = root + d * L * v + up * (0.012 * v * v)
                w = 0.042 * (0.6 + 0.4 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * v))) * (1 - 0.6 * v ** 3)
                pr.append((c - side * w * 0.35, c + side * w))
            mb.add(cc.ribbon(pr, 0.0035, normal_hint=up), wing_col)
    f.tubes += mf.tucked_legs((0.03, 0.02, -0.025), 0.09, 0.009)

    def crisp(mb, f):
        # pygostyle with only a short tuft of feathers (no long rectrices preserved)
        mf.fan(mb, (0, 0.10, 0.015), 0.045, 60.0, 6, 0.022, nh.lerp(GLOSS, BLACK, 0.4))
        for sx in (1, -1):
            wing(mb, sx)
        mf.wrist_claws(mb, (0.27, -0.105, 0.058), n=2, length=0.02, r=0.004)
        for sx in (1, -1):
            mf.toes(mb, (0.024, 0.07, -0.072), 0.03, 0.005, (0.25, 0.22, 0.20), sx)
        # large hooked teeth at the tip of the snout only
        cc.teeth_row(mb, [(sx * 0.007, -0.41 + 0.014 * k, 0.026) for k in range(3) for sx in (1, -1)],
                     0.012, 0.003, down=True, color=(0.92, 0.88, 0.78))
        cc.teeth_row(mb, [(sx * 0.006, -0.40 + 0.015 * k, 0.034) for k in range(2) for sx in (1, -1)],
                     0.009, 0.0025, down=False, color=(0.92, 0.88, 0.78))
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "LongipteryxChaoyangensis")

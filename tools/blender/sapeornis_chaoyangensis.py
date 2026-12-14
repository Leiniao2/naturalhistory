"""
Procedural Sapeornis chaoyangensis (Early Cretaceous, ~120 Ma, Jiufotang Formation, Liaoning,
China), soaring. Built with nh_cre_flier.py and nh_birds_mesozoic_flier.py.

A large early bird (30-33 cm long, wingspan ~2.2x length) with long, broad wings, its arms about half as long
again as its legs, and a short tail ending in a pygostyle with a small rounded fan. The skull
is short and blunt with a few teeth in the upper jaw; stomach contents show it ate seeds.
Shown soaring with the outer primaries splayed like a hawk's. Colours unknown: dusky
grey-brown above with dark flight feathers, paler grey below.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/sapeornis_chaoyangensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SapeornisChaoyangensis.fbx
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

DUSK = (0.36, 0.31, 0.27)
DARK = (0.12, 0.10, 0.09)
PALE = (0.70, 0.67, 0.62)
HEAD = (0.48, 0.42, 0.36)
BEAK = (0.28, 0.25, 0.22)


def body_paint(co, n):
    if co.y < -0.275:
        return BEAK
    c = cc.countershade(n, PALE, DUSK, nh.lerp(DUSK, DARK, 0.3))
    if co.y < -0.17:
        c = nh.lerp(c, HEAD, 0.5)
    return cc.mottle(c, co, 0.07)


def make():
    axis = [(0.17, 0.02, 0.0, 0.0), (0.15, 0.022, 0.025, 0.012), (0.10, 0.02, 0.05, 0.04),
            (0.02, 0.0, 0.08, 0.075), (-0.08, 0.01, 0.075, 0.068), (-0.15, 0.04, 0.045, 0.045),
            (-0.20, 0.06, 0.05, 0.05), (-0.245, 0.058, 0.042, 0.042), (-0.275, 0.05, 0.026, 0.03),
            (-0.30, 0.04, 0.012, 0.016), (-0.315, 0.034, 0.0, 0.0)]
    f = fl.Flier(name="SapeornisChaoyangensis", axis=axis, paint=body_paint, eye=(0.036, -0.215, 0.073, 0.010),
                 eye_col=(0.35, 0.20, 0.06), disp=cc.fuzz_disp(0.003, 60.0), voxel=0.008, max_tris=8000)
    wing_col = mf.barred(DUSK, DARK, PALE, tip_x=(0.30, 0.50), bars=0.12, bar_freq=50.0)
    up = Vector((0, 0, 1))

    def wing(mb, sx):
        # broad screamer-like soaring wing (Serrano & Chiappe 2017): a ragged fan of coverts and long
        # secondaries trailing from the arm, then 9 separate primaries splayed into slots at the tip.
        # span ~2.3x body length (arm ~1.5x leg; inferred from the skeleton, no published span).
        arm = cc.polyline([(sx * 0.05, -0.08, 0.03), (sx * 0.17, -0.135, 0.05), (sx * 0.27, -0.14, 0.06),
                           (sx * 0.34, -0.125, 0.065)], 30)
        pairs = []
        for i, p in enumerate(arm):
            t = i / (len(arm) - 1)
            d = Vector((sx * (0.02 + 0.45 * t ** 3), 1.0, 0.0)).normalized()
            k = 0.15 + 0.10 * math.sin(math.pi * min(1.0, 0.15 + 0.75 * t)) ** 0.7
            k *= 1.0 if i % 2 == 0 else 0.93
            pairs.append((p, p + d * k + up * (-0.04 * k)))
        mb.add(cc.ribbon(pairs, 0.007, normal_hint=up), wing_col)
        for j in range(9):
            u = j / 8
            root = Vector((sx * (0.28 + 0.12 * u), -0.13 + 0.005 * u, 0.062 + 0.01 * u))
            d = Vector((sx * (0.45 + 1.0 * u), 1.0 - 0.95 * u, 0.04 + 0.04 * u)).normalized()
            L = 0.22 + 0.04 * math.sin(math.pi * min(1.0, u * 1.3))
            side = d.cross(up).normalized()
            pr = []
            for q in range(6):
                v = q / 5
                c = root + d * L * v
                w = (0.040 - 0.010 * u) * (0.6 + 0.4 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * v))) * (1 - 0.6 * v ** 3)
                pr.append((c - side * w * 0.35, c + side * w))
            mb.add(cc.ribbon(pr, 0.004, normal_hint=up), wing_col)
    f.tubes += mf.tucked_legs((0.04, 0.03, -0.03), 0.11, 0.012)

    def crisp(mb, f):
        for sx in (1, -1):
            wing(mb, sx)
            mf.toes(mb, (0.032, 0.09, -0.09), 0.035, 0.006, (0.35, 0.30, 0.25), sx)
        mf.fan(mb, (0, 0.12, 0.02), 0.13, 70.0, 7, 0.04, nh.lerp(DUSK, DARK, 0.5), z_tilt=0.02)
        mf.wrist_claws(mb, (0.22, -0.125, 0.055), n=1, length=0.025, r=0.005)
        # a few small teeth in the upper jaw
        cc.teeth_row(mb, [(sx * 0.010, -0.29 + 0.012 * k, 0.03) for k in range(3) for sx in (1, -1)],
                     0.007, 0.0025, down=True)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "SapeornisChaoyangensis")

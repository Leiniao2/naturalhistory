"""
Procedural Ichthyornis dispar (Late Cretaceous toothed seabird, Western Interior Seaway).

A tern-like seabird, in flight: a large head with a long, pointed beak whose jaws still carry
small, curved teeth, a compact body with a deep keel, long, narrow, pointed wings and a short
fanned tail. White underneath and on the head, pale grey back and wings with black
primaries and a dark eye smudge; the beak yellowish.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/ichthyornis_dispar.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ichthyornis.fbx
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

WHITE = (0.94, 0.94, 0.92)
GREY = (0.62, 0.64, 0.66)
BLACK = (0.08, 0.08, 0.09)
BEAK = (0.78, 0.62, 0.30)


def body_paint(co, n):
    c = cc.countershade(n, WHITE, WHITE, GREY, lo=-0.4, mid=0.1, hi=0.7)
    if co.y < -0.16:
        c = nh.lerp(c, WHITE, 0.7)
    if co.y < -0.255:
        c = nh.lerp(c, BEAK, nh.smoothstep(-0.255, -0.275, co.y))
    return cc.mottle(c, co, 0.04)


def wing_col(co, n):
    x = abs(co.x)
    c = nh.lerp(GREY, BLACK, nh.smoothstep(0.48, 0.62, x))
    if n.z < -0.3:
        c = nh.lerp(c, WHITE, 0.7 if x < 0.45 else 0.25)
    return cc.mottle(c, co, 0.03)


def make():
    # body ~24 cm, big head with a long, albatross-like beak (toothed mid-jaw, toothless tip)
    axis = [(0.19, 0.005, 0.0, 0.0), (0.16, 0.008, 0.025, 0.014), (0.11, 0.005, 0.050, 0.042),
            (0.02, 0.0, 0.066, 0.064), (-0.07, 0.008, 0.058, 0.056), (-0.13, 0.025, 0.040, 0.040),
            (-0.175, 0.040, 0.034, 0.036), (-0.215, 0.046, 0.036, 0.038), (-0.245, 0.044, 0.028, 0.030),
            (-0.27, 0.038, 0.017, 0.021), (-0.33, 0.030, 0.011, 0.014), (-0.39, 0.023, 0.007, 0.008),
            (-0.425, 0.019, 0.0, 0.0)]
    f = fl.Flier(name="Ichthyornis", axis=axis, paint=body_paint, eye=(0.031, -0.222, 0.056, 0.0085),
                 eye_col=(0.12, 0.08, 0.05), disp=cc.fuzz_disp(0.002, 60.0), voxel=0.006, max_tris=9000)
    up = Vector((0, 0, 1))

    def wing(mb, sx):
        # arm + secondaries: a feather fan along a long, narrow, slightly swept arm
        arm = cc.polyline([(sx * 0.045, -0.065, 0.028), (sx * 0.16, -0.095, 0.040), (sx * 0.28, -0.090, 0.050),
                           (sx * 0.36, -0.070, 0.055)], 30)
        pairs = []
        for i, p in enumerate(arm):
            t = i / (len(arm) - 1)
            d = Vector((sx * (0.05 + 0.5 * t ** 2), 1.0, 0.0)).normalized()
            k = 0.115 - 0.02 * t
            k *= 1.0 if i % 2 == 0 else 0.94
            pairs.append((p, p + d * k + up * (-0.02 * k)))
        mb.add(cc.ribbon(pairs, 0.006, normal_hint=up), wing_col)
        # primaries: long, narrow, closed into a pointed tern-like tip
        for j in range(9):
            u = j / 8
            root = Vector((sx * (0.30 + 0.07 * u), -0.085 + 0.012 * u, 0.052 + 0.004 * u))
            d = Vector((sx * (0.55 + 0.45 * u), 0.62 - 0.42 * u, 0.0)).normalized()
            L = 0.15 + 0.21 * u ** 0.8
            side = d.cross(up).normalized()
            pr = []
            for q in range(6):
                v = q / 5
                c = root + d * L * v + up * (0.01 * v * v)
                w = 0.040 * (0.6 + 0.4 * math.sin(math.pi * min(1.0, 0.2 + 0.85 * v))) * (1 - 0.7 * v ** 3)
                pr.append((c - side * w * 0.35, c + side * w))
            mb.add(cc.ribbon(pr, 0.0035, normal_hint=up), wing_col)
    f.tubes += mf.tucked_legs((0.035, 0.03, -0.025), 0.08, 0.009)

    def crisp(mb, f):
        for sx in (1, -1):
            wing(mb, sx)
            mf.toes(mb, (0.024, 0.085, -0.07), 0.03, 0.005, (0.30, 0.28, 0.26), sx)
        mf.fan(mb, (0, 0.16, 0.005), 0.085, 50.0, 7, 0.03, nh.lerp(GREY, WHITE, 0.5), z_tilt=0.0)
        # small recurved teeth in the middle of the jaws; tips toothless
        teeth = [(sx * 0.0085 * (1 - 0.04 * k), -0.27 - 0.014 * k, 0.017 - 0.0012 * k) for k in range(7) for sx in (1, -1)]
        cc.teeth_row(mb, teeth, 0.005, 0.0018, down=True)
    f.crisp = crisp
    return f


if __name__ == "__main__":
    fl.run(make, "Ichthyornis")

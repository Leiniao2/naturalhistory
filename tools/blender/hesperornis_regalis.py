"""
Procedural Hesperornis regalis (Late Cretaceous hesperornithine bird, Western Interior
Seaway), swimming.

A flightless, loon-like diving bird up to about 1.8 metres long: a long neck, a long beak
with small teeth set in grooves, wings reduced to tiny stubs, and powerful legs set far back
on the body ending in big lobed toes for foot-propelled dives after fish. Dark grey-brown
back, white underside and throat. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/hesperornis_regalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hesperornis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.20, 0.20, 0.21)
FLANK = (0.36, 0.34, 0.32)
WHITE = (0.92, 0.91, 0.88)
BEAK = (0.78, 0.62, 0.30)
FOOT = (0.30, 0.28, 0.22)


def paint(co, n):
    c = cc.countershade(n, WHITE, FLANK, BACK, lo=-0.4, mid=0.0, hi=0.6)
    if co.y < -0.47:
        c = nh.lerp(c, BEAK, nh.smoothstep(-0.47, -0.51, co.y))
    return cc.mottle(c, co, 0.06)


def lobed_toe(mb, base, tip, w, sx, lobes=3):
    """A grebe-like lobed toe: a thin digit with a row of rounded skin lobes on both sides
    (aerofoil membranes, thick along the digit, thin at the scalloped rim)."""
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    side = Vector((d.y, -d.x, 0.0)).normalized()
    mb.add(cc.limb([base, base.lerp(tip, 0.5), tip], [0.007, 0.005, 0.003], sides=6), FOOT)
    n = 4 * lobes + 1
    for sgn, k in ((1, 1.0), (-1, 0.8)):
        lead, trail = [], []
        for i in range(n):
            t = i / (n - 1)
            c = base.lerp(tip, t)
            lobe = abs(math.sin(math.pi * lobes * t)) ** 0.6
            ww = w * k * (0.45 + 0.55 * lobe) * (1.0 - 0.35 * t) * min(1.0, 5 * t) * min(1.0, 6 * (1 - t))
            lead.append(c)
            trail.append(c + side * sgn * max(0.002, ww))
        mb.add(cc.membrane(lead, trail, nv=3, thickness=0.006), FOOT)


def make():
    # body a loon-like spindle; long thick neck held low and level; bill ~ 0.6 of the skull
    axis = [(0.46, 0.03, 0.0, 0.0), (0.42, 0.03, 0.03, 0.02), (0.32, 0.01, 0.085, 0.065),
            (0.12, 0.0, 0.125, 0.10), (-0.08, 0.01, 0.11, 0.09), (-0.20, 0.035, 0.06, 0.055),
            (-0.30, 0.06, 0.042, 0.042), (-0.40, 0.075, 0.038, 0.038), (-0.45, 0.08, 0.036, 0.034),
            (-0.49, 0.078, 0.026, 0.024), (-0.57, 0.072, 0.014, 0.013), (-0.65, 0.066, 0.006, 0.006),
            (-0.67, 0.064, 0.0, 0.0)]
    s = tp.Spec(name="Hesperornis", axis=axis, paint=paint, pivot="centre",
                eye=(0.027, -0.445, 0.093, 0.009), eye_col=(0.75, 0.15, 0.1),
                disp=cc.fuzz_disp(0.002, 60.0), voxel=0.008, max_tris=10000)
    # legs encased in the body to the ankle: a thick feathered thigh bulge, then the
    # flattened tarsus jutting out sideways and back beside the tail
    s.blobs.append(((0.05, 0.24, -0.015), (0.05, 0.11, 0.045), True))
    s.tubes.append(([(0.09, 0.28, -0.01), (0.13, 0.35, -0.02), (0.17, 0.42, -0.025)],
                    [0.032, 0.022, 0.015], True))

    def crisp(mb, s):
        for sx in (1, -1):
            ank = Vector((sx * 0.17, 0.42, -0.025))
            # four toes pointing back; the outer (4th) toe longest, as in grebes and hesperornithids
            for ang, L, w in ((0.5, 0.20, 0.036), (0.14, 0.18, 0.034), (-0.2, 0.15, 0.03)):
                d = Vector((sx * ang, 1.0, -0.05)).normalized()
                lobed_toe(mb, ank, ank + d * L, w, sx)
            d = Vector((-sx * 0.6, 0.6, 0.1)).normalized()
            mb.add(cc.limb([ank, ank + d * 0.03], [0.005, 0.003], sides=5), FOOT)   # tiny hallux
            mb.add(nh.ellipsoid((sx * 0.115, -0.03, 0.03), (0.01, 0.035, 0.007), subdivisions=1), FLANK)   # wing stub
        teeth = [(sx * 0.010, -0.505 - 0.022 * k, 0.066) for k in range(5) for sx in (1, -1)]
        cc.teeth_row(mb, teeth, 0.005, 0.002, down=True)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Hesperornis")

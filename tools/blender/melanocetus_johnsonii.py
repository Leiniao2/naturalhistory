"""
Procedural humpback anglerfish (Melanocetus johnsonii; dark midwater of all oceans) for the
map. The female, up to about 18 cm long.

A round, soft, velvety black body, slightly flattened sideways, with a short tail stalk and a
small fan tail; a huge, upward-slanting mouth with the lower jaw jutting past the upper,
both lined with long, thin, needle-sharp teeth; a single rod (the illicium) on the snout,
curving forward and ending in a pale glowing lure (the esca); tiny eyes; small rounded
pectoral fins, a small soft dorsal and anal fin far back. Shown with the mouth agape.

Usage:
  blender --background --python tools/blender/melanocetus_johnsonii.py -- [--quality --detail skin] [--render out.png]

Output: Assets/Resources/Models/Species/MelanocetusJohnsonii.fbx (Swim: pivot at the body
centre, facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "MelanocetusJohnsonii"
BLACK = (0.030, 0.026, 0.030)
SHEEN = (0.075, 0.062, 0.070)
MOUTH = (0.16, 0.035, 0.050)
TOOTH = (0.86, 0.86, 0.80)
LURE = (0.88, 0.97, 0.86)
FIN = (0.045, 0.040, 0.045)

AXIS = [(0.31, 0.04, 0.0, 0.0), (0.28, 0.04, 0.030, 0.040), (0.22, 0.03, 0.060, 0.085),
        (0.12, 0.01, 0.150, 0.200), (0.00, -0.02, 0.190, 0.250), (-0.12, 0.00, 0.180, 0.225),
        (-0.22, 0.05, 0.140, 0.160), (-0.30, 0.09, 0.095, 0.090), (-0.35, 0.11, 0.045, 0.045),
        (-0.37, 0.115, 0.0, 0.0)]
JAW = [(-0.02, -0.10, 0.150, 0.065), (-0.16, -0.04, 0.140, 0.050), (-0.30, 0.03, 0.105, 0.036),
       (-0.40, 0.09, 0.055, 0.024), (-0.44, 0.11, 0.0, 0.0)]
HINGE = (-0.04, -0.08)
OPEN = 40.0
P = kit.Profile(AXIS)


def paint(co, n):
    c = nh.lerp(BLACK, SHEEN, nh.smoothstep(0.3, 0.9, n.z) * 0.6)
    # the inside of the gaping mouth: the front underside of the head, between the jaws
    if -0.36 < co.y < -0.06 and n.z < -0.25 and abs(co.x) < P.hw(co.y) * 0.72:
        c = MOUTH
    return c


def jaw_paint(co, n):
    return MOUTH if n.z > 0.35 else BLACK


def make():
    s = tp.Spec(name=NAME, axis=AXIS, paint=paint, power=2.0, pivot="centre",
                jaw=JAW, hinge=HINGE, jaw_open=OPEN, jaw_tris=2500,
                eye=(0.105, -0.245, 0.10, 0.014), eye_col=(0.10, 0.12, 0.16),
                voxel=0.008, max_tris=8000, roughness=0.5)
    s.paint = paint

    def crisp(mb, s):
        rot = s._jaw_rot
        # long needle teeth along the upper jaw (pointing down) and the lower jaw (pointing up)
        up_pts, lo_pts = [], []
        for side in (1, -1):
            for k in range(8):
                t = k / 7
                y = -0.345 + 0.21 * t
                up_pts.append((side * P.hw(y) * 0.74, y, P.zc(y) - P.hh(y) * 0.66))
            for k in range(9):
                t = k / 8
                yj = -0.41 + 0.27 * t
                zj = 0.10 - 0.45 * (yj + 0.41) + 0.02
                lo_pts.append((side * (0.030 + 0.085 * t), yj, zj))
        for i, p in enumerate(up_pts):
            ln = 0.060 + 0.030 * math.sin(i * 2.1) ** 2
            mb.add(cc.cone(p, (p[0] * 0.85, p[1] + 0.008, p[2] - ln), 0.0065, sides=5), TOOTH, smooth=False)
        for i, p in enumerate(lo_pts):
            ln = 0.065 + 0.030 * math.sin(i * 1.7) ** 2
            a, b = Vector(p), Vector((p[0] * 0.85, p[1] + 0.012, p[2] + ln))
            mb.add(cc.cone(rot @ a, rot @ b, 0.0065, sides=5), TOOTH, smooth=False)
        # the illicium: a rod on the snout curving forward, ending in the glowing esca
        rod = [(0, -0.28, 0.17), (0, -0.30, 0.27), (0, -0.35, 0.33), (0, -0.43, 0.34), (0, -0.47, 0.31)]
        mb.add(nh.tube(rod, [0.010, 0.007, 0.006, 0.005, 0.005], sides=6), FIN)
        mb.add(nh.ellipsoid((0, -0.48, 0.295), (0.030, 0.032, 0.036), subdivisions=2), LURE)
        mb.add(nh.ellipsoid((0, -0.487, 0.270), (0.008, 0.010, 0.016), subdivisions=1), (0.30, 0.28, 0.26))
        # fan tail and small soft dorsal and anal fins far back
        base, tip = [], []
        for i in range(9):
            t = i / 8
            base.append((0, 0.29, 0.04 - 0.045 + 0.09 * t))
            a = math.pi * (t - 0.5) * 0.85
            tip.append((0, 0.29 + 0.17 * math.cos(a) ** 0.5, 0.04 + 0.19 * math.sin(a)))
        kit.fin(mb, base, tip, FIN, thickness=0.010, nv=3, n=9)
        kit.fin(mb, [(0, 0.13, P.top(0.13) - 0.01), (0, 0.22, P.top(0.22) - 0.01)],
                [(0, 0.20, P.top(0.13) + 0.07), (0, 0.26, P.top(0.22) + 0.03)], FIN, thickness=0.008)
        kit.fin(mb, [(0, 0.15, P.bot(0.15) + 0.01), (0, 0.23, P.bot(0.23) + 0.01)],
                [(0, 0.22, P.bot(0.15) - 0.06), (0, 0.27, P.bot(0.23) - 0.025)], FIN, thickness=0.008)
        # small rounded pectoral fins
        kit.paired_fin(mb, (0.15, 0.07, 0.02), (0.15, 0.08, -0.04), (0.21, 0.16, 0.05), (0.21, 0.17, -0.05), FIN,
                       thickness=0.008)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    kit.run(make, NAME)

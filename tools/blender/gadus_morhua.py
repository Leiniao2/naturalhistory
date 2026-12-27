"""
Procedural Atlantic cod (Gadus morhua; cold North Atlantic shelves) for the map.

A heavy-bodied fish usually 60 cm to 1 m long: a big head with the upper jaw overhanging the
lower, a single barbel under the chin, three separate rounded dorsal fins, two anal fins,
small pelvic fins set forward under the throat, rounded pectorals and a broad, almost square
tail. Olive-green to sandy brown above with dense brown spots on back, flanks and fins, a pale
cream belly, and a conspicuous whitish lateral line arching high over the pectoral fin.

Usage:
  blender --background --python tools/blender/gadus_morhua.py -- [--quality --detail scales] [--render out.png]

Output: Assets/Resources/Models/Species/GadusMorhua.fbx (Swim: pivot at the body centre,
facing -Y).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_tl_open_kit as kit  # noqa: E402

NAME = "GadusMorhua"
BACK = (0.27, 0.26, 0.10)
FLANK = (0.52, 0.46, 0.24)
BELLY = (0.82, 0.79, 0.69)
SPOT = (0.13, 0.085, 0.03)
LINE = (0.86, 0.84, 0.74)
FIN = (0.40, 0.36, 0.18)

AXIS = [(0.55, 0.0, 0.0, 0.0), (0.52, 0.0, 0.020, 0.036), (0.45, 0.0, 0.028, 0.046),
        (0.35, 0.0, 0.042, 0.070), (0.20, 0.0, 0.066, 0.110), (0.00, 0.0, 0.090, 0.148),
        (-0.20, 0.004, 0.100, 0.155), (-0.38, 0.004, 0.094, 0.132), (-0.52, 0.0, 0.076, 0.100),
        (-0.62, -0.006, 0.054, 0.070), (-0.68, -0.008, 0.030, 0.042), (-0.71, -0.006, 0.0, 0.0)]
P = kit.Profile(AXIS)


def line_s(y):
    """Height of the lateral line on the flank (s units): high over the pectoral, then mid."""
    return 0.62 - 0.55 * nh.smoothstep(-0.30, 0.20, y) if y > -0.52 else 9.0


def speckle(co, c, amount=0.85):
    dist, _p = noise.voronoi(Vector((co.x * 13.0, co.y * 15.0, co.z * 15.0)), distance_metric="DISTANCE")
    k = 1.0 - nh.smoothstep(0.17, 0.27, dist[0])
    return nh.lerp(c, SPOT, amount * k)


def paint(co, n):
    s = P.s(co)
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.75, -0.25, s))
    c = nh.lerp(c, BACK, nh.smoothstep(0.1, 0.85, s))
    if s > -0.45:
        c = speckle(co, c, 0.8 * nh.smoothstep(-0.45, -0.1, s))
    # mouth line under the overhanging snout
    if -0.71 < co.y < -0.60 and abs(co.z - (-0.035 - 0.25 * (co.y + 0.71))) < 0.004:
        c = SPOT
    return c


def fin_col(co, n):
    return speckle(co, nh.lerp(FIN, BELLY, 0.0), 0.7)


def rounded(mb, y0, y1, h, up=True, color=fin_col, thick=0.010):
    sg = 1 if up else -1
    edge = P.top if up else P.bot
    import math
    base, tip = [], []
    for i in range(7):
        t = i / 6
        y = y0 + (y1 - y0) * t
        base.append((0, y, edge(y) - sg * 0.012))
        a = math.pi * (0.12 + 0.80 * t)          # rounded outline, leaning back
        tip.append((0, y + 0.03 * t, edge(y) + sg * (0.012 + h * math.sin(a) ** 0.6 * (1.0 - 0.3 * t))))
    kit.fin(mb, base, tip, color, thickness=thick)


def make():
    s = tp.Spec(name=NAME, axis=AXIS, paint=paint, power=2.0, pivot="centre",
                eye=(0.054, -0.585, 0.034, 0.022), eye_col=(0.55, 0.45, 0.22),
                voxel=0.008, max_tris=9000)

    def crisp(mb, s):
        rounded(mb, -0.33, -0.15, 0.10)
        rounded(mb, -0.10, 0.13, 0.085)
        rounded(mb, 0.18, 0.38, 0.075)
        rounded(mb, -0.06, 0.15, 0.075, up=False)
        rounded(mb, 0.20, 0.38, 0.070, up=False)
        # broad, almost square tail
        kit.fin(mb, [(0, 0.50, -0.045), (0, 0.51, 0.0), (0, 0.50, 0.045)],
                [(0, 0.67, -0.135), (0, 0.685, -0.07), (0, 0.68, 0.0), (0, 0.685, 0.07), (0, 0.67, 0.135)], fin_col, thickness=0.010)
        # rounded pectorals; small pelvic fins forward under the throat
        kit.paired_fin(mb, (0.085, -0.42, -0.010), (0.080, -0.38, -0.050), (0.15, -0.27, -0.020),
                       (0.14, -0.29, -0.090), fin_col)
        kit.paired_fin(mb, (0.035, -0.50, P.bot(-0.50) + 0.015), (0.035, -0.46, P.bot(-0.46) + 0.015),
                       (0.060, -0.40, P.bot(-0.48) - 0.060), (0.055, -0.38, P.bot(-0.46) - 0.030), BELLY)
        # chin barbel
        mb.add(nh.tube([(0, -0.645, -0.060), (0, -0.640, -0.090), (0, -0.625, -0.115)], [0.007, 0.005, 0.0],
                       sides=6), BELLY)
        # pale lateral line, arching high over the pectoral fin
        for sx in (1, -1):
            pts = []
            for i in range(40):
                y = -0.50 + 0.98 * i / 39
                z = P.zc(y) + line_s(y) * P.hh(y)
                pts.append((sx * (P.surface_x(y, z) - 0.001), y, z))
            mb.add(nh.tube(pts, [0.0045] * 39 + [0.0], sides=5, scale_xy=(0.6, 1.0)), LINE)
        # gill-cover edge
        for sx in (1, -1):
            mb.add(nh.ellipsoid((sx * 0.083, -0.50, -0.01), (0.004, 0.010, 0.075), subdivisions=1), FLANK)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    kit.run(make, NAME)

"""
Common earthworm (Lumbricus terrestris), the whole worm stretched out straight on the ground
(the map bends it into its crawling wave: mapGait Slither). Fine grooves mark the segments
(annuli), the swollen clitellum is a paler band near the front, the head ends in a pointed
prostomium and the tail end is slightly flattened. Only the worm is modelled. Ground style:
pivot on the ground (z = 0), faces -Y.

  blender --background --python tools/blender/lumbricus_terrestris.py -- [--render out.png]
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

from mathutils import Vector  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402


WORM_TAIL = (0.80, 0.48, 0.44)     # pinkish-red
WORM_MID = (0.68, 0.33, 0.32)
WORM_HEAD = (0.48, 0.17, 0.21)     # darker, purplish-brown front
CLITELLUM = (0.82, 0.42, 0.30)     # paler, orange-pink saddle

WORM_R = 0.04
SEGMENTS = 150          # visible annuli (L. terrestris has 110-180 segments)
CLITELLUM_SEGS = (31, 37)  # counted from the head: segments 31/32-37 in L. terrestris
SIDES = 14


def catmull_rom(ctrl, per_span=40):
    pts = []
    c = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for k in range(per_span):
            t = k / per_span
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(ctrl[-1])
    return pts


def worm_path():
    """Head first (-Y) to tail (+Y), straight and lying on the ground."""
    g = WORM_R * 0.92
    return catmull_rom([Vector((0.0, -0.80 + 1.6 * k / 8, g)) for k in range(9)])


def resample(pts, count):
    """Evenly spaced points along the polyline."""
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    total = lens[-1]
    out, j = [], 0
    for k in range(count + 1):
        d = total * k / count
        while j < len(lens) - 2 and lens[j + 1] < d:
            j += 1
        seg = lens[j + 1] - lens[j] or 1.0
        out.append(pts[j].lerp(pts[j + 1], (d - lens[j]) / seg))
    return out, total


def build():
    mb = nh.MeshBuilder()

    # the worm: dense rings so each annulus gets a groove
    raw = worm_path()
    rings = SEGMENTS * 2
    pts, length = resample(raw, rings)
    radii = []
    for k, p in enumerate(pts):
        t = k / rings                # 0 = head tip, 1 = tail tip
        seg = k / 2.0
        groove = 0.93 if k % 2 == 0 else 1.0
        r = WORM_R
        # pointed prostomium / tapering head, slight thickening behind it
        if t < 0.05:
            r *= math.sqrt(max(0.0, 1.0 - ((0.05 - t) / 0.05) ** 2)) * 0.85 + 0.15
        r *= 1.0 + 0.10 * math.exp(-((t - 0.10) / 0.07) ** 2)
        # the body narrows slowly behind the clitellum; the tail end is flattened (below)
        r *= 1.0 - 0.22 * nh.smoothstep(0.35, 0.85, t)
        if t > 0.97:
            r *= math.sqrt(max(0.0, 1.0 - ((t - 0.97) / 0.03) ** 2)) * 0.8 + 0.2
        if CLITELLUM_SEGS[0] <= seg <= CLITELLUM_SEGS[1]:
            r *= 1.13
            groove = 0.99 if groove < 1 else 1.0
        radii.append(r * groove)
    radii[0] = 0.0
    tube = nh.tube(pts, radii, sides=SIDES, cap_start=False, cap_end=True, scale_xy=(1.0, 0.9))
    # the hind third of L. terrestris is flattened top to bottom into a broad paddle
    y0, y1 = pts[0].y, pts[-1].y
    for v in tube.verts:
        t = (v.co.y - y0) / (y1 - y0)
        f = nh.smoothstep(0.62, 0.92, t)
        v.co.x *= 1.0 + 0.35 * f
        v.co.z = pts[0].z + (v.co.z - pts[0].z) * (1.0 - 0.30 * f)

    kd = KDTree(len(pts))
    for k, p in enumerate(pts):
        kd.insert(p, k)
    kd.balance()

    def worm_color(co, n):
        _p, k, _d = kd.find(co)
        t = k / rings
        seg = k / 2.0
        if CLITELLUM_SEGS[0] <= seg <= CLITELLUM_SEGS[1]:
            c = CLITELLUM
        elif t < 0.2:
            c = nh.lerp(WORM_HEAD, WORM_MID, t / 0.2)
        else:
            c = nh.lerp(WORM_MID, WORM_TAIL, min(1.0, (t - 0.2) / 0.5))
        if k % 2 == 0:                           # darker groove line between annuli
            c = tuple(x * 0.85 for x in c)
        # paler underside, darker back
        c = nh.lerp(c, tuple(min(1.0, x * 1.25) for x in c), max(0.0, -n.z) * 0.6)
        return c

    mb.add(tube, worm_color)

    obj = mb.to_object("Earthworm", roughness=0.35)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Earthworm", ground=(0.30, 0.42, 0.22), views=((35, 30), (-90, 10), (10, 70)))

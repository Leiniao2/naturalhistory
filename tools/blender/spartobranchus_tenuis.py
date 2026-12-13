"""
Procedural Spartobranchus tenuis (Burgess Shale acorn worm, several cm).

A slender acorn worm emerging from a thin, fibrous, slightly branched tube that lies
along and rises from the seabed: an acorn-shaped proboscis, a short ringed collar, and a
long, soft trunk (front part with gill slits) arching out of the tube's mouth. A short
side branch of the tube shows its colonial-looking branching. Pinkish orange proboscis,
cream collar, peach trunk, grey-brown tube. Fixed: pivot on the seabed.

Output: Assets/Resources/Models/Species/Spartobranchus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

PROB = (0.95, 0.58, 0.40)
COLLAR = (0.96, 0.88, 0.70)
TRUNK = (0.92, 0.70, 0.58)
GILL = (0.70, 0.40, 0.36)
TUBE = (0.52, 0.46, 0.38)
TUBE_DARK = (0.38, 0.33, 0.27)


def spline(pts, n):
    """Catmull-Rom through pts, n samples per span."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        for q in range(n):
            t = q / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def fibrous_tube(pts, r, seed):
    """Irregular, wrinkled organic tube (fibrous wall, Caron et al. 2013): radius wobbles."""
    path = spline(pts, 10)
    radii = [r * (1 + 0.05 * math.sin(k * 2.3 + seed) + 0.06 * math.sin(k * 0.41 + 2 * seed) + 0.03 * math.sin(k * 5.1))
             for k in range(len(path))]
    return nh.tube(path, radii, sides=16, cap_start=True, cap_end=False, scale_xy=(1.0, 0.8))


def tube_col(co, n):
    t = (co.y * 14 + 0.6 * math.sin(co.x * 30)) % 1.0
    band = 1.0 - nh.smoothstep(0.0, 0.3, min(t, 1.0 - t))
    return nh.lerp(TUBE, TUBE_DARK, 0.55 * band)


def build():
    mb = nh.MeshBuilder()
    # Y-branched tube lying on the seabed; the main branch's mouth lifts a little
    mb.add(fibrous_tube([(0.0, 0.72, 0.045), (0.03, 0.4, 0.045), (0.0, 0.1, 0.045), (-0.03, -0.12, 0.05),
                         (0.0, -0.3, 0.075)], 0.05, 0.0), tube_col)
    mb.add(fibrous_tube([(0.02, 0.18, 0.045), (0.12, 0.02, 0.045), (0.24, -0.12, 0.045), (0.34, -0.2, 0.05)],
                        0.043, 1.3), tube_col)
    # the worm: slender trunk (gill pores on its front part) arching out of the mouth,
    # short ringed collar and an acorn-shaped proboscis (~5 mm of a ~10 cm animal)
    path = spline([(0.0, -0.18, 0.06), (0.0, -0.32, 0.08), (0.01, -0.44, 0.2), (0.02, -0.52, 0.3),
                   (0.03, -0.64, 0.33), (0.03, -0.74, 0.29)], 8)
    n = len(path)
    radii = [0.022 * (0.95 + 0.1 * min(1, k / (n - 1) * 3)) for k in range(n)]
    radii[0] = 0.015

    def trunk_col(co, nn):
        front = nh.smoothstep(0.18, 0.28, co.z)
        pores = nh.smoothstep(0.55, 0.95, math.sin(co.y * 160)) * front * nh.smoothstep(0.2, 0.6, abs(co.x) / 0.022)
        return nh.lerp(TRUNK, GILL, 0.7 * pores)
    mb.add(nh.tube(path, radii, sides=14, cap_start=True, cap_end=False), trunk_col)
    tip = path[-1]
    d = (path[-1] - path[-2]).normalized()
    mb.add(nh.tube([tip - d * 0.005, tip + d * 0.012, tip + d * 0.024, tip + d * 0.034],
                   [0.023, 0.027, 0.027, 0.024], sides=14), COLLAR)
    pb = tip + d * 0.03
    mb.add(nh.tube([pb, pb + d * 0.02, pb + d * 0.045, pb + d * 0.07, pb + d * 0.085],
                   [0.016, 0.027, 0.028, 0.019, 0.0], sides=14), PROB)
    return ec.ground(mb.to_object("Spartobranchus", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Spartobranchus", fixed=True)

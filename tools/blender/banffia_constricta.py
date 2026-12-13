"""
Procedural Banffia constricta (Burgess Shale vetulicolian, ~10 cm).

A two-part body: a bulbous, rounded front section with a broad mouth at the front and
a lateral groove along each side, joined by a narrow, twisted waist to a longer,
tapering rear section of about thirty narrow ring segments ending in a short point.
Ochre-brown front, banded rear. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Banffia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

FRONT = (0.72, 0.54, 0.34)
FRONT_DARK = (0.50, 0.36, 0.22)
REAR = (0.66, 0.50, 0.34)
REAR_DARK = (0.42, 0.30, 0.20)
MOUTH = (0.24, 0.14, 0.10)
GROOVE = (0.38, 0.26, 0.16)


YM, YW, YT = -0.92, 0.0, 0.95     # mouth, waist, tail tip
NSEG = 44                         # posterior segments (40-50, Caron 2005)


def front_r(t):
    """anterior section radius, t 0 (mouth) .. 1 (waist): truncated front, widest ~40%"""
    if t < 0.45:                            # rounded, blunt front around the mouth
        return 0.19 * math.sqrt(max(0.0, 1 - ((0.45 - t) / 0.5) ** 2))
    return 0.07 + 0.12 * math.cos(math.pi / 2 * (t - 0.45) / 0.55) ** 1.3


def rear_r(t):
    """posterior section: starts nearly as wide as the front's rear, swells, tapers to a point"""
    return 0.105 + 0.025 * math.sin(math.pi * min(1, t * 1.6)) - 0.095 * t ** 1.4


def body():
    pts, radii = [], []
    n1, n2 = 34, 120
    for k in range(n1 + 1):
        t = k / n1
        pts.append((0.0, YM + (YW - 0.06 - YM) * t, 0.0)); radii.append(front_r(t))
    for k in range(1, 7):                       # the constricted waist
        t = k / 6
        y = YW - 0.06 + 0.12 * t
        pts.append((0.0, y, 0.0)); radii.append(0.06 + 0.035 * abs(2 * t - 1) ** 1.5)
    for k in range(1, n2 + 1):
        t = k / n2
        pts.append((0.0, YW + 0.06 + (YT - YW - 0.06) * t, 0.0)); radii.append(max(rear_r(t), 0.008))
    radii[0] = 0.06
    bm = nh.tube(pts, radii, sides=28, scale_xy=(0.92, 1.0), cap_start=True, cap_end=True)
    seg = (YT - YW - 0.06) / NSEG
    for v in bm.verts:
        y = v.co.y
        if y > YW + 0.06:
            # oblique (spiral-twisted) segment grooves on the posterior section
            a = math.atan2(v.co.z, v.co.x)
            ph = ((y - YW - 0.06) / seg + 0.35 * a / math.tau) % 1.0
            g = 1.0 - 0.07 * (1 - nh.smoothstep(0.0, 0.22, min(ph, 1 - ph)))
            v.co.x *= g
            v.co.z *= g
        elif y < YW - 0.06:
            # shallow lateral groove along each side of the anterior section
            r = max(math.hypot(v.co.x, v.co.z), 1e-6)
            side = abs(v.co.x) / r
            g = 1.0 - 0.06 * nh.smoothstep(0.93, 0.995, side) * nh.smoothstep(YM + 0.12, YM + 0.3, y)
            v.co.x *= g
    return bm


def col(co, n):
    y = co.y
    if y < YW - 0.04:
        r = max(math.hypot(co.x, co.z), 1e-6)
        c = nh.lerp(FRONT, FRONT_DARK, 0.35 * nh.smoothstep(0.0, -0.15, co.z))
        return nh.lerp(c, GROOVE, nh.smoothstep(0.95, 0.99, abs(co.x) / r) * nh.smoothstep(YM + 0.12, YM + 0.3, y))
    seg = (YT - YW - 0.06) / NSEG
    a = math.atan2(co.z, co.x)
    ph = ((y - YW - 0.06) / seg + 0.35 * a / math.tau) % 1.0
    return nh.lerp(REAR, REAR_DARK, 0.6 * (1 - nh.smoothstep(0.0, 0.25, min(ph, 1 - ph))))


def build():
    mb = nh.MeshBuilder()
    mb.add(body(), col)
    # mouth: crown of concentric rings around a dark opening at the truncated front
    for k, (r, dy) in enumerate([(0.075, 0.0), (0.058, -0.012), (0.04, -0.02)]):
        ring = nh.tube([(r * math.cos(a), YM + dy, r * math.sin(a)) for a in
                        [i / 20 * math.tau for i in range(21)]], [0.011 - 0.002 * k] * 21, sides=6,
                       cap_start=False, cap_end=False)
        mb.add(ring, FRONT_DARK if k % 2 else FRONT)
    mb.add(nh.uv_ellipsoid((0, YM + 0.005, 0), (0.035, 0.01, 0.035), segments=12, rings=5), MOUTH)
    # small forked tip
    for s in (-1, 1):
        mb.add(ec.spike((0, YT - 0.02, 0), (s * 0.025, YT + 0.04, 0), r=0.008, sides=5), REAR_DARK)
    return ec.centre(mb.to_object("Banffia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Banffia")

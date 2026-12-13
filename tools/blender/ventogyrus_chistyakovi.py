"""
Procedural Ventogyrus chistyakovi (Ediacaran petalonamid) for the map, Fixed style.

A boat- or egg-shaped body with three-fold symmetry, standing half buried in the sand (the buried part is cut flat at z = 0): three
deep lengthwise grooves split it into three bulging vanes, and each vane is quilted into
stacked, tube-like chambers that run around the body. Two individuals. Ochre-orange chambers,
dark seams. Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Ventogyrus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CELL = (0.90, 0.64, 0.38)
CELL_DARK = (0.70, 0.44, 0.24)
SEAM = (0.36, 0.20, 0.12)
CHAMBERS = 9


def groove(th):
    best = 0.0
    for k in range(3):
        d = math.atan2(math.sin(th - k * math.tau / 3 - math.pi / 3), math.cos(th - k * math.tau / 3 - math.pi / 3))
        best = max(best, math.exp(-(d / 0.14) ** 2))
    return best


def cham(v):
    """Chamber phase along the body: chambers shrink toward the pointed apex (Wikipedia:
    transverse walls divide each module into chambers of decreasing size)."""
    return CHAMBERS * v ** 1.45


SLANT = 1.3   # how many chambers a transverse wall climbs from the vane's midline to its edge


def vane_coord(th):
    """(vane index, a): a = -1..1 across the vane, 0 on its midline wall (vane centres at
    k * 120 deg, the grooves between them at 60 deg + k * 120 deg)."""
    k = round(th / (math.tau / 3)) % 3
    d = math.atan2(math.sin(th - k * math.tau / 3), math.cos(th - k * math.tau / 3))
    return k, d / (math.pi / 3)


def phase(v, th):
    """Chamber phase: each vane has one long midline wall, and transverse walls run obliquely
    up and out from it, offset by half a chamber between the two halves (glide symmetry) and
    between the vanes."""
    k, a = vane_coord(th)
    return cham(v) - abs(a) * SLANT + (0.5 if a < 0 else 0.0) + k * 0.33, a


def body(H, R):
    def shape(u, v):
        th = u * math.tau
        # egg: broadest a little below the middle, blunter base, rounded-pointed apex
        prof = math.sin(math.pi * min(1.0, v * 0.96)) ** 0.7 * (1.0 + 0.22 * (0.55 - v))
        ph, a = phase(v, th)
        t = ph % 1.0
        wall = 1 - nh.smoothstep(0.0, 0.16, min(t, 1 - t))       # sunken transverse walls
        mid = math.exp(-(a / 0.06) ** 2)                          # sunken midline wall
        r = R * prof * (1 - 0.22 * groove(th)) * (1.0 - 0.05 * wall - 0.04 * mid)
        return max(r, 0.0004), H * (v - 0.25)

    def color(u, v, co):
        th = u * math.tau
        ph, a = phase(v, th)
        t = ph % 1.0
        seam = 1 - nh.smoothstep(0.0, 0.14, min(t, 1 - t))
        mid = math.exp(-(a / 0.05) ** 2)
        k, _ = vane_coord(th)
        c = nh.lerp(CELL, CELL_DARK, 0.15 * k + 0.25 * abs(a))
        c = nh.lerp(c, SEAM, max(seam * 0.7, mid * 0.6, groove(th) * 0.9))
        return ep.mottle(c, co)

    return ep.lathe(52, 54, shape, color)


def build():
    mb = nh.MeshBuilder()
    for x, y, H, R, yaw, lean in [(-0.006, 0.006, 0.16, 0.036, 0, 12), (0.055, -0.026, 0.105, 0.024, 70, -18)]:
        p = body(H, R)
        ep.place(p[0], x, y, yaw, lean)
        ep.add(mb, p)
    return ep.finish(mb, "Ventogyrus")


if __name__ == "__main__":
    ep.export(build, "Ventogyrus")

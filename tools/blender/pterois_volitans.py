"""
Procedural red lionfish (Pterois volitans, Indo-Pacific reefs; invasive in the western
Atlantic) for the map.

A scorpionfish up to about 38 cm long: a deep, compressed body and big head banded with
broad red-brown and narrow white bars (bars radiate from the eye over the head), a
crown of 13 long separate venomous dorsal spines banded red and white with little
membrane flags, huge fan-shaped pectoral fins whose long free rays are banded red and
white with spotted membranes between their bases, long banded pelvic fins, clear soft
dorsal, anal and tail fins with rows of dark spots, red eyes and fleshy tentacles over
the eyes. Shown hovering with the pectoral fans spread out to the sides as when it
herds prey.

Usage:
  blender --background --python tools/blender/pterois_volitans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PteroisVolitans.fbx (Swim: pivot at the body
centre, facing -Y, dorsal spines up).
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402

RED = (0.62, 0.09, 0.06)
RED_LOW = (0.78, 0.26, 0.14)
WHITE = (0.97, 0.94, 0.90)
BELLY = (0.96, 0.86, 0.82)
FIN_CLEAR = (0.93, 0.84, 0.76)
SPOT = (0.30, 0.10, 0.06)
MEMBRANE = (0.94, 0.78, 0.70)

SNOUT, TAIL_Y = -0.40, 0.225
EYE = (-0.285, 0.065)


def half_height(y):
    body = 0.145 * math.sqrt(max(0.0, 1.0 - ((y + 0.07) / 0.335) ** 2)) ** 0.8
    ped = 0.048 * nh.smoothstep(0.06, 0.18, y)
    return fish.smax(body, ped, 70)


def top(y):
    return half_height(y) + 0.02 * nh.smoothstep(-0.40, -0.18, y) * (1.0 - nh.smoothstep(-0.05, 0.15, y))


def bot(y):
    return -half_height(y) + 0.01


def width(y):
    return 0.072 * (half_height(y) / 0.145) ** 0.7


def banded(t, period, dark=RED, light=WHITE, duty=0.55):
    return dark if (t / period) % 1.0 < duty else light


def pattern(y, z):
    zt, zb = top(y), bot(y)
    s = (z - (zt + zb) * 0.5) / max(1e-4, (zt - zb) * 0.5)
    if y < -0.215:  # head: bars radiating from the eye, one dark bar through it
        a = math.atan2(z - EYE[1], y - EYE[0])
        f = (a / (math.pi / 6.5) + 0.25) % 1.0
        col = RED if f < 0.55 else WHITE
        if abs(y - EYE[0] - 0.012 * (z - EYE[1]) / 0.05) < 0.016:
            col = RED
    else:
        q = y - 0.08 * (z - 0.0) + 0.02 * s * s
        f = (q / 0.046) % 1.0
        col = RED if f < 0.56 else WHITE
        if 0.76 < f < 0.82:
            col = nh.lerp(RED, WHITE, 0.35)  # the thin line inside each white bar
    if col is RED:
        col = nh.lerp(RED, RED_LOW, nh.smoothstep(0.2, -0.7, s))
    return nh.lerp(col, BELLY, 0.65 * nh.smoothstep(-0.55, -0.85, s))


def spotted(u, v, co):
    """Clear soft fins with rows of dark spots."""
    a = (u * 9.0) % 1.0
    b = (v * 4.0 + 0.3) % 1.0
    return SPOT if a < 0.3 and b < 0.35 else FIN_CLEAR


def ray(mb, root, d, length, r0=0.007, period=0.042, n=None):
    """A banded fin ray (or spine) from root along d."""
    root, d = Vector(root), Vector(d).normalized()
    n = n or max(6, int(length / (period / 4.0)) + 1)
    pts = [root + d * length * i / (n - 1) for i in range(n)]
    radii = [r0 * (1.0 - 0.75 * i / (n - 1)) for i in range(n)]
    radii[-1] = 0.0

    def col(co, _n):
        t = (Vector(co) - root).dot(d)
        return banded(t, period)
    mb.add(nh.tube([tuple(p) for p in pts], radii, sides=4), col)
    return pts


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, SNOUT, TAIL_Y + 0.01, lambda co: pattern(co.y, co.z),
              stations=80, ring=48, close_end=False)

    # crown of 13 separate dorsal spines, each with a little banded membrane flag
    for i in range(13):
        y = -0.20 + 0.255 * i / 12
        z = top(y) - 0.01
        k = i / 12
        length = 0.20 + 0.20 * math.sin(math.pi * min(1.0, k * 1.6) * 0.5) - 0.20 * nh.smoothstep(0.5, 1.0, k)
        d = Vector((0.0, 0.30 + 0.25 * k, 1.0))
        root = Vector((0.0, y, z))
        pts = ray(mb, root, d, length, r0=0.011, period=0.05)
        m = int(len(pts) * 0.8)
        base = [tuple(p) for p in pts[:m]]
        edge = [tuple(p + Vector((0.0, 0.05, -0.012)) * (1.0 - (j / m) ** 1.5)) for j, p in enumerate(pts[:m])]
        fish.fin(mb, base, edge, lambda u, v, co, r=root, dd=d.normalized(): banded((Vector(co) - r).dot(dd), 0.05, RED, MEMBRANE),
                 rows=1, th0=0.004, th1=0.002)

    # soft dorsal and anal fins: clear with dark spots
    base, edge = [], []
    for i in range(10):
        u = i / 9
        y = 0.065 + 0.14 * u
        z = top(y) - 0.01
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.05 * u, z + 0.035 + 0.08 * max(0.0, math.sin(math.pi * (0.15 + 0.85 * u))) ** 0.7))
    fish.fin(mb, base, edge, spotted, rows=5, th0=0.010, th1=0.003)
    base, edge = [], []
    for i in range(9):
        u = i / 8
        y = 0.04 + 0.14 * u
        z = bot(y) + 0.01
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.06 * u, z - 0.03 - 0.08 * max(0.0, math.sin(math.pi * (0.1 + 0.9 * u))) ** 0.7))
    fish.fin(mb, base, edge, spotted, rows=5, th0=0.010, th1=0.003)

    # rounded tail, clear with spot rows
    base, edge = [], []
    for i in range(13):
        u = i / 12
        a = -1.0 + 2.0 * u
        base.append((0.0, TAIL_Y - 0.01, 0.045 * a))
        edge.append((0.0, TAIL_Y + 0.15 + 0.03 * math.cos(a * 1.3), 0.13 * a))
    fish.fin(mb, base, edge, spotted, rows=6, th0=0.010, th1=0.003)

    # pectoral fans: long banded rays spread out to the sides, spotted membrane between their bases
    for sx in (1, -1):
        x = fish.surface_x(top, bot, width, -0.15, -0.03)
        root = Vector((sx * x, -0.15, -0.03))
        n = 11
        rays = []
        for i in range(n):
            k = i / (n - 1)
            phi = math.radians(35 - 120 * k)          # from up-and-back to down-and-back
            tilt = math.radians(48 - 12 * k)          # out to the side
            d = Vector((sx * math.sin(tilt), math.cos(phi) * math.cos(tilt), math.sin(phi) * math.cos(tilt)))
            length = 0.30 + 0.16 * math.sin(math.pi * (0.25 + 0.75 * k))
            rays.append(ray(mb, root + Vector((0, 0.004 * i, -0.004 * i)), d, length, r0=0.009, period=0.06))
        for i in range(n - 1):
            m = int(min(len(rays[i]), len(rays[i + 1])) * 0.75)
            base = [tuple(rays[i][j]) for j in range(m)]
            edge = [tuple(rays[i + 1][j]) for j in range(m)]
            fish.fin(mb, base, edge,
                     lambda u, v, co, r=root: banded((Vector(co) - r).length, 0.06, nh.lerp(RED, MEMBRANE, 0.15), MEMBRANE, 0.5),
                     rows=1, th0=0.003, th1=0.003)
        # long pelvic fins, banded, angled down and back
        proot = Vector((sx * 0.025, -0.10, bot(-0.10) + 0.02))
        prs = []
        for i in range(4):
            d = Vector((sx * 0.35, 0.45 + 0.12 * i, -0.85 + 0.05 * i))
            prs.append(ray(mb, proot, d, 0.22 - 0.02 * i, r0=0.006, period=0.04))
        for i in range(3):
            m = int(min(len(prs[i]), len(prs[i + 1])) * 0.7)
            fish.fin(mb, [tuple(p) for p in prs[i][:m]], [tuple(p) for p in prs[i + 1][:m]],
                     lambda u, v, co, r=proot: banded((Vector(co) - r).length, 0.04, RED, MEMBRANE),
                     rows=1, th0=0.003, th1=0.003)

    ex = fish.surface_x(top, bot, width, *EYE)
    fish.eyes(mb, EYE[0], EYE[1], ex, 0.03, (0.75, 0.12, 0.06))
    for sx in (1, -1):  # fleshy banded tentacles over the eyes, and small ones at the chin
        ray(mb, (sx * ex * 0.8, EYE[0] + 0.005, EYE[1] + 0.03), (sx * 0.25, -0.15, 1.0), 0.07, r0=0.007, period=0.025)
        ray(mb, (sx * 0.02, SNOUT + 0.04, -0.05), (sx * 0.3, 0.1, -1.0), 0.035, r0=0.005, period=0.02)

    return mb.to_object("PteroisVolitans", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "PteroisVolitans", **fish.PREVIEW)

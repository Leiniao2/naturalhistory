"""
Procedural clown anemonefish (Amphiprion ocellaris, Indo-West Pacific reefs) for the map.

A small, oval, slightly compressed damselfish about 9 cm long with a blunt rounded snout:
bright orange, with three white bands each edged by a thin black line - a curved head bar
just behind the eye, a middle bar with a forward-pointing wedge at mid-flank, and a narrow
bar round the tail base. Notched dorsal fin (low spiny part, taller rounded soft part),
rounded tail, rounded pectoral, pelvic and anal fins, all orange with a black margin.

Usage:
  blender --background --python tools/blender/amphiprion_ocellaris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmphiprionOcellaris.fbx (Swim: pivot at the body
centre, facing -Y, dorsal fin up).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402

ORANGE = (0.98, 0.40, 0.04)
ORANGE_DEEP = (0.90, 0.30, 0.03)
WHITE = (0.97, 0.97, 0.95)
BLACK = (0.04, 0.03, 0.03)

SNOUT, TAIL_Y = -0.40, 0.245
EYE = (-0.30, 0.058)


def half_height(y):
    body = 0.175 * math.sqrt(max(0.0, 1.0 - ((y + 0.05) / 0.355) ** 2)) ** 0.85
    ped = 0.068 * nh.smoothstep(0.08, 0.2, y)
    return fish.smax(body, ped, 70)


def top(y):
    return half_height(y) + 0.012 * nh.smoothstep(-0.38, -0.2, y)  # a little hump over the nape


def bot(y):
    return -half_height(y) + 0.006


def width(y):
    return 0.075 * (half_height(y) / 0.175) ** 0.7


def bands(y, z):
    """Signed distance (in y) to the nearest white band: < 0 inside the white."""
    zt, zb = top(y), bot(y)
    s = max(-1.0, min(1.0, (z - (zt + zb) * 0.5) / max(1e-4, (zt - zb) * 0.5)))
    # head bar: a crescent behind the eye, bowed backward at mid-height
    c1 = -0.225 + 0.028 * (1.0 - s * s)
    d1 = abs(y - c1) - 0.027
    # middle bar: wide over the back, with a wedge pointing forward at mid-flank
    c2 = 0.035 - 0.04 * math.exp(-((s - 0.05) / 0.45) ** 2) + 0.01 * s
    d2 = abs(y - c2) - (0.03 + 0.01 * max(0.0, s))
    # tail-base bar
    d3 = abs(y - 0.207) - 0.017
    return min(d1, d2, d3)


def pattern(y, z):
    d = bands(y, z)
    if d < 0.0:
        return WHITE
    if d < 0.011:
        return BLACK
    c = nh.lerp(ORANGE, ORANGE_DEEP, 0.35 * nh.smoothstep(0.0, 0.15, z))
    return c


def fin_color(base_fn, margin=0.8):
    def fn(u, v, co):
        if v >= margin:
            return BLACK
        if v < 0.35:
            return base_fn(co)
        return ORANGE
    return fn


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, SNOUT, TAIL_Y + 0.01, lambda co: pattern(co.y, co.z),
              stations=100, ring=72, close_end=False)

    # dorsal fin: low spiny front part, notch, taller rounded soft part
    base, edge = [], []
    cols = 23
    for i in range(cols):
        u = i / (cols - 1)
        y = -0.18 + 0.40 * u
        z = top(y) - 0.012
        base.append((0.0, y, z))
        spiny = 0.05 + 0.02 * math.sin(math.pi * min(1.0, u / 0.45))
        soft = 0.11 * max(0.0, math.sin(math.pi * max(0.0, (u - 0.42) / 0.58))) ** 0.6
        h = spiny if u < 0.42 else max(soft, 0.045)
        edge.append((0.0, y + 0.03 * u * u, z + h))
    fish.fin(mb, base, edge, fin_color(lambda co: pattern(co.y, co.z - 0.02), 0.82), rows=6, th0=0.016, th1=0.004)

    # anal fin, rounded
    base, edge = [], []
    for i in range(13):
        u = i / 12
        y = 0.02 + 0.17 * u
        z = bot(y) + 0.012
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.04 * u, z - 0.02 - 0.08 * max(0.0, math.sin(math.pi * u)) ** 0.6))
    fish.fin(mb, base, edge, fin_color(lambda co: ORANGE, 0.8), rows=5, th0=0.014, th1=0.004)

    # rounded tail
    base, edge = [], []
    for i in range(15):
        u = i / 14
        a = -1.0 + 2.0 * u
        base.append((0.0, TAIL_Y - 0.01, 0.068 * a))
        edge.append((0.0, TAIL_Y + 0.13 + 0.04 * math.cos(a * 1.3), 0.155 * a))
    fish.fin(mb, base, edge, fin_color(lambda co: ORANGE, 0.82), rows=6, th0=0.014, th1=0.004)

    # pectoral fins (rounded paddles behind the head bar) and pelvic fins
    for sx in (1, -1):
        x = fish.surface_x(top, bot, width, -0.15, -0.02)
        # a rounded fan: the middle rays longest, the outline a smooth arc (not a slab)
        us = [i / 10 for i in range(11)]
        base = [(sx * x, -0.15 + 0.01 * u, 0.0 - 0.07 * u) for u in us]
        edge = [(sx * (x + 0.02 + 0.03 * math.sin(math.pi * u)), -0.14 + 0.095 * math.sin(math.pi * (0.12 + 0.76 * u)) ** 0.6,
                 0.012 - 0.09 * u) for u in us]
        fish.fin(mb, base, edge, fin_color(lambda co: ORANGE, 0.8), rows=5, th0=0.008, th1=0.002)
        bx = fish.surface_x(top, bot, width, -0.10, bot(-0.10) + 0.03) * 0.7
        us = [i / 7 for i in range(8)]
        base = [(sx * bx, -0.11 + 0.05 * u, bot(-0.11 + 0.05 * u) + 0.02) for u in us]
        edge = [(sx * (bx + 0.03), -0.075 + 0.06 * u, bot(-0.08) - 0.02 - 0.05 * math.sin(math.pi * (0.25 + 0.6 * u)) ** 0.7)
                for u in us]
        fish.fin(mb, base, edge, fin_color(lambda co: ORANGE, 0.75), rows=4, th0=0.008, th1=0.002)

    ex = fish.surface_x(top, bot, width, *EYE)
    fish.eyes(mb, EYE[0], EYE[1], ex, 0.030, (0.85, 0.42, 0.06))
    # lips
    mb.add(nh.ellipsoid((0.0, SNOUT + 0.008, -0.025), (0.03, 0.018, 0.012), subdivisions=2), (0.85, 0.32, 0.05))

    return mb.to_object("AmphiprionOcellaris", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "AmphiprionOcellaris", **fish.PREVIEW)

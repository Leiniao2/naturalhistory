"""
Procedural mandarinfish (Synchiropus splendidus, a dragonet of western Pacific reefs) for
the map.

A small, scaleless, rather round-bodied bottom fish about 6 cm long with a broad, flattened
head, big bulging eyes set high, a small protrusible mouth and a tapering body. Colour: bright
orange covered in a maze of wavy blue and turquoise lines edged in dark navy; the head is
greener, with blue and orange stripes. A tall spiky first dorsal fin (dark with yellow-orange
spots), long second dorsal and anal fins of deep blue with orange-red bands and a blue edge,
a rounded orange-red tail laced with blue lines and edged blue, fan-shaped blue pectoral fins
and large blue pelvic fins on which it hops over the rubble.

Usage:
  blender --background --python tools/blender/synchiropus_splendidus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SynchiropusSplendidus.fbx (Swim: pivot at the body
centre, facing -Y, dorsal fin up).
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402

ORANGE = (0.95, 0.42, 0.06)
HEAD = (0.36, 0.72, 0.42)      # greenish face
LINE = (0.10, 0.50, 0.92)      # bright blue-turquoise line
NAVY = (0.04, 0.10, 0.42)      # dark edge of the lines
TEAL = (0.10, 0.70, 0.75)
FIN_BLUE = (0.08, 0.22, 0.75)
YELLOW = (0.98, 0.78, 0.10)
RED_OR = (0.90, 0.30, 0.06)

SNOUT, TAIL_Y = -0.42, 0.27
EYE = (-0.285, 0.085)


def half_height(y):
    body = 0.125 * math.sqrt(max(0.0, 1.0 - ((y + 0.08) / 0.36) ** 2)) ** 0.7
    ped = 0.04 * nh.smoothstep(0.1, 0.24, y)
    return fish.smax(body, ped, 80)


def top(y):
    return half_height(y) + 0.015 * nh.smoothstep(-0.42, -0.25, y)


def bot(y):
    return -half_height(y) * 0.92


def width(y):
    # broad flat head, rounder body tapering to a thin tail stalk
    return 0.105 * (half_height(y) / 0.125) ** 0.8 * (1.0 + 0.18 * nh.smoothstep(-0.05, -0.3, y))


def maze(y, z, x):
    """0 in the orange, 1 on a blue line, 2 on its navy edge."""
    # orange islands (Voronoi cells, stretched along the body and warped) in a network of blue
    # channels, each island rimmed in navy
    p = Vector((y * 8.0, z * 12.0, abs(x) * 5.0))
    p += Vector((noise.noise(p * 0.7), noise.noise(p * 0.7 + Vector((5.2, 1.3, 2.7))), 0.0)) * 0.45
    dist, _pts = noise.voronoi(p)
    d = dist[1] - dist[0]
    if d < 0.07:
        return 1
    if d < 0.15:
        return 2
    return 0


def pattern(co):
    y, z, x = co.y, co.z, co.x
    m = maze(y, z, x)
    face = nh.smoothstep(-0.22, -0.3, y)
    base = nh.lerp(ORANGE, HEAD, face)
    if m == 1:
        return nh.lerp(LINE, TEAL, face)
    if m == 2:
        return NAVY
    # the belly is bluer
    zt, zb = top(y), bot(y)
    s = (z - (zt + zb) * 0.5) / max(1e-4, (zt - zb) * 0.5)
    return nh.lerp(base, LINE, 0.55 * nh.smoothstep(-0.55, -0.9, s))


def banded_fin(u, v, co):
    """Second dorsal and anal fins: deep blue with wavy orange-red bands, a bright blue edge."""
    if v > 0.82:
        return LINE
    f = (co.y * 22.0 + v * 2.0 + 0.4 * math.sin(v * 7.0)) % 1.0
    return RED_OR if f < 0.38 else FIN_BLUE


def tail_fin(u, v, co):
    if v > 0.8:
        return FIN_BLUE
    f = (u * 7.0 + 0.6 * math.sin(v * 6.0)) % 1.0
    return LINE if f < 0.18 else nh.lerp(RED_OR, ORANGE, v * 0.5)


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, SNOUT, TAIL_Y + 0.01, pattern, stations=110, ring=64, close_end=False)

    # tall spiky first dorsal fin: dark with yellow spots
    spine_y = [-0.10, -0.075, -0.05, -0.025]
    base, edge = [], []
    for i in range(9):
        u = i / 8
        y = -0.115 + 0.10 * u
        z = top(y) - 0.01
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.06 * u, z + 0.20 * (1.0 - 0.7 * u)))

    def first_dorsal(u, v, co):
        spot = noise.noise(Vector((co.y * 60.0, co.z * 60.0, 0.5))) > 0.25
        return YELLOW if spot else nh.lerp(NAVY, FIN_BLUE, 0.4)
    fish.fin(mb, base, edge, first_dorsal, rows=8, th0=0.012, th1=0.003)
    for y in spine_y:  # free spine tips
        z = top(y)
        mb.add(nh.tube([(0, y, z), (0, y + 0.03, z + 0.15 + 0.3 * (-0.1 - y))], [0.004, 0.0], sides=4), YELLOW)

    # second dorsal and anal fins
    base, edge = [], []
    for i in range(14):
        u = i / 13
        y = 0.0 + 0.23 * u
        z = top(y) - 0.008
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.04 * u, z + 0.07 + 0.02 * math.sin(math.pi * u)))
    fish.fin(mb, base, edge, banded_fin, rows=6, th0=0.010, th1=0.003)
    base, edge = [], []
    for i in range(13):
        u = i / 12
        y = 0.02 + 0.21 * u
        z = bot(y) + 0.008
        base.append((0.0, y, z))
        edge.append((0.0, y + 0.04 * u, z - 0.06 - 0.015 * math.sin(math.pi * u)))
    fish.fin(mb, base, edge, banded_fin, rows=6, th0=0.010, th1=0.003)

    # rounded tail
    base, edge = [], []
    for i in range(15):
        u = i / 14
        a = -1.0 + 2.0 * u
        base.append((0.0, TAIL_Y - 0.01, 0.038 * a))
        edge.append((0.0, TAIL_Y + 0.17 + 0.04 * math.cos(a * 1.3), 0.12 * a))
    fish.fin(mb, base, edge, tail_fin, rows=7, th0=0.010, th1=0.003)

    for sx in (1, -1):
        # fan-shaped pectoral fins, blue with yellow rays
        x = fish.surface_x(top, bot, width, -0.16, -0.01)
        # a rounded fan: middle rays longest, smooth arc outline
        us = [i / 10 for i in range(11)]
        base = [(sx * x, -0.16 + 0.01 * u, 0.03 - 0.08 * u) for u in us]
        edge = [(sx * (x + 0.03 + 0.04 * math.sin(math.pi * u)), -0.15 + 0.12 * math.sin(math.pi * (0.1 + 0.8 * u)) ** 0.6,
                 0.07 - 0.15 * u) for u in us]
        fish.fin(mb, base, edge, lambda u, v, co: LINE if v > 0.75 else (YELLOW if (u * 6) % 1.0 < 0.22 else TEAL),
                 rows=5, th0=0.008, th1=0.002)
        # big pelvic fins, splayed down and out, for hopping
        bx = fish.surface_x(top, bot, width, -0.2, bot(-0.2) + 0.03) * 0.8
        us = [i / 8 for i in range(9)]
        base = [(sx * bx, -0.22 + 0.08 * u, bot(-0.22 + 0.08 * u) + 0.02) for u in us]
        edge = [(sx * (bx + 0.08), -0.20 + 0.10 * u, bot(-0.18) - 0.02 - 0.08 * math.sin(math.pi * (0.2 + 0.65 * u)) ** 0.7)
                for u in us]
        fish.fin(mb, base, edge, lambda u, v, co: NAVY if v > 0.8 else FIN_BLUE, rows=4, th0=0.010, th1=0.003)

    # big bulging eyes set high: orange-red ring
    ex = fish.surface_x(top, bot, width, *EYE)
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * (ex - 0.012), EYE[0], EYE[1] + 0.005), (0.026, 0.036, 0.034), subdivisions=3), HEAD)
    fish.eyes(mb, EYE[0], EYE[1] + 0.008, ex + 0.008, 0.03, (0.92, 0.30, 0.08))
    # small protrusible mouth
    mb.add(nh.ellipsoid((0.0, SNOUT + 0.005, -0.02), (0.028, 0.02, 0.016), subdivisions=2), HEAD)

    return mb.to_object("SynchiropusSplendidus", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "SynchiropusSplendidus", **fish.PREVIEW)

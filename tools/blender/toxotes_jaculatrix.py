"""
Procedural banded archerfish (Toxotes jaculatrix) for the map.

A deep, laterally compressed fish of mangrove estuaries, about 20-25 cm long,
that knocks insects off overhanging leaves with a jet of water spat from its
mouth. A flat, dead-straight back running from the pointed snout to the
dorsal fin, a deep rounded belly, a large upturned mouth with a jutting lower
jaw, big eyes set high on the head (it aims along the surface), and the dorsal
and anal fins set far back near the tail. Silvery-white with an olive back and
five black wedge-shaped bars hanging from the back down the upper sides; the
soft dorsal and anal fins have black outer edges.

Built with the side-view helpers in nh_fish.py (like moorish_idol.py): the body
is lofted from top/bottom outlines, the mouth line is a crisp painted stripe.

Usage:
  blender --background --python tools/blender/toxotes_jaculatrix.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ToxotesJaculatrix.fbx (map style Swim:
pivot at the body centre, facing -Y, dorsal fin up).
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402
from delphinus_delphis import _interp  # noqa: E402  (monotone cubic through control points)

OLIVE = (0.50, 0.53, 0.40)       # back
SILVER = (0.86, 0.88, 0.86)      # flanks
WHITE = (0.96, 0.96, 0.94)       # belly
BLACK = (0.04, 0.04, 0.05)
FIN = (0.78, 0.74, 0.52)         # dusky yellowish fin membrane
CAUDAL = (0.66, 0.64, 0.50)
LIP = (0.18, 0.16, 0.14)

Y_SNOUT, Y_TAIL = -0.50, 0.36    # snout tip, base of the tail fin
EYE = (-0.375, 0.078)            # big eye high on the head, close to the snout

# Side-view outline: a straight back from the snout up to the dorsal fin, a deep keel of a belly.
TOP = [(-0.50, 0.060), (-0.48, 0.072), (-0.45, 0.088), (-0.30, 0.130), (-0.10, 0.168), (0.06, 0.195),
       (0.13, 0.198), (0.22, 0.165), (0.30, 0.088), (0.34, 0.068), (0.37, 0.064)]
BOT = [(-0.50, 0.054), (-0.48, 0.034), (-0.44, 0.002), (-0.38, -0.052), (-0.30, -0.112), (-0.16, -0.170),
       (-0.02, -0.182), (0.10, -0.168), (0.20, -0.128), (0.28, -0.078), (0.33, -0.062), (0.37, -0.058)]


def top(y):
    return _interp(TOP, y)


def bot(y):
    return _interp(BOT, y)


def width(y):
    return 0.072 * (max(0.0, top(y) - bot(y)) * 0.5 / 0.205) ** 0.7 + 0.004


# The black bars: (y where the bar meets the back, half-width there, how far down the flank it hangs
# as a fraction of the half height below the back, lean backward per unit of depth)
BARS = [(-0.335, 0.028, 0.45, 0.10), (-0.165, 0.040, 0.72, 0.12), (0.005, 0.042, 0.78, 0.10),
        (0.165, 0.038, 0.65, 0.06), (0.322, 0.020, 0.50, 0.0)]


def bar_amount(y, z):
    t, b = top(y), bot(y)
    zc, hz = (t + b) * 0.5, max(1e-3, (t - b) * 0.5)
    down = (t - z) / hz          # 0 at the back, 1 at mid flank, 2 at the belly
    best = 0.0
    for yb, half, reach, lean in BARS:
        if down > reach + 0.1:
            continue
        taper = max(0.0, 1.0 - down / reach) ** 0.5   # blotchy wedge: broad, rounding off below
        hw = half * taper
        dy = abs(y - (yb + lean * down * hz))
        best = max(best, 1.0 - nh.smoothstep(hw - 0.006, hw + 0.004, dy))
    return best


def pattern(y, z):
    t, b = top(y), bot(y)
    rel = (z - (t + b) * 0.5) / max(1e-3, (t - b) * 0.5)   # -1 belly .. 1 back
    col = nh.lerp(WHITE, SILVER, nh.smoothstep(-0.8, -0.2, rel))
    col = nh.lerp(col, OLIVE, nh.smoothstep(0.55, 0.92, rel))
    # faint silvery sheen rows along the scale lines
    sheen = 0.5 + 0.5 * math.sin((z - 0.3 * y) * 260.0)
    col = nh.lerp(col, (col[0] * 0.92, col[1] * 0.93, col[2] * 0.95), sheen * 0.35 * (1.0 - abs(rel)))
    col = nh.lerp(col, (0.70, 0.72, 0.62), 0.25 * nh.smoothstep(-0.49, -0.45, -y) * nh.smoothstep(0.2, 0.6, rel))
    # dark gill cover edge
    gill = 1.0 - nh.smoothstep(0.004, 0.012, abs(y - (-0.285 + 0.06 * rel * rel)))
    col = nh.lerp(col, (0.66, 0.68, 0.62), gill * 0.5 * nh.smoothstep(0.7, 0.4, rel))
    return nh.lerp(col, BLACK, bar_amount(y, z))


def edge_fin(base, edge, rows, black_from, th0=0.014):
    """Fin colour: yellowish membrane with rays, the outer part black."""
    def color(u, v, co):
        rays = 0.5 + 0.5 * math.cos(u * 70.0)
        col = nh.lerp(FIN, (FIN[0] * 0.8, FIN[1] * 0.8, FIN[2] * 0.75), rays * 0.5)
        col = nh.lerp(col, BLACK, nh.smoothstep(black_from - 0.1, black_from + 0.05, v))
        return nh.lerp(pattern(co.y, co.z), col, nh.smoothstep(0.0, 0.15, v))
    return dict(color=color, rows=rows, th0=th0, th1=0.003)


def build():
    mb = nh.MeshBuilder()
    fish.body(mb, top, bot, width, Y_SNOUT, Y_TAIL + 0.012, lambda co: pattern(co.y, co.z),
              stations=120, ring=44, close_end=False)

    # Mouth: a big oblique gape from the upturned tip back and down to below the eye, lower jaw jutting
    gape = [(Y_SNOUT + 0.006 + 0.011 * i, 0.054 - 0.050 * (i / 6) ** 0.9) for i in range(7)]
    fish.stripe(mb, top, bot, width, gape, 0.005, lambda a, u: LIP, offset=0.002, inset=0.995)
    # the jutting, upturned lower jaw tip
    mb.add(nh.ellipsoid((0.0, Y_SNOUT + 0.002, 0.052), (0.010, 0.016, 0.007), subdivisions=2,
                        rotation=Matrix.Rotation(math.radians(-25), 3, "X")), (0.74, 0.75, 0.70))

    # Dorsal fin: far back, a few short spines then a rounded soft lobe edged black
    y_a, y_b = 0.10, 0.30
    base, edge = [], []
    for i in range(21):
        u = i / 20
        y = y_a + (y_b - y_a) * u
        base.append((0.0, y, top(y) - 0.012))
        h = 0.025 + 0.055 * math.sin(min(1.0, u * 1.25) * math.pi * 0.62) ** 1.3   # small, set far back
        h *= 1.0 - 0.75 * nh.smoothstep(0.82, 1.0, u)
        edge.append((0.0, y + 0.07 * u * u + 0.02, top(y) + h))
    fish.fin(mb, base, edge, **edge_fin(base, edge, 6, 0.62))
    for k in range(4):   # stout spines at the front of the dorsal
        y = 0.105 + k * 0.03
        h = 0.05 + 0.02 * k
        mb.add(nh.tube([(0, y, top(y) - 0.01), (0, y + 0.02, top(y) + h)], [0.005, 0.0], sides=5, cap_start=False),
               (0.55, 0.53, 0.40))

    # Anal fin: long-based and deeper, opposite and in front of the dorsal, black outer edge
    y_a, y_b = -0.02, 0.30
    base, edge = [], []
    for i in range(25):
        u = i / 24
        y = y_a + (y_b - y_a) * u
        base.append((0.0, y, bot(y) + 0.012))
        h = 0.025 + 0.085 * math.sin(min(1.0, u * 1.15) * math.pi * 0.66) ** 1.2
        h *= 1.0 - 0.8 * nh.smoothstep(0.85, 1.0, u)
        edge.append((0.0, y + 0.08 * u * u + 0.015, bot(y) - h))
    fish.fin(mb, base, edge, **edge_fin(base, edge, 6, 0.58))

    # Tail: broad, nearly square with a faint notch
    base, edge = [], []
    for i in range(13):
        u = i / 12
        z = -0.055 + 0.115 * u
        base.append((0.0, Y_TAIL, z))
        s = 2 * u - 1
        edge.append((0.0, Y_TAIL + 0.15 - 0.018 * (1 - abs(s)) ** 2 + 0.01 * abs(s), 0.003 + 0.165 * s))

    def tail_color(u, v, co):
        rays = 0.5 + 0.5 * math.cos(u * 75.0)
        col = nh.lerp(CAUDAL, (0.5, 0.5, 0.4), rays * 0.35)
        return nh.lerp(pattern(co.y, co.z), col, nh.smoothstep(0.0, 0.2, v))
    fish.fin(mb, base, edge, tail_color, rows=6, th0=0.014, th1=0.003)

    # Pelvic fins (white, black-tipped spine) and pale pectorals
    for sx in (1, -1):
        bx = fish.surface_x(top, bot, width, -0.16, bot(-0.16) + 0.02) * 0.6
        base = [(sx * bx, -0.19 + 0.05 * u, bot(-0.19 + 0.05 * u) + 0.02) for u in (i / 4 for i in range(5))]
        edge = [(sx * (bx + 0.03), -0.11 + 0.05 * u, bot(-0.14) - 0.075 + 0.035 * u) for u in (i / 4 for i in range(5))]
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(WHITE, (0.3, 0.3, 0.3), nh.smoothstep(0.7, 1.0, v) * (1 - u)),
                 rows=3, th0=0.008, th1=0.003)
        zp = -0.065
        x = fish.surface_x(top, bot, width, -0.25, zp)
        base = [(sx * x, -0.255, zp + 0.025 - 0.05 * u) for u in (i / 5 for i in range(6))]
        edge = [(sx * (x + 0.022), -0.185 + 0.02 * math.sin(math.pi * u), zp + 0.02 - 0.045 * u) for u in (i / 5 for i in range(6))]
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(SILVER, (0.86, 0.84, 0.66), v), rows=3, th0=0.008, th1=0.003)

    ex = fish.surface_x(top, bot, width, *EYE)
    fish.eyes(mb, EYE[0], EYE[1], ex, 0.031, (0.86, 0.80, 0.52))

    return mb.to_object("ToxotesJaculatrix", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "ToxotesJaculatrix", **fish.PREVIEW)

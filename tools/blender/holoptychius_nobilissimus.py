"""
Procedural Holoptychius nobilissimus for the map: a large porolepiform lobe-finned fish
from the Late Devonian (Frasnian-Famennian, about 380-360 million years ago) Old Red
Sandstone of Scotland; Holoptychius species were found worldwide in Late Devonian rivers
and some reached well over a metre.

A deep-bodied, rather short-headed predator with fangs, long pointed lobed pectoral fins,
lobed pelvic fins, and dorsal and anal fins set very far back next to the strongly
heterocercal tail (the body axis turns up into the upper lobe). Its large, thick, rounded
scales carry wavy ridges ("Holoptychius" = wholly wrinkled).

Built from nh_dev_fish / nh_early_fish pieces. Colours are unknown: warm bronze-brown with a
pale belly.

Usage:
  blender --background --python tools/blender/holoptychius_nobilissimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Holoptychius.fbx (Swim: pivot at the body
centre, facing -Y). About 1.6 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)
from mathutils import Vector  # noqa: E402

NAME = "Holoptychius"

BACK = (0.30, 0.20, 0.11)
FLANK = (0.62, 0.44, 0.24)
BELLY = (0.88, 0.80, 0.62)
BLOTCH = (0.22, 0.13, 0.07)
RIDGE = (0.36, 0.23, 0.12)
HEAD = (0.56, 0.42, 0.26)
HEAD_TOP = (0.36, 0.26, 0.15)
SUTURE = (0.18, 0.11, 0.06)
MOUTH = (0.10, 0.06, 0.04)
TOOTH = (0.94, 0.90, 0.80)
FIN = (0.46, 0.26, 0.18)
FIN_EDGE = (0.62, 0.36, 0.30)
RAY = (0.22, 0.14, 0.08)

# porolepiform trunk (Commons "Holoptychius sp. 2" restoration, Porolepiformes plate, Field
# Museum H. jarviki slab): depth ~0.22 of the length, width ~0.75 of the depth, head ~0.20
# of the length with a broad, rounded snout; the axis turns up into the heterocercal tail.
PROF = ef.Profile([
    (-0.80, 0.016, 0.014, 0.014, -0.022),
    (-0.775, 0.060, 0.050, 0.046, -0.020),
    (-0.72, 0.092, 0.084, 0.074, -0.014),
    (-0.62, 0.115, 0.120, 0.104, -0.006),
    (-0.48, 0.128, 0.160, 0.140, 0.000),
    (-0.30, 0.128, 0.180, 0.158, 0.004),
    (-0.10, 0.118, 0.170, 0.150, 0.008),
    (0.10, 0.096, 0.136, 0.120, 0.014),
    (0.28, 0.068, 0.094, 0.084, 0.028),
    (0.44, 0.042, 0.056, 0.050, 0.056),
    (0.60, 0.024, 0.030, 0.026, 0.120),
    (0.72, 0.010, 0.013, 0.012, 0.190),
    (0.80, 0.002, 0.003, 0.003, 0.235),
], power=lambda y: 2.15 if y < -0.45 else 2.0)

Y_HEAD = -0.48


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.30


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.35, -0.85, v) * 0.6)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.74, 0.3), (-0.64, 0.25), (-0.58, 0.9), (-0.66, 1.5), (-0.58, 1.9)]
    c = nh.lerp(c, SUTURE, 0.5 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.005, 0.013, abs(co.y - (Y_HEAD - 0.015 - 0.025 * abs(v))))))
    return c


def scale_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.3)
    # wavy ridges across the big scales
    w = 0.5 + 0.5 * math.sin(co.y * 140.0 + 8.0 * math.sin(co.z * 30.0))
    return nh.lerp(c, RIDGE, 0.35 * nh.smoothstep(0.6, 0.95, w))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.35 * t)


def fins(mb):
    """Porolepiform fin set (restorations above): small first dorsal over the pelvics, larger
    second dorsal and anal far back near the tail, a big heterocercal tail whose fin lies
    mostly below the up-turned axis, long pointed lobed pectorals and leaf-shaped pelvics.
    All aerofoil sections (ta.foil)."""
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    for y0, y1, h, sw, sgn in ((0.12, 0.22, 0.090, 0.11, 1), (0.30, 0.43, 0.150, 0.18, 1),
                               (0.27, 0.40, 0.140, 0.17, -1)):
        z0 = PROF.top(y0) - 0.010 if sgn > 0 else PROF.bot(y0) + 0.010
        z1 = PROF.top(y1) - 0.010 if sgn > 0 else PROF.bot(y1) + 0.010
        lead, trail = ta.crescent(h, 0.02, 0.03, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.022 * (1 - q) + 0.004, fpaint(5), ns=9, nc=8)
    # heterocercal tail: narrow epichordal lobe above the rising axis, big hypochordal lobe
    for sgn, y0, h, sw, c0 in ((1, 0.50, 0.10, 0.27, 0.28), (-1, 0.42, 0.20, 0.36, 0.37)):
        y1 = 0.79
        z0 = PROF.top(y0) - 0.006 if sgn > 0 else PROF.bot(y0) + 0.006
        z1 = PROF.top(y1) - 0.002 if sgn > 0 else PROF.bot(y1) + 0.002
        lead, trail = ta.crescent(h, 0.03, 0.02 if sgn > 0 else -0.04, y1 - y0, sw)
        ch = Vector((0, y1 - y0, z1 - z0))
        span = up * sgn + Vector((0, 0.95 if sgn < 0 else 0.35, 0))
        ta.foil(mb, Vector((0, y0, z0)), ch, span, lead, trail,
                lambda q: 0.022 * (1 - q) + 0.004, fpaint(9), ns=10, nc=12)
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.42, -0.85, (0.32, 0.55, -0.75), 0.13, 0.034, 0.27, 0.10),
                                                 (0.06, -1.25, (0.30, 0.65, -0.65), 0.09, 0.028, 0.20, 0.10)):
            root = PROF.point(y, ang, -0.004)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            ef.lobe(mb, root, root + d * lobe_l, r0, lobe_paint, sides=10, flat=0.55)
            lead, trail = ta.crescent(span, 0.02, -0.04, c0, c0 * 0.45)
            ta.foil(mb, root + d * 0.012 - Vector((0, 0.014, 0)), Vector((0, 1, 0)), d, lead, trail,
                    lambda q: 0.016 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=18, na=28, grow=0.005)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 52, 24, scale_color, lift=0.006, shine=0.20,
                   fade_y=(0.50, 0.76))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.795, -0.57, mouth_z, MOUTH, r=0.005, grow=0.006)
    df.teeth(mb, PROF, -0.785, -0.75, mouth_z, 2, 0.032, TOOTH, r=0.009)
    df.teeth(mb, PROF, -0.74, -0.59, mouth_z, 6, 0.013, TOOTH)
    ef.surface_eye(mb, PROF, -0.69, 0.48, 0.022, (0.85, -0.3, 0.35), iris=(0.70, 0.52, 0.20))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

"""
Procedural Sauripterus taylori for the map: a rhizodont lobe-finned fish from the Late
Devonian (Famennian, about 365 million years ago) rivers of Pennsylvania; about 1.5-2 m
long. Famous for its huge pectoral fins, whose bones include eight finger-like rays.

A long, powerful ambush predator: a big, broad head with long fangs, a long body with
small dorsal and anal fins far back near the tail, a diphycercal tail and above all very
large, broad, fleshy-lobed pectoral fins. Colours unknown: dark olive-grey with pale belly.

Usage:
  blender --background --python tools/blender/sauripterus_taylori.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sauripterus.fbx (Swim: pivot at the body centre,
facing -Y). About 1.6 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)

NAME = "Sauripterus"

BACK = (0.30, 0.34, 0.27)
FLANK = (0.60, 0.63, 0.50)
BELLY = (0.88, 0.86, 0.76)
BLOTCH = (0.14, 0.16, 0.12)
HEAD = (0.58, 0.60, 0.48)
HEAD_TOP = (0.32, 0.36, 0.29)
SUTURE = (0.16, 0.14, 0.09)
MOUTH = (0.10, 0.07, 0.05)
TOOTH = (0.92, 0.88, 0.76)
FIN = (0.28, 0.32, 0.27)
FIN_EDGE = (0.58, 0.60, 0.50)
RAY = (0.20, 0.18, 0.10)

# rhizodont: big broad head (~0.24 of length), stout trunk (depth ~0.16 of length,
# Rhizodus/Sauripterus restorations), long tapering tail (Gooloogongia, Barameda)
PROF = ef.Profile([
    (-0.80, 0.024, 0.020, 0.016, -0.008),
    (-0.76, 0.068, 0.050, 0.044, -0.006),
    (-0.68, 0.100, 0.078, 0.068, -0.003),
    (-0.56, 0.120, 0.100, 0.090, 0.000),
    (-0.42, 0.128, 0.136, 0.124, 0.002),
    (-0.24, 0.122, 0.148, 0.136, 0.004),
    (-0.04, 0.104, 0.132, 0.122, 0.004),
    (0.16, 0.078, 0.098, 0.090, 0.004),
    (0.34, 0.052, 0.062, 0.058, 0.004),
    (0.52, 0.030, 0.034, 0.032, 0.004),
    (0.68, 0.014, 0.015, 0.014, 0.004),
    (0.80, 0.002, 0.003, 0.003, 0.004),
], power=lambda y: 2.3 if y < -0.45 else 2.0)

Y_HEAD = -0.50


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.25


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.3, -0.85, v) * 0.6)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.74, 0.3), (-0.64, 0.25), (-0.56, 0.3), (-0.50, 0.9), (-0.58, 1.4), (-0.50, 1.8), (-0.66, 1.9)]
    c = nh.lerp(c, SUTURE, 0.6 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    # gill cover edge
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_HEAD - 0.015 - 0.02 * abs(v))))))
    return c


def scale_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.4)
    # silvery band along the lateral line
    return nh.lerp(c, (0.70, 0.68, 0.56), 0.3 * (1.0 - nh.smoothstep(0.03, 0.10, abs(v - 0.05))))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.3 * t)


def paddle(span, c0, wide, tip_a, back=1.4):
    """Broad, round-tipped fan outline (lead, trail) in (chord, span) space for ta.foil:
    root chord c0, greatest width `wide` at mid-span, more of it behind the axis."""
    def half(s):
        circ = wide * max(0.0, 1.0 - ((s - 0.5) / 0.5) ** 2) ** 0.5
        return max(c0 * 0.5 * (1.0 - s) ** 0.5, circ)

    def centre(s):
        return c0 * 0.5 * (1.0 - s) + tip_a * s

    k = 2.0 / (1.0 + back)
    return (lambda s: (centre(s) - half(s) * k, span * s),
            lambda s: (centre(s) + half(s) * k * back, span * s))


def fins(mb):
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    # small, swept dorsal and anal fins far back, just ahead of the tail fringes
    for y0, y1, h, sgn in ((0.24, 0.36, 0.085, 1), (0.22, 0.34, 0.075, -1)):
        z0 = PROF.top(y0) - 0.010 if sgn > 0 else PROF.bot(y0) + 0.010
        z1 = PROF.top(y1) - 0.010 if sgn > 0 else PROF.bot(y1) + 0.010
        lead, trail = ta.crescent(h, 0.02, 0.03, y1 - y0, 0.13)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, fpaint(4), ns=8, nc=7)
    # long, symmetric (diphycercal) tail: low epichordal and hypochordal fringes running
    # back to a pointed tip
    for sgn in (1, -1):
        y0, y1 = 0.40, 0.79
        z0 = PROF.top(y0) - 0.008 if sgn > 0 else PROF.bot(y0) + 0.008
        z1 = PROF.top(y1) if sgn > 0 else PROF.bot(y1)
        lead, trail = ta.crescent(0.10, 0.0, -0.03, y1 - y0, 0.17)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.022 * (1 - q) + 0.004, fpaint(10), ns=10, nc=12)
    for s in (1, -1):
        # huge, broad pectoral fans on a short scaled lobe, held out and back
        root = PROF.point(-0.45, -0.55, -0.006)
        root.x *= s
        d = Vector((0.72 * s, 0.55, -0.32)).normalized()
        ef.lobe(mb, root, root + d * 0.11, 0.042, lobe_paint, sides=10, flat=0.55)
        base = root + d * 0.05
        lead, trail = paddle(0.30, 0.10, 0.105, 0.10)
        ta.foil(mb, base, Vector((0, 1, 0.05)), d, lead, trail,
                lambda q: 0.026 * (1 - q) + 0.005, fpaint(8), ns=12, nc=10)
        # small pelvic fans
        root = PROF.point(0.06, -1.25, -0.004)
        root.x *= s
        d = Vector((0.50 * s, 0.55, -0.45)).normalized()
        ef.lobe(mb, root, root + d * 0.05, 0.022, lobe_paint, sides=8, flat=0.55)
        lead, trail = paddle(0.13, 0.05, 0.045, 0.05)
        ta.foil(mb, root + d * 0.02, Vector((0, 1, 0)), d, lead, trail,
                lambda q: 0.014 * (1 - q) + 0.003, fpaint(5), ns=8, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=16, na=26, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 52, 24, scale_color, lift=0.004, fade_y=(0.45, 0.75))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.56, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.78, -0.58, mouth_z, 7, 0.014, TOOTH)
    # big fangs at the front of the jaws
    df.teeth(mb, PROF, -0.775, -0.73, mouth_z, 1, 0.065, TOOTH, r=0.011)
    df.teeth(mb, PROF, -0.765, -0.72, mouth_z, 1, 0.050, TOOTH, r=0.010, up=1)
    ef.surface_eye(mb, PROF, -0.66, 0.65, 0.024, (0.9, -0.3, 0.3), iris=(0.70, 0.55, 0.22))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

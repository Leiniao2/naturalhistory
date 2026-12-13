"""
Procedural Eusthenopteron foordi for the map: a tristichopterid lobe-finned fish from the
Late Devonian (Frasnian, about 380 million years ago) Escuminac Formation at Miguasha,
Quebec - one of the best-known fossil fishes, up to about 1.8 m long.

Long, torpedo-shaped body covered in rounded cosmoid scales; a fairly pointed head with
a wide gape and small fangs; fleshy, scaled lobes at the base of the pectoral and pelvic
fins (with the humerus-radius-ulna pattern of tetrapod limbs inside); two dorsal fins set
far back, the first above the pelvics, the second opposite the anal fin; and the
characteristic three-lobed (trifurcate) diphycercal tail: equal upper and lower lobes
with a small central lobe continuing the body axis between them.

Built from nh_dev_fish / nh_early_fish pieces. Colours are unknown: olive-bronze back,
silvery flanks, pale belly.

Usage:
  blender --background --python tools/blender/eusthenopteron_foordi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eusthenopteron.fbx (Swim: pivot at the body
centre, facing -Y). About 1.6 units long.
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

NAME = "Eusthenopteron"

BACK = (0.30, 0.30, 0.17)
FLANK = (0.66, 0.62, 0.44)
BELLY = (0.92, 0.88, 0.74)
BLOTCH = (0.18, 0.17, 0.10)
HEAD = (0.58, 0.53, 0.36)
HEAD_TOP = (0.30, 0.28, 0.17)
SUTURE = (0.16, 0.14, 0.09)
MOUTH = (0.10, 0.07, 0.05)
TOOTH = (0.92, 0.88, 0.76)
FIN = (0.40, 0.36, 0.22)
FIN_EDGE = (0.66, 0.58, 0.38)
RAY = (0.20, 0.18, 0.10)

# Slender torpedo (Tamura restoration, AMNH and Miguasha models): depth ~0.14 of the
# length, width ~0.85 of the depth, head ~0.21 of the length with a fairly pointed snout.
PROF = ef.Profile([
    (-0.80, 0.008, 0.010, 0.008, -0.010),
    (-0.77, 0.032, 0.030, 0.026, -0.009),
    (-0.70, 0.058, 0.056, 0.050, -0.005),
    (-0.58, 0.084, 0.088, 0.080, 0.000),
    (-0.42, 0.094, 0.108, 0.100, 0.002),
    (-0.22, 0.090, 0.110, 0.102, 0.002),
    (0.00, 0.076, 0.094, 0.088, 0.002),
    (0.20, 0.056, 0.068, 0.064, 0.002),
    (0.36, 0.040, 0.048, 0.045, 0.002),
    (0.55, 0.024, 0.028, 0.026, 0.002),
    (0.72, 0.011, 0.013, 0.012, 0.002),
    (0.80, 0.002, 0.003, 0.003, 0.002),
], power=lambda y: 2.3 if y < -0.45 else 2.05)

Y_HEAD = -0.46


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


def fins(mb):
    """Tristichopterid fin set placed as in Eusthenopteron (Jarvik 1980; Tamura): first
    dorsal above the pelvics at ~57-63 % of the length, second dorsal and anal opposite each
    other at ~70-80 %, all pointed and swept; symmetrical three-lobed tail; pointed,
    leaf-shaped lobed pectoral and pelvic fins. Aerofoil sections (ta.foil)."""
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    for y0, y1, h, sw, sgn in ((0.09, 0.21, 0.115, 0.17, 1), (0.29, 0.41, 0.125, 0.18, 1),
                               (0.30, 0.42, 0.115, 0.17, -1)):
        z0 = PROF.top(y0) - 0.010 if sgn > 0 else PROF.bot(y0) + 0.010
        z1 = PROF.top(y1) - 0.010 if sgn > 0 else PROF.bot(y1) + 0.010
        lead, trail = ta.crescent(h, 0.02, 0.035, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, fpaint(5), ns=9, nc=8)
    # tail: equal pointed, swept upper and lower lobes, the axis running on into a small
    # central lobe (trifurcate tail)
    for sgn in (1, -1):
        y0, y1 = 0.44, 0.71
        z0 = PROF.top(y0) - 0.006 if sgn > 0 else PROF.bot(y0) + 0.006
        z1 = PROF.top(y1) - 0.003 if sgn > 0 else PROF.bot(y1) + 0.003
        lead, trail = ta.crescent(0.190, 0.02, 0.06, y1 - y0, 0.37)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, fpaint(9), ns=10, nc=12)
    for side in (1, -1):
        df.web(mb, PROF, 0.66, 0.80, lambda u, s=side: (0.03 * u, s * (0.040 * df.bump(u, 0.6, 0.1) + 0.003)),
               rays(3), side=side, n=ef.ray_cols(3), rows=2)
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.43, -0.85, (0.62, 0.60, -0.38), 0.08, 0.026, 0.19, 0.09),
                                                 (0.08, -1.25, (0.45, 0.72, -0.42), 0.06, 0.020, 0.15, 0.075)):
            root = PROF.point(y, ang, -0.004)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            ef.lobe(mb, root, root + d * lobe_l, r0, lobe_paint, sides=8, flat=0.55)
            lead, trail = ta.crescent(span, 0.02, -0.03, c0, c0 * 0.55)
            ta.foil(mb, root + d * 0.012 - Vector((0, 0.012, 0)), Vector((0, 1, 0)), d, lead, trail,
                    lambda q: 0.013 * (1 - q) + 0.003, fpaint(5), ns=9, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=16, na=26, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 48, 22, scale_color, lift=0.004, fade_y=(0.45, 0.75))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.58, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.78, -0.62, mouth_z, 5, 0.014, TOOTH)
    ef.surface_eye(mb, PROF, -0.67, 0.50, 0.024, (0.9, -0.3, 0.3), iris=(0.70, 0.55, 0.22))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

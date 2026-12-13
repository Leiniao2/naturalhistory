"""
Procedural Miguashaia bureaui for the map: one of the earliest coelacanths, from the Late
Devonian (Frasnian, about 380 million years ago) of Miguasha, Quebec; about 45 cm long.

A deep-bodied coelacanth: a rayed first dorsal fin, a fleshy lobed second dorsal and anal
fin, lobed pectoral and pelvic fins, and - unlike later coelacanths - an asymmetric tail
with a larger upper lobe and no small central tassel. Colours unknown: painted dark
steel-blue with pale spots like the living coelacanth.

Usage:
  blender --background --python tools/blender/miguashaia_bureaui.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Miguashaia.fbx (Swim: pivot at the body centre,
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

NAME = "Miguashaia"

BACK = (0.16, 0.22, 0.24)
FLANK = (0.34, 0.42, 0.40)
BELLY = (0.74, 0.74, 0.62)
BLOTCH = (0.80, 0.78, 0.40)
HEAD = (0.36, 0.42, 0.42)
HEAD_TOP = (0.18, 0.24, 0.26)
SUTURE = (0.14, 0.14, 0.10)
MOUTH = (0.10, 0.07, 0.05)
TOOTH = (0.92, 0.88, 0.76)
FIN = (0.56, 0.34, 0.28)
FIN_EDGE = (0.70, 0.34, 0.28)
RAY = (0.32, 0.18, 0.14)

# Coelacanth trunk (Bogdanov restoration of M. bureaui, Commons "Miguashaia DB112"; living
# Latimeria for the cross-section): depth ~0.24 of the length at the first dorsal, width
# ~0.6 of the depth, head ~0.25 of the length with a deep, blunt snout; long tapering
# peduncle, the axis rising a little into the heterocercal tail.
PROF = ef.Profile([
    (-0.80, 0.014, 0.018, 0.022, -0.050),
    (-0.775, 0.042, 0.050, 0.060, -0.048),
    (-0.72, 0.070, 0.084, 0.098, -0.038),
    (-0.62, 0.094, 0.124, 0.136, -0.022),
    (-0.48, 0.110, 0.166, 0.164, -0.006),
    (-0.30, 0.118, 0.198, 0.178, 0.004),
    (-0.10, 0.108, 0.180, 0.162, 0.008),
    (0.10, 0.086, 0.140, 0.126, 0.014),
    (0.28, 0.060, 0.096, 0.086, 0.024),
    (0.44, 0.038, 0.058, 0.052, 0.040),
    (0.60, 0.022, 0.032, 0.028, 0.062),
    (0.72, 0.010, 0.014, 0.012, 0.082),
    (0.80, 0.002, 0.003, 0.003, 0.096),
], power=2.05)

Y_HEAD = -0.40


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.35


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.3, -0.85, v) * 0.7)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.74, 0.3), (-0.64, 0.25), (-0.54, 0.3), (-0.48, 0.9), (-0.56, 1.4), (-0.46, 1.8), (-0.64, 1.9)]
    c = nh.lerp(c, SUTURE, 0.5 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    # rounded operculum edge
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_HEAD - 0.015 - 0.04 * v * v)))))
    return c


def scale_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY)
    # scattered pale yellowish spots (restoration; colours inferred)
    return nh.lerp(c, BLOTCH, 0.7 * nh.smoothstep(0.40, 0.50, ef.mottle(co, 30.0, 9.0)) * nh.smoothstep(-0.6, 0.0, v))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.3 * t)


def fins(mb):
    """Coelacanth fin set, all aerofoil sections (ta.foil): a rayed, swept first dorsal over
    the pectoral-pelvic gap; lobed second dorsal and anal fins opposite each other; lobed
    leaf-shaped pectorals (low, behind the operculum) and pelvics; heterocercal tail with a
    narrow epichordal fringe and a larger, back-swept hypochordal lobe, no supplementary lobe."""
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    # first dorsal: tall, falcate, rayed
    y0, y1 = -0.20, -0.04
    r = Vector((0, y0, PROF.top(y0) - 0.012))
    lead, trail = ta.crescent(0.26, 0.03, 0.06, y1 - y0, 0.24)
    ta.foil(mb, r, Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0))), up, lead, trail,
            lambda q: 0.026 * (1 - q) + 0.004, fpaint(7), ns=10, nc=8)
    # lobed second dorsal (+1) and anal (-1)
    for sgn, y, dv, span in ((1, 0.16, (0, 0.65, 1.0), 0.21), (-1, 0.22, (0, 0.7, -1.0), 0.17)):
        root = Vector((0, y, (PROF.top(y) - 0.006) if sgn > 0 else (PROF.bot(y) + 0.006)))
        d = Vector(dv).normalized()
        ef.lobe(mb, root, root + d * 0.075, 0.030, lobe_paint, sides=10, flat=0.55, up=(0, 1, 0))
        lead, trail = ta.crescent(span, 0.02, 0.02, 0.11, 0.17)
        ta.foil(mb, root - Vector((0, 0.03, 0)), Vector((0, 1, 0)), d, lead, trail,
                lambda q: 0.018 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)
    # heterocercal tail: narrow epichordal lobe on the slightly rising axis, larger hypochordal
    for sgn, y0, h, sw, c0 in ((1, 0.44, 0.10, 0.34, 0.30), (-1, 0.38, 0.20, 0.38, 0.34)):
        y1 = 0.79
        z0 = PROF.top(y0) - 0.006 if sgn > 0 else PROF.bot(y0) + 0.006
        z1 = PROF.top(y1) - 0.002 if sgn > 0 else PROF.bot(y1) + 0.002
        lead, trail = ta.crescent(h, 0.03, 0.03 if sgn > 0 else -0.03, y1 - y0, sw)
        span = up * sgn + Vector((0, 0.5 if sgn > 0 else 0.7, 0))
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), span, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, fpaint(9), ns=10, nc=12)
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.34, -0.70, (0.75, 0.55, -0.35), 0.09, 0.030, 0.23, 0.11),
                                                 (0.02, -1.25, (0.30, 0.65, -0.65), 0.08, 0.026, 0.18, 0.10)):
            root = PROF.point(y, ang, -0.004)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            ef.lobe(mb, root, root + d * lobe_l, r0, lobe_paint, sides=10, flat=0.55)
            lead, trail = ta.crescent(span, 0.02, -0.04, c0, c0 * 0.45)
            ta.foil(mb, root + d * 0.012 - Vector((0, 0.014, 0)), Vector((0, 1, 0)), d, lead, trail,
                    lambda q: 0.016 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=18, na=28, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 56, 24, scale_color, lift=0.004, fade_y=(0.50, 0.76))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.60, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.78, -0.62, mouth_z, 5, 0.014, TOOTH)
    ef.surface_eye(mb, PROF, -0.68, 0.52, 0.030, (0.9, -0.3, 0.3), iris=(0.62, 0.70, 0.40))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

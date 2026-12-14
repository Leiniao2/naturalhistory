"""
Procedural Rhabdoderma elegans (Late Carboniferous coal measures of Britain, Mazon Creek in
Illinois and Linton in Ohio), a small coelacanth, adults about 20-30 cm long, for map
colonies (Swim style).

The coelacanth body plan (Forey 1998; restoration E in the Serenichthys paper, Commons
"Serenichthys kowiensis00"; living Latimeria models for the front and top views): a
fusiform trunk, depth ~0.21 of the length, oval in section (width ~0.6 of depth); a short,
blunt head ~0.25 of the length with a large eye; a fan-shaped first dorsal over the gap
between pectorals and pelvics; fleshy lobed second dorsal and anal fins opposite each
other; lobed, leaf-shaped pectorals (low, behind the operculum) and pelvics; and the
diphycercal tail - matching upper and lower lobes on a straight axis, with a small
supplementary lobe (tassel) at the tip. All fins are aerofoils (thick leading edge, thin
trailing edge, swept rounded outlines). Colours unknown: dark blue-grey back with pale
flecks, paler belly, as in Latimeria. Built like miguashaia_bureaui.py.

Usage:
  blender --background --python tools/blender/rhabdoderma_elegans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rhabdoderma.fbx (Swim: pivot at the body centre,
facing -Y). About 1.7 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)

NAME = "Rhabdoderma"

BACK = (0.15, 0.19, 0.25)
FLANK = (0.32, 0.37, 0.43)
BELLY = (0.72, 0.72, 0.66)
FLECK = (0.78, 0.80, 0.76)
HEAD = (0.33, 0.38, 0.44)
HEAD_TOP = (0.17, 0.21, 0.27)
SUTURE = (0.12, 0.13, 0.15)
MOUTH = (0.10, 0.07, 0.06)
TOOTH = (0.92, 0.88, 0.76)
FIN = (0.26, 0.30, 0.36)
FIN_EDGE = (0.44, 0.48, 0.52)
RAY = (0.14, 0.16, 0.20)

# (y, half width, top, bottom, centre z). Depth 0.36 / length 1.70 = 0.21; width/depth 0.58.
PROF = ef.Profile([
    (-0.80, 0.012, 0.016, 0.020, -0.040),
    (-0.775, 0.038, 0.046, 0.054, -0.038),
    (-0.72, 0.066, 0.080, 0.090, -0.030),
    (-0.62, 0.090, 0.118, 0.124, -0.016),
    (-0.48, 0.104, 0.156, 0.150, -0.004),
    (-0.30, 0.106, 0.180, 0.164, 0.002),
    (-0.10, 0.098, 0.170, 0.152, 0.002),
    (0.10, 0.080, 0.134, 0.122, 0.002),
    (0.28, 0.056, 0.090, 0.084, 0.002),
    (0.44, 0.036, 0.056, 0.054, 0.0),
    (0.60, 0.022, 0.034, 0.034, 0.0),
    (0.72, 0.012, 0.018, 0.018, 0.0),
    (0.80, 0.004, 0.006, 0.006, 0.0),
], power=2.0)

Y_HEAD = -0.40


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.30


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
    # scattered pale flecks (inferred, as in Latimeria)
    return nh.lerp(c, FLECK, 0.65 * nh.smoothstep(0.42, 0.50, ef.mottle(co, 34.0, 9.0)) * nh.smoothstep(-0.5, 0.1, v))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.3 * t)


def fins(mb):
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    # first dorsal: fan of stiff rays, swept back
    y0, y1 = -0.16, -0.02
    r = Vector((0, y0, PROF.top(y0) - 0.012))
    lead, trail = ta.crescent(0.21, 0.07, -0.07, y1 - y0, 0.13)
    ta.foil(mb, r, Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0))), up, lead, trail,
            lambda q: 0.022 * (1 - q) + 0.004, fpaint(8), ns=10, nc=8)
    # lobed second dorsal (+1) and anal (-1), opposite each other
    for sgn, y, dv, span in ((1, 0.18, (0, 0.7, 1.0), 0.17), (-1, 0.20, (0, 0.7, -1.0), 0.16)):
        root = Vector((0, y, (PROF.top(y) - 0.006) if sgn > 0 else (PROF.bot(y) + 0.006)))
        d = Vector(dv).normalized()
        ef.lobe(mb, root, root + d * 0.07, 0.026, lobe_paint, sides=10, flat=0.55, up=(0, 1, 0))
        lead, trail = ta.crescent(span, 0.04, -0.05, 0.11, 0.13)
        ta.foil(mb, root - Vector((0, 0.025, 0)), Vector((0, 1, 0)), d, lead, trail,
                lambda q: 0.016 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)
    # diphycercal tail: equal upper and lower lobes on the straight axis
    for sgn in (1, -1):
        y0, y1 = 0.44, 0.80
        z0 = PROF.top(y0) - 0.006 if sgn > 0 else PROF.bot(y0) + 0.006
        z1 = PROF.top(y1) - 0.002 if sgn > 0 else PROF.bot(y1) + 0.002
        lead, trail = ta.crescent(0.20, 0.05, -0.10, y1 - y0, 0.26)
        span = Vector((0, 0.45, sgn))
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), span, lead, trail,
                lambda q: 0.018 * (1 - q) + 0.004, fpaint(10), ns=10, nc=12)
    # supplementary lobe: a short fleshy stalk ending in a small rayed tassel
    ef.lobe(mb, Vector((0, 0.76, 0)), Vector((0, 0.86, 0)), 0.016, lobe_paint, sides=8, flat=0.5, up=(0, 1, 0))
    for sgn in (1, -1):
        lead, trail = ta.crescent(0.045, 0.01, -0.01, 0.10, 0.08)
        ta.foil(mb, Vector((0, 0.80, 0)), Vector((0, 1, 0)), Vector((0, 0.3, sgn)), lead, trail,
                lambda q: 0.008 * (1 - q) + 0.002, fpaint(4), ns=6, nc=6)
    # paired fins: lobed pectorals low behind the operculum, pelvics at mid-body
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.34, -0.75, (0.75, 0.55, -0.35), 0.08, 0.026, 0.20, 0.13),
                                                 (0.04, -1.25, (0.30, 0.65, -0.65), 0.07, 0.022, 0.16, 0.12)):
            root = PROF.point(y, ang, -0.004)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            ef.lobe(mb, root, root + d * lobe_l, r0, lobe_paint, sides=10, flat=0.55)
            lead, trail = ta.crescent(span, 0.04, -0.07, c0, c0 * 0.55)
            ta.foil(mb, root + d * 0.012 - Vector((0, 0.014, 0)), Vector((0, 1, 0)), d, lead, trail,
                    lambda q: 0.014 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=18, na=28, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 56, 24, scale_color, lift=0.004, fade_y=(0.50, 0.76))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.62, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.78, -0.64, mouth_z, 5, 0.012, TOOTH)
    ef.surface_eye(mb, PROF, -0.69, 0.45, 0.036, (0.9, -0.3, 0.3), iris=(0.70, 0.66, 0.40))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

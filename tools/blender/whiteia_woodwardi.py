"""
Procedural Whiteia woodwardi (Early Triassic coelacanth, Middle Sakamena Formation of
Madagascar, ~251 Ma; specimens up to about 20-25 cm) for map colonies (Swim style).

The whiteiid coelacanth body plan (Moy-Thomas 1935 diagnosis "small or medium-sized slender
coelacanths, head relatively large"; MHNT and Commons fossil slabs for the side view;
Latimeria models for the front and top views): a slender fusiform trunk, depth ~0.20 of the
length, oval in section (width ~0.6 of depth); a large blunt head ~0.28 of the length with a
big eye; a fan-shaped first dorsal of stiff rays above the pectorals' rear; fleshy lobed second
dorsal and anal fins opposite each other; lobed, leaf-shaped pectorals (low, behind the
operculum) and pelvics; and the diphycercal tail - broad matching upper and lower lobes of many
rays on a straight axis, with a small supplementary lobe (tassel) at the tip. All fins are
aerofoils (thick leading edge, thin trailing edge, swept rounded outlines). Colours unknown:
dark steel-blue back with pale flecks, paler belly, as in Latimeria (inferred). Built like
rhabdoderma_elegans.py / miguashaia_bureaui.py.

Usage:
  blender --background --python tools/blender/whiteia_woodwardi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Whiteia.fbx (Swim: pivot at the body centre,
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

NAME = "Whiteia"

BACK = (0.12, 0.17, 0.26)
FLANK = (0.26, 0.34, 0.45)
BELLY = (0.66, 0.69, 0.70)
FLECK = (0.82, 0.85, 0.82)
HEAD = (0.27, 0.34, 0.44)
HEAD_TOP = (0.14, 0.19, 0.27)
SUTURE = (0.10, 0.12, 0.16)
MOUTH = (0.09, 0.07, 0.06)
TOOTH = (0.92, 0.88, 0.76)
FIN = (0.22, 0.28, 0.37)
FIN_EDGE = (0.42, 0.48, 0.55)
RAY = (0.12, 0.15, 0.21)

# (y, half width, top, bottom, centre z). Depth 0.34 / length 1.70 = 0.20; width/depth ~0.6.
PROF = ef.Profile([
    (-0.82, 0.012, 0.018, 0.022, -0.036),
    (-0.795, 0.040, 0.050, 0.058, -0.034),
    (-0.74, 0.070, 0.088, 0.094, -0.026),
    (-0.64, 0.094, 0.126, 0.128, -0.014),
    (-0.50, 0.104, 0.158, 0.150, -0.004),
    (-0.32, 0.100, 0.172, 0.158, 0.002),
    (-0.12, 0.090, 0.160, 0.146, 0.002),
    (0.08, 0.074, 0.126, 0.116, 0.002),
    (0.26, 0.052, 0.086, 0.080, 0.002),
    (0.42, 0.034, 0.054, 0.052, 0.0),
    (0.58, 0.020, 0.032, 0.032, 0.0),
    (0.70, 0.011, 0.017, 0.017, 0.0),
    (0.78, 0.004, 0.006, 0.006, 0.0),
], power=2.0)

Y_HEAD = -0.36   # head ~0.28 of the 1.70 length (large head, per the diagnosis)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.28


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.3, -0.85, v) * 0.7)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.76, 0.3), (-0.66, 0.25), (-0.56, 0.3), (-0.48, 0.9), (-0.58, 1.4), (-0.44, 1.8), (-0.66, 1.9)]
    c = nh.lerp(c, SUTURE, 0.5 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    # rounded operculum edge
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_HEAD - 0.015 - 0.05 * v * v)))))
    # pale flecks on the cheek too, as in Latimeria (inferred)
    return nh.lerp(c, FLECK, 0.55 * nh.smoothstep(0.44, 0.50, ef.mottle(co, 38.0, 3.0)) * nh.smoothstep(-0.4, 0.2, v))


def scale_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY)
    # scattered pale blotches (inferred, as in Latimeria)
    return nh.lerp(c, FLECK, 0.7 * nh.smoothstep(0.40, 0.48, ef.mottle(co, 26.0, 9.0)) * nh.smoothstep(-0.5, 0.1, v))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.3 * t)


def fins(mb):
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    # first dorsal: tall fan of stiff rays, swept back (strong in the Whiteia slabs)
    y0, y1 = -0.20, -0.04
    r = Vector((0, y0, PROF.top(y0) - 0.012))
    lead, trail = ta.crescent(0.24, 0.08, -0.08, y1 - y0, 0.14)
    ta.foil(mb, r, Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0))), up, lead, trail,
            lambda q: 0.022 * (1 - q) + 0.004, fpaint(9), ns=10, nc=8)
    # lobed second dorsal (+1) and anal (-1), opposite each other
    for sgn, y, dv, span in ((1, 0.18, (0, 0.7, 1.0), 0.16), (-1, 0.20, (0, 0.7, -1.0), 0.15)):
        root = Vector((0, y, (PROF.top(y) - 0.006) if sgn > 0 else (PROF.bot(y) + 0.006)))
        d = Vector(dv).normalized()
        ef.lobe(mb, root, root + d * 0.065, 0.024, lobe_paint, sides=10, flat=0.55, up=(0, 1, 0))
        lead, trail = ta.crescent(span, 0.04, -0.05, 0.10, 0.12)
        ta.foil(mb, root - Vector((0, 0.025, 0)), Vector((0, 1, 0)), d, lead, trail,
                lambda q: 0.016 * (1 - q) + 0.003, fpaint(5), ns=10, nc=8)
    # diphycercal tail: broad, equal upper and lower lobes on the straight axis
    for sgn in (1, -1):
        y0, y1 = 0.40, 0.78
        z0 = PROF.top(y0) - 0.006 if sgn > 0 else PROF.bot(y0) + 0.006
        z1 = PROF.top(y1) - 0.002 if sgn > 0 else PROF.bot(y1) + 0.002
        lead, trail = ta.crescent(0.23, 0.06, -0.11, y1 - y0, 0.28)
        span = Vector((0, 0.42, sgn))
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), span, lead, trail,
                lambda q: 0.018 * (1 - q) + 0.004, fpaint(12), ns=10, nc=12)
    # supplementary lobe: a short fleshy stalk ending in a small rayed tassel
    ef.lobe(mb, Vector((0, 0.74, 0)), Vector((0, 0.84, 0)), 0.016, lobe_paint, sides=8, flat=0.5, up=(0, 1, 0))
    for sgn in (1, -1):
        lead, trail = ta.crescent(0.045, 0.01, -0.01, 0.10, 0.08)
        ta.foil(mb, Vector((0, 0.78, 0)), Vector((0, 1, 0)), Vector((0, 0.3, sgn)), lead, trail,
                lambda q: 0.008 * (1 - q) + 0.002, fpaint(4), ns=6, nc=6)
    # paired fins: lobed pectorals low behind the operculum, pelvics at mid-body
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.30, -0.70, (0.85, 0.50, -0.20), 0.08, 0.026, 0.24, 0.14),
                                                 (0.02, -1.25, (0.30, 0.65, -0.65), 0.07, 0.022, 0.16, 0.12)):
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
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.76, 56, 24, scale_color, lift=0.004, fade_y=(0.48, 0.74))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.81, -0.62, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.80, -0.64, mouth_z, 5, 0.012, TOOTH)
    ef.surface_eye(mb, PROF, -0.70, 0.45, 0.040, (0.9, -0.3, 0.3), iris=(0.62, 0.66, 0.48))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

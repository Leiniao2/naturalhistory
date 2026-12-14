"""
Procedural Mimipiscis toombsi (formerly Mimia) for the map: a small early ray-finned fish
(Actinopterygii) from the Late Devonian (Frasnian, about 380 million years ago) Gogo reef
of Western Australia; about 20 cm long. Its perfectly preserved 3-D skeletons are a key
reference for the anatomy of the earliest ray-finned fishes.

A neat, fusiform reef fish: a short, rounded head (~0.23 of the length) with a very large
orbit far forward and a long toothed gape, a swept dorsal fin at mid-back with the anal fin
a little behind it, rayed pectoral and pelvic fins, a strongly heterocercal tail, and
large, shiny, close-fitting rhombic ganoid scales. Fins are aerofoils (ta.foil), after the
Moythomasia and Pickeringius restorations and the Choo 2011 skull reconstruction. Colours unknown: dark bronze back, gold
flanks and a silvery belly.

Usage:
  blender --background --python tools/blender/mimipiscis_toombsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mimipiscis.fbx (Swim: pivot at the body centre,
facing -Y). About 1.6 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)
from mathutils import Vector  # noqa: E402

NAME = "Mimipiscis"

BACK = (0.26, 0.18, 0.08)
FLANK = (0.86, 0.66, 0.28)
BELLY = (0.92, 0.90, 0.80)
BLOTCH = (0.16, 0.10, 0.04)
HEAD = (0.80, 0.64, 0.32)
HEAD_TOP = (0.34, 0.24, 0.10)
SUTURE = (0.12, 0.13, 0.15)
MOUTH = (0.08, 0.06, 0.06)
TOOTH = (0.94, 0.92, 0.86)
FIN = (0.50, 0.36, 0.16)
FIN_EDGE = (0.86, 0.70, 0.40)
RAY = (0.24, 0.16, 0.06)

# Fusiform Gogo actinopterygian (Gardiner 1984 / Choo 2011 skull; Moythomasia and Pickeringius
# restorations): deepest at mid-trunk, head ~0.23 of the length with a short, rounded snout,
# a very large orbit far forward and a long gape reaching back behind the eye.
PROF = ef.Profile([
    (-0.80, 0.010, 0.024, 0.020, -0.012),
    (-0.77, 0.036, 0.060, 0.050, -0.008),
    (-0.70, 0.066, 0.106, 0.094, -0.004),
    (-0.60, 0.092, 0.152, 0.138, 0.000),
    (-0.46, 0.104, 0.176, 0.162, 0.005),
    (-0.30, 0.106, 0.186, 0.168, 0.010),
    (-0.12, 0.094, 0.168, 0.150, 0.014),
    (0.06, 0.072, 0.128, 0.115, 0.022),
    (0.22, 0.048, 0.082, 0.074, 0.036),
    (0.36, 0.031, 0.048, 0.044, 0.060),
    (0.52, 0.017, 0.026, 0.023, 0.105),
    (0.68, 0.008, 0.011, 0.010, 0.165),
    (0.80, 0.002, 0.003, 0.003, 0.215),
], power=2.0)

Y_HEAD = -0.44


def mouth_z(y):
    # long gape sloping down and back
    return PROF.CZ(y) - PROF.HB(y) * (0.08 + 0.30 * nh.smoothstep(-0.80, -0.58, y))


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.2, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.3, -0.85, v) * 0.6)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.74, 0.25), (-0.62, 0.25), (-0.50, 0.35), (-0.54, 1.0), (-0.50, 1.6), (-0.64, 1.7), (-0.52, 2.2)]
    c = nh.lerp(c, SUTURE, 0.45 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_HEAD - 0.015 - 0.025 * abs(v))))))
    return c


def scale_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.2)


def fins(mb):
    """Gogo actinopterygian fin set (Moythomasia / Pickeringius restorations): a swept
    triangular dorsal at mid-back, the anal a little further back, pelvics under the dorsal,
    pectorals low behind the operculum, and a deeply forked heterocercal tail (scaled axis
    turning up into the upper lobe, a deep back-swept lower lobe). Aerofoils (ta.foil)."""
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    for y0, y1, h, sw, sgn in ((-0.04, 0.14, 0.17, 0.22, 1), (0.12, 0.30, 0.13, 0.20, -1)):
        z0 = PROF.top(y0) - 0.008 if sgn > 0 else PROF.bot(y0) + 0.008
        z1 = PROF.top(y1) - 0.008 if sgn > 0 else PROF.bot(y1) + 0.008
        lead, trail = ta.crescent(h, 0.03, 0.05, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.003, fpaint(8), ns=9, nc=8)
    # deep lower caudal lobe (concave trailing edge)
    y0, y1 = 0.32, 0.64
    z0, z1 = PROF.bot(y0) + 0.006, PROF.bot(y1) + 0.002
    lead, trail = ta.crescent(0.30, 0.05, 0.10, y1 - y0, 0.40)
    ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), Vector((0, 0.70, -1)), lead, trail,
            lambda q: 0.022 * (1 - q) + 0.003, fpaint(11), ns=12, nc=12)
    # fringe under the up-turned upper lobe, reaching the tip
    y0, y1 = 0.58, 0.79
    z0, z1 = PROF.bot(y0) + 0.004, PROF.bot(y1) + 0.001
    lead, trail = ta.crescent(0.06, 0.01, 0.0, y1 - y0, 0.19)
    ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), Vector((0, 0.3, -1)), lead, trail,
            lambda q: 0.010 * (1 - q) + 0.002, fpaint(6), ns=8, nc=10)
    # low epichordal fringe on top of the upper lobe
    y0, y1 = 0.44, 0.79
    z0, z1 = PROF.top(y0) - 0.004, PROF.top(y1) - 0.001
    lead, trail = ta.crescent(0.035, 0.01, 0.0, y1 - y0, 0.30)
    ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), Vector((0, 0.4, 1)), lead, trail,
            lambda q: 0.010 * (1 - q) + 0.002, fpaint(6), ns=8, nc=10)
    for s in (1, -1):
        # pectoral: low behind the operculum, pointed leaf held out and back
        root = PROF.point(-0.42, -0.85, -0.004)
        root.x *= s
        d = Vector((s * 0.65, 0.60, -0.45)).normalized()
        lead, trail = ta.crescent(0.20, 0.03, 0.01, 0.10, 0.12)
        ta.foil(mb, root, Vector((0, 1, 0)), d, lead, trail, lambda q: 0.014 * (1 - q) + 0.003, fpaint(7),
                ns=9, nc=8)
        # pelvic under the dorsal fin
        root = PROF.point(-0.06, -1.35, -0.004)
        root.x *= s
        d = Vector((s * 0.45, 0.40, -0.80)).normalized()
        lead, trail = ta.crescent(0.10, 0.015, 0.01, 0.10, 0.13)
        ta.foil(mb, root, Vector((0, 1, 0.05)), d, lead, trail, lambda q: 0.011 * (1 - q) + 0.002, fpaint(6),
                ns=8, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=18, na=28, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 46, 22, scale_color, lift=0.0025, shine=0.45,
                   fade_y=(0.45, 0.75))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.57, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.78, -0.60, mouth_z, 9, 0.009, TOOTH)
    # very large orbit far forward (Choo 2011 skull)
    ef.surface_eye(mb, PROF, -0.700, 0.32, 0.062, (0.95, -0.20, 0.12), sink=0.50, iris=(0.70, 0.60, 0.30), ring=(0.22, 0.16, 0.08))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

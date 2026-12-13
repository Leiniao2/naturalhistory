"""
Procedural Cladoselache fyleri for the map: one of the earliest well-known sharks, from
the Late Devonian (Famennian, about 370-360 million years ago) Cleveland Shale of Ohio;
up to about 1.8 m long.

A sleek, fast open-water hunter: a blunt snout with the mouth at the front (not
underneath as in modern sharks), large eyes, two dorsal fins with a stout spine in front
of the first, big broad-based triangular pectoral fins, small pelvic fins and no anal
fin, a pair of strong horizontal keels on the tail stalk and a tall, crescent-shaped
(lunate) tail with nearly equal lobes. Its skin was almost naked, with scales only on
the fins, around the eyes and along the edges. Stomach contents show it swallowed
fishes and shrimp tail-first, suggesting it chased them down.

Smooth skin loft plus fin webs (nh_dev_fish). Colours are unknown: shark-like dark grey
above, white below.

Usage:
  blender --background --python tools/blender/cladoselache_fyleri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cladoselache.fbx (Swim: pivot at the body centre,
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
import nh_fish as fish  # noqa: E402
import titanichthys_agassizi as ta  # noqa: E402  (aerofoil fins: foil, crescent)

NAME = "Cladoselache"

BACK = (0.22, 0.25, 0.29)
FLANK = (0.42, 0.45, 0.48)
BELLY = (0.90, 0.90, 0.88)
FIN = (0.26, 0.29, 0.33)
FIN_EDGE = (0.16, 0.18, 0.21)
MOUTH = (0.08, 0.05, 0.05)
SPINE = (0.80, 0.76, 0.66)
SPINE_RIDGE = (0.45, 0.42, 0.36)
GILL = (0.12, 0.13, 0.15)

# fusiform shark body, depth ~0.17 of length, widest at the pectoral girdle (~0.15 L),
# blunt rounded snout, slim peduncle whose axis turns up into the upper tail lobe
# (Cladoselache skeletal, Commons "Cladoselache_skeletal.png": top, side, bottom views)
PROF = ef.Profile([
    (-0.80, 0.012, 0.018, 0.014, -0.012),
    (-0.775, 0.058, 0.060, 0.046, -0.010),
    (-0.70, 0.100, 0.100, 0.080, -0.006),
    (-0.56, 0.126, 0.132, 0.108, 0.000),
    (-0.38, 0.130, 0.142, 0.118, 0.004),
    (-0.16, 0.110, 0.124, 0.102, 0.008),
    (0.06, 0.074, 0.084, 0.068, 0.012),
    (0.24, 0.044, 0.050, 0.040, 0.018),
    (0.38, 0.030, 0.034, 0.028, 0.028),
    (0.48, 0.026, 0.028, 0.024, 0.042),
    (0.54, 0.016, 0.020, 0.014, 0.060),
    (0.59, 0.003, 0.004, 0.003, 0.080),
], power=2.0)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.35


def skin_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY)
    # five gill slits
    if -0.58 < co.y < -0.42 and abs(u) > 0.55 and -0.6 < v < 0.3:
        ph = (co.y + 0.58) / 0.032
        c = nh.lerp(c, GILL, 0.85 * (1.0 - nh.smoothstep(0.08, 0.2, abs(ph - round(ph)))))
    return c


def fin_paint(s_, c, co):
    return nh.lerp(FIN, FIN_EDGE, 0.7 * nh.smoothstep(0.6, 1.0, max(s_, c)))


def under_paint(s_, c, co):
    col = fin_paint(s_, c, co)
    return nh.lerp(col, BELLY, 0.35 * nh.smoothstep(0.0, -0.1, co.z) * (1 - s_))


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, PROF.y1, skin_color, ny=70, na=32)
    up = Vector((0, 0, 1))
    # first dorsal: tall, broad-based triangle with a rounded tip, a stout spine on its
    # leading edge; second dorsal the same shape, smaller
    for y0, y1, h, sw, th in ((-0.28, -0.08, 0.20, 0.18, 0.032), (0.10, 0.22, 0.11, 0.11, 0.022)):
        r = Vector((0, y0, PROF.top(y0) - 0.012))
        e1 = Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0)))
        lead, trail = ta.crescent(h, 0.02, 0.05, y1 - y0, sw)
        ta.foil(mb, r, e1, up, lead, trail, lambda q, t=th: t * (1 - q) + 0.005, fin_paint, ns=10, nc=8)
    base = Vector((0.0, -0.285, PROF.top(-0.285) - 0.006))
    ef.spine(mb, base, base + Vector((0.0, 0.085, 0.165)), 0.014, SPINE, SPINE_RIDGE, sides=8)
    # lunate tail: nearly equal swept upper and lower lobes, the upper one carrying the
    # upturned axis
    for sgn, yr, span, c0, sw, d in ((1, 0.40, 0.30, 0.19, 0.38, (0, 0.62, 1)),
                                     (-1, 0.42, 0.26, 0.17, 0.33, (0, 0.58, -1))):
        # both lobes root on the axis of the peduncle, so they merge into one broad base
        r = Vector((0, yr, PROF.CZ(yr) + sgn * 0.004))
        lead, trail = ta.crescent(span, 0.03, 0.10, c0, sw)
        ta.foil(mb, r, Vector((0, 1, 0.25 * sgn)), Vector(d), lead, trail,
                lambda q: 0.034 * (1 - q) ** 1.2 + 0.005, fin_paint, ns=12, nc=8)
    for s in (1, -1):
        # huge broad-based pectorals: long root, rounded tip, swept back and down
        r = PROF.point(-0.50, -0.70, -0.010)
        r.x *= s
        lead, trail = ta.crescent(0.30, 0.09, 0.0, 0.22, 0.20)
        ta.foil(mb, r, Vector((s * 0.10, 1, 0.08)), Vector((s * 0.85, 0.30, -0.50)), lead, trail,
                lambda q: 0.040 * (1 - q) ** 1.1 + 0.006, under_paint, ns=12, nc=9)
        # small pelvic fins far back
        r = PROF.point(0.08, -1.05, -0.006)
        r.x *= s
        lead, trail = ta.crescent(0.075, 0.015, 0.02, 0.085, 0.10)
        ta.foil(mb, r, Vector((s * 0.1, 1, 0.0)), Vector((s * 0.7, 0.5, -0.7)), lead, trail,
                lambda q: 0.018 * (1 - q) + 0.004, under_paint, ns=6, nc=6)
        # broad horizontal keel along each side of the tail stalk
        ys = [0.30 + 0.20 * k / 8 for k in range(9)]
        edge = [(s * (PROF.W(y) + 0.040 * math.sin(math.pi * k / 8) ** 0.8), y, PROF.CZ(y)) for k, y in enumerate(ys)]
        root = [(s * PROF.W(y) * 0.5, y, PROF.CZ(y)) for y in ys]
        fish.fin(mb, root, edge, ef.ray_color(FIN, FIN, FIN_EDGE, 1, rays=False, edge_amount=0.6),
                 rows=2, th0=0.012, th1=0.003, normal=(0, 0, 1))
    ef.mouth_line(mb, PROF, -0.795, -0.68, mouth_z, MOUTH, r=0.006, grow=0.003)
    ef.surface_eye(mb, PROF, -0.70, 0.35, 0.030, (0.95, -0.25, 0.15), iris=(0.55, 0.55, 0.45))
    return df.finish(mb, NAME, roughness=0.35)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

"""
Procedural Antarctilamna prisca for the map: an early shark-like chondrichthyan from the
Middle Devonian (Givetian, about 385 million years ago) rivers and lakes of Antarctica and
south-eastern Australia; roughly a metre long.

One of the oldest well-preserved sharks, and a freshwater one: a slender, rather
elongated, almost eel-like body; a single long, stout, ribbed fin spine standing on the
shoulders just behind the head in front of the first dorsal fin; a long, low second dorsal
fin running along the back; and an upturned (heterocercal) tail. Its small teeth were
"diplodont", with two large diverging cusps for gripping slippery prey.

Smooth skin loft plus fin webs (nh_dev_fish). Colours are unknown: dark olive-brown
above, pale below.

Usage:
  blender --background --python tools/blender/antarctilamna_prisca.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Antarctilamna.fbx (Swim: pivot at the body centre,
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

NAME = "Antarctilamna"

BACK = (0.24, 0.22, 0.12)
FLANK = (0.46, 0.42, 0.26)
BELLY = (0.88, 0.84, 0.72)
BLOTCH = (0.14, 0.13, 0.07)
FIN = (0.28, 0.26, 0.15)
FIN_EDGE = (0.16, 0.15, 0.09)
MOUTH = (0.08, 0.05, 0.04)
GILL = (0.12, 0.11, 0.07)
SPINE = (0.82, 0.76, 0.60)
SPINE_RIDGE = (0.46, 0.40, 0.28)
TOOTH = (0.95, 0.92, 0.84)

# Slender, elongate shark (Young 1982 restoration; Bogdanov): depth ~0.12 of the length,
# width ~0.9 of the depth, rounded snout, long upturned tail.
PROF = ef.Profile([
    (-0.80, 0.008, 0.016, 0.012, -0.006),
    (-0.77, 0.044, 0.048, 0.038, -0.006),
    (-0.70, 0.072, 0.076, 0.064, -0.004),
    (-0.58, 0.088, 0.096, 0.084, 0.000),
    (-0.40, 0.090, 0.102, 0.090, 0.002),
    (-0.15, 0.080, 0.090, 0.080, 0.004),
    (0.10, 0.060, 0.068, 0.060, 0.006),
    (0.30, 0.040, 0.044, 0.038, 0.012),
    (0.46, 0.024, 0.026, 0.022, 0.026),
    (0.60, 0.014, 0.015, 0.013, 0.050),
    (0.72, 0.007, 0.008, 0.007, 0.075),
    (0.80, 0.002, 0.002, 0.002, 0.092),
], power=2.0)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.35


def skin_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.3)
    # small dark spots over the back and flanks (inferred, as in Bogdanov's restoration)
    sp = nh.smoothstep(0.30, 0.42, ef.mottle(co, 30.0, 2.0))
    c = nh.lerp(c, BLOTCH, 0.55 * sp * nh.smoothstep(-0.35, 0.1, v))
    if -0.62 < co.y < -0.50 and abs(u) > 0.55 and -0.6 < v < 0.3:
        ph = (co.y + 0.62) / 0.024
        c = nh.lerp(c, GILL, 0.85 * (1.0 - nh.smoothstep(0.08, 0.2, abs(ph - round(ph)))))
    return c


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, PROF.y1, skin_color, ny=60, na=24)
    plain = ef.ray_color(FIN, FIN, FIN_EDGE, 1, rays=False, edge_amount=0.8)
    fpaint = lambda s_, c, co: plain(c, s_, co)  # noqa: E731
    up = Vector((0, 0, 1))
    # long, stout ribbed spine on the shoulders, leaning back; it is the leading edge of the
    # swept, triangular first dorsal fin
    base = Vector((0.0, -0.44, PROF.top(-0.44) - 0.004))
    tip = base + Vector((0.0, 0.12, 0.20))
    ef.spine(mb, base, tip, 0.016, SPINE, SPINE_RIDGE, sides=8)
    y0, y1 = -0.435, -0.28
    lead, trail = ta.crescent(0.19, 0.0, 0.03, y1 - y0, 0.12)
    ta.foil(mb, Vector((0, y0, PROF.top(y0) - 0.008)), Vector((0, y1 - y0, PROF.top(y1) - PROF.top(y0))), up,
            lead, trail, lambda q: 0.018 * (1 - q) + 0.003, fpaint, ns=9, nc=8)
    # second dorsal (no spine) and anal fin, smaller, swept, rounded tips
    for y0, y1, h, sw, sgn in ((0.10, 0.24, 0.085, 0.15, 1), (0.22, 0.32, 0.060, 0.11, -1)):
        z0 = PROF.top(y0) - 0.008 if sgn > 0 else PROF.bot(y0) + 0.008
        z1 = PROF.top(y1) - 0.006 if sgn > 0 else PROF.bot(y1) + 0.006
        lead, trail = ta.crescent(h, 0.015, 0.03, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.014 * (1 - q) + 0.003, fpaint, ns=8, nc=8)
    # heterocercal tail: low, long lower lobe under the upturned axis and a thin upper
    # fringe (Bogdanov restorations; xenacanth-/ctenacanth-like)
    y0, y1 = 0.42, 0.79
    lead, trail = ta.crescent(0.115, 0.02, 0.02, y1 - y0, 0.20)
    ta.foil(mb, Vector((0, y0, PROF.bot(y0) + 0.006)), Vector((0, y1 - y0, PROF.bot(y1) - PROF.bot(y0))), -up,
            lead, trail, lambda q: 0.014 * (1 - q) + 0.003, fpaint, ns=10, nc=12)
    df.web(mb, PROF, 0.50, 0.80, lambda u: (0.02, 0.022 * df.bump(u, 0.6) + 0.003), plain,
           side=1, n=7, rows=2)
    for s in (1, -1):
        # broad, rounded pectoral paddles and small pelvics, swept back and down
        for y, ang, dv, span, c0 in ((-0.50, -0.70, (0.80, 0.45, -0.40), 0.19, 0.14),
                                     (0.12, -1.00, (0.65, 0.60, -0.45), 0.08, 0.06)):
            root = PROF.point(y, ang, -0.006)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            lead, trail = ta.crescent(span, 0.03, -0.01, c0, c0 * 0.75)
            ta.foil(mb, root, Vector((0, 1, 0)), d, lead, trail, lambda q: 0.016 * (1 - q) + 0.003, fpaint,
                    ns=9, nc=8)
        # two-cusped (diplodont) teeth at the front of the jaw
        for k in range(3):
            y = -0.785 + 0.018 * k
            z = mouth_z(y)
            x = s * (PROF.W(y) * 0.85)
            for c in (-1, 1):
                mb.add(nh.tube([(x, y, z + 0.002), (x, y + c * 0.006, z - 0.016)], [0.004, 0.0], sides=4), TOOTH)
    ef.mouth_line(mb, PROF, -0.79, -0.70, mouth_z, MOUTH, r=0.005, grow=0.003)
    ef.surface_eye(mb, PROF, -0.71, 0.35, 0.024, (0.95, -0.25, 0.15), iris=(0.60, 0.55, 0.35))
    return df.finish(mb, NAME, roughness=0.4)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

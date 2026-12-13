"""
Procedural Onychodus jandemarrai for the map: an onychodont lobe-finned fish from the
Late Devonian (Frasnian, about 380 million years ago) Gogo reef of Western Australia;
roughly a metre long.

A long-bodied ambush predator covered in rounded-rhombic scales, with a big head and a
wide gape. Its signature weapon was a pair of tooth whorls at the very front of the
lower jaw: curved rows of huge fangs that stuck up in front of the snout when the mouth
closed (they fitted into notches in the upper jaw), backed by rows of smaller sharp
teeth. Fleshy lobed paired fins, two dorsal fins far back and a tail with a long,
symmetrical fringe.

Bony head + rhombic scale lattice (nh_early_fish) with fin webs and lobes (nh_dev_fish).
Colours are unknown: dark green-olive back, mottled flanks, pale belly.

Usage:
  blender --background --python tools/blender/onychodus_jandemarrai.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Onychodus.fbx (Swim: pivot at the body centre,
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

NAME = "Onychodus"

BACK = (0.22, 0.30, 0.18)
FLANK = (0.56, 0.58, 0.36)
BELLY = (0.88, 0.86, 0.72)
BLOTCH = (0.10, 0.13, 0.08)
HEAD = (0.58, 0.58, 0.38)
HEAD_TOP = (0.26, 0.32, 0.19)
SUTURE = (0.10, 0.12, 0.07)
MOUTH = (0.12, 0.05, 0.05)
TOOTH = (0.95, 0.92, 0.82)
FIN = (0.26, 0.30, 0.18)
FIN_EDGE = (0.52, 0.54, 0.34)
RAY = (0.12, 0.14, 0.08)

# Long, low onychodont (Andrews et al. 2006 restoration "OnychodusDB15", skull diagram and
# holotype skull): depth ~0.14 of the length, head ~0.21 of the length with a fairly pointed
# snout, a long gape reaching behind the eye and a deep cheek; narrow skull roof from above.
PROF = ef.Profile([
    (-0.80, 0.010, 0.012, 0.012, -0.020),
    (-0.775, 0.036, 0.040, 0.036, -0.016),
    (-0.71, 0.064, 0.072, 0.066, -0.010),
    (-0.62, 0.086, 0.100, 0.094, -0.004),
    (-0.50, 0.098, 0.116, 0.110, 0.000),
    (-0.32, 0.094, 0.116, 0.108, 0.002),
    (-0.10, 0.082, 0.104, 0.096, 0.002),
    (0.12, 0.064, 0.082, 0.076, 0.002),
    (0.32, 0.044, 0.056, 0.052, 0.002),
    (0.52, 0.026, 0.032, 0.030, 0.002),
    (0.70, 0.012, 0.014, 0.013, 0.002),
    (0.80, 0.002, 0.003, 0.003, 0.002),
], power=lambda y: 2.2 if y < -0.45 else 2.0)

Y_HEAD = -0.47


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.10


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.3, -0.85, v) * 0.6)
    phi = ef.phi_of(PROF, co)
    seeds = [(-0.74, 0.3), (-0.64, 0.25), (-0.58, 0.9), (-0.54, 1.4), (-0.66, 1.6), (-0.70, 2.1)]
    c = nh.lerp(c, SUTURE, 0.6 * ef.plates(seeds, co.y, phi, sy=1.0, sphi=0.06, width=0.010))
    c = nh.lerp(c, SUTURE, 0.8 * (1.0 - nh.smoothstep(0.004, 0.012, abs(co.y - (Y_HEAD - 0.015 - 0.02 * abs(v))))))
    return c


def scale_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.35)
    # irregular dark vertical bars down the flanks (camouflage for a reef lurker; inferred)
    bar = 0.5 + 0.5 * math.sin(co.y * 48.0 + 2.5 * math.sin(co.z * 22.0 + co.y * 7.0))
    return nh.lerp(c, BLOTCH, 0.45 * nh.smoothstep(0.72, 0.95, bar) * nh.smoothstep(-0.5, 0.2, v))


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.25 + 0.3 * t)


def fangs(mb):
    """Paired symphyseal tooth whorls at the chin: three slender, laterally compressed,
    recurved tusks each (adult), rising in an arc ahead of the snout, the front one largest;
    they fold into pits in the snout when the mouth closes (Andrews et al. 2006)."""
    for s in (1, -1):
        for k, (dy, h) in enumerate(((-0.002, 0.120), (0.018, 0.092), (0.036, 0.064))):
            y = -0.782 + dy
            x = s * 0.013
            z = mouth_z(y) - 0.010
            base = Vector((x, y, z))
            pts = [base + Vector((0, -0.010 * t - 0.030 * t * t * (1 - t) * 4, h * t ** 0.9 - 0.02 * h * t * t))
                   for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            pts[-1].y += 0.012  # tip hooks back towards the head
            r0 = 0.013 - 0.002 * k
            mb.add(nh.tube(pts, [r0, r0 * 0.85, r0 * 0.6, r0 * 0.35, 0.0], sides=8), TOOTH)


def fins(mb):
    """Onychodont fins (restoration and skeleton): small first dorsal mid-body, long low
    second dorsal and large anal far back, a symmetrical, broad, rounded-pointed tail with
    the axis running to its tip; narrow lobed pectorals, leaf pelvics. Aerofoils (ta.foil)."""
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    fpaint = lambda n: (lambda s_, c, co: rays(n)(c, s_, co))  # noqa: E731
    up = Vector((0, 0, 1))
    for y0, y1, h, sw, sgn in ((0.02, 0.14, 0.085, 0.11, 1), (0.26, 0.44, 0.105, 0.17, 1),
                               (0.24, 0.40, 0.115, 0.17, -1)):
        z0 = PROF.top(y0) - 0.008 if sgn > 0 else PROF.bot(y0) + 0.008
        z1 = PROF.top(y1) - 0.008 if sgn > 0 else PROF.bot(y1) + 0.008
        lead, trail = ta.crescent(h, 0.02, 0.02, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.020 * (1 - q) + 0.004, fpaint(5), ns=9, nc=8)
    for sgn in (1, -1):
        y0, y1 = 0.48, 0.80
        z0 = PROF.top(y0) - 0.005 if sgn > 0 else PROF.bot(y0) + 0.005
        z1 = PROF.top(y1) if sgn > 0 else PROF.bot(y1)
        lead, trail = ta.crescent(0.125, 0.04, -0.05, y1 - y0, 0.30)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn + Vector((0, 0.35, 0)),
                lead, trail, lambda q: 0.018 * (1 - q) + 0.003, fpaint(9), ns=10, nc=12)
    for s in (1, -1):
        for y, ang, dv, lobe_l, r0, span, c0 in ((-0.43, -0.85, (0.40, 0.60, -0.65), 0.08, 0.024, 0.18, 0.075),
                                                 (0.14, -1.25, (0.35, 0.70, -0.60), 0.07, 0.020, 0.16, 0.080)):
            root = PROF.point(y, ang, -0.004)
            root.x *= s
            d = Vector((dv[0] * s, dv[1], dv[2])).normalized()
            ef.lobe(mb, root, root + d * lobe_l, r0, lobe_paint, sides=8, flat=0.55)
            lead, trail = ta.crescent(span, 0.02, -0.03, c0, c0 * 0.5)
            ta.foil(mb, root + d * 0.010 - Vector((0, 0.010, 0)), Vector((0, 1, 0)), d, lead, trail,
                    lambda q: 0.013 * (1 - q) + 0.003, fpaint(5), ns=9, nc=8)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=16, na=26, grow=0.004)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 56, 22, scale_color, lift=0.004, fade_y=(0.45, 0.75))
    fins(mb)
    ef.mouth_line(mb, PROF, -0.79, -0.54, mouth_z, MOUTH, grow=0.005)
    df.teeth(mb, PROF, -0.76, -0.56, mouth_z, 12, 0.011, TOOTH)
    fangs(mb)
    ef.surface_eye(mb, PROF, -0.66, 0.50, 0.026, (0.9, -0.3, 0.3), iris=(0.80, 0.60, 0.20))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

"""
Procedural Hyneria lindae for the map: a giant tristichopterid lobe-finned fish from the
Late Devonian (Famennian, about 365 million years ago) Catskill Formation of Pennsylvania
(Red Hill); estimated 2.5-3 m long, the top predator of its rivers.

A heavy, deep-bodied relative of Eusthenopteron: a broad, blunt, rather short head with a
wide gape and big fangs at the front of the jaws, small eyes, a large sensory-canal system
on the skull, big rounded lobed pectoral fins, dorsal and anal fins set far back and a
broad, near-symmetrical tail. The trunk carries large round overlapping scales.

Built from nh_dev_fish / nh_early_fish pieces. Colours are unknown: dark greenish-brown
with a paler belly.

Usage:
  blender --background --python tools/blender/hyneria_lindae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hyneria.fbx (Swim: pivot at the body centre,
facing -Y). About 1.6 units long.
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

NAME = "Hyneria"

BACK = (0.16, 0.18, 0.13)
FLANK = (0.34, 0.36, 0.26)
BELLY = (0.74, 0.72, 0.58)
BLOTCH = (0.10, 0.11, 0.08)
HEAD = (0.32, 0.32, 0.23)
HEAD_TOP = (0.20, 0.21, 0.15)
PIT = (0.08, 0.08, 0.06)
MOUTH = (0.09, 0.05, 0.04)
GUM = (0.45, 0.20, 0.17)
TOOTH = (0.94, 0.90, 0.80)
FIN = (0.26, 0.27, 0.19)
FIN_EDGE = (0.48, 0.48, 0.34)
RAY = (0.12, 0.13, 0.09)

# elongate tristichopterid: depth ~0.17 of length, long low head (~0.22 of length) with a
# broad, rounded snout (Daeschler & Downs 2009; Commons "Hyneria.jpg", Eusthenopteron models)
PROF = ef.Profile([
    (-0.80, 0.026, 0.024, 0.024, -0.016),
    (-0.77, 0.078, 0.058, 0.054, -0.013),
    (-0.70, 0.108, 0.084, 0.080, -0.007),
    (-0.58, 0.124, 0.110, 0.102, 0.000),
    (-0.42, 0.120, 0.136, 0.126, 0.004),
    (-0.22, 0.110, 0.140, 0.130, 0.006),
    (0.00, 0.093, 0.124, 0.115, 0.006),
    (0.20, 0.070, 0.094, 0.088, 0.006),
    (0.36, 0.050, 0.068, 0.062, 0.006),
    (0.55, 0.029, 0.037, 0.034, 0.006),
    (0.72, 0.011, 0.014, 0.013, 0.006),
    (0.80, 0.002, 0.003, 0.003, 0.006),
], power=lambda y: 2.25 if y < -0.45 else 2.05)

Y_HEAD = -0.44


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.30


def head_color(co, n):
    u, v = PROF.rel(co)
    c = nh.lerp(HEAD, HEAD_TOP, nh.smoothstep(0.0, 0.9, v))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.35, -0.85, v) * 0.6)
    # big sensory pits of the canal system, in lines over the skull
    pit = nh.smoothstep(0.30, 0.50, ef.mottle(co, 26.0, 4.0))
    c = nh.lerp(c, PIT, 0.6 * pit)
    c = nh.lerp(c, PIT, 0.8 * (1.0 - nh.smoothstep(0.005, 0.014, abs(co.y - (Y_HEAD - 0.015 - 0.025 * abs(v))))))
    if co.y < -0.52 and abs(u) > 0.4:
        c = nh.lerp(c, GUM, 0.7 * (1.0 - nh.smoothstep(0.006, 0.016, abs(co.z - mouth_z(co.y)))))
    return c


def scale_color(co, u, v):
    return ef.countershade(v, BACK, FLANK, BELLY, co, BLOTCH, 0.5)


def tail_edge(u, s):
    """Edge of the upper (s=1) or lower lobe: a swept lobe ending at u~0.72, then the
    low fringe of the central axial lobe."""
    if u < 0.72:
        h = 0.15 * math.sin(math.pi * min(1.0, 0.08 + u / 0.72 * 0.92)) ** 0.75 * (0.55 + 0.45 * u / 0.72)
        return 0.16 * u, s * (h + 0.006)
    t = (u - 0.72) / 0.28
    return 0.16 * 0.72 * (1 - t) + 0.02 * t, s * (0.018 * (1 - t) + 0.004)


def lobe_paint(t, co):
    return nh.lerp(FLANK, BACK, 0.3 + 0.3 * t)


def build():
    mb = nh.MeshBuilder()
    ef.head_shell(mb, PROF, Y_HEAD, head_color, ny=16, na=28, grow=0.005)
    ef.scale_shell(mb, PROF, Y_HEAD - 0.02, 0.78, 50, 22, scale_color, lift=0.006, shine=0.18,
                   fade_y=(0.45, 0.75))
    rays = lambda n: ef.ray_color(FIN, RAY, FIN_EDGE, n)  # noqa: E731
    up = Vector((0, 0, 1))
    fpaint = lambda s_, c, co: rays(5)(c, s_, co)  # noqa: E731
    # first dorsal mid-body, second dorsal and anal far back: pointed, swept aerofoils
    for y0, y1, h, sw, sgn in ((-0.02, 0.12, 0.15, 0.20, 1), (0.25, 0.38, 0.14, 0.19, 1),
                               (0.22, 0.36, 0.13, 0.18, -1)):
        z0 = PROF.top(y0) - 0.012 if sgn > 0 else PROF.bot(y0) + 0.012
        z1 = PROF.top(y1) - 0.012 if sgn > 0 else PROF.bot(y1) + 0.012
        lead, trail = ta.crescent(h, 0.03, 0.05, y1 - y0, sw)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.030 * (1 - q) + 0.005, fpaint, ns=9, nc=8)
    # three-lobed (diphycercal) tail: equal pointed, swept upper and lower lobes and the axis
    # running on into a small central lobe
    for sgn in (1, -1):
        y0, y1 = 0.42, 0.70
        z0 = PROF.top(y0) - 0.010 if sgn > 0 else PROF.bot(y0) + 0.010
        z1 = PROF.top(y1) - 0.004 if sgn > 0 else PROF.bot(y1) + 0.004
        lead, trail = ta.crescent(0.21, 0.04, 0.05, y1 - y0, 0.30)
        ta.foil(mb, Vector((0, y0, z0)), Vector((0, y1 - y0, z1 - z0)), up * sgn, lead, trail,
                lambda q: 0.030 * (1 - q) + 0.005, lambda s_, c, co: rays(9)(c, s_, co), ns=10, nc=12)
    for side in (1, -1):
        df.web(mb, PROF, 0.62, 0.80, lambda u, s=side: (0.03 * u, s * (0.030 * df.bump(u, 0.7, 0.1) + 0.004)),
               rays(3), side=side, n=ef.ray_cols(3), rows=2)
    for s in (1, -1):
        df.lobed_fin(mb, PROF, s, -0.40, -0.85, (0.6, 0.6, -0.5), 0.30, 0.045, lobe_paint, rays(6),
                     web_w=0.09, cols=ef.ray_cols(6))
        df.lobed_fin(mb, PROF, s, 0.04, -1.2, (0.45, 0.8, -0.4), 0.18, 0.030, lobe_paint, rays(4),
                     web_w=0.05, cols=ef.ray_cols(4))
    ef.mouth_line(mb, PROF, -0.795, -0.52, mouth_z, MOUTH, r=0.006, grow=0.006)
    # big fangs at the front of both jaws, small teeth behind
    df.teeth(mb, PROF, -0.785, -0.74, mouth_z, 2, 0.045, TOOTH, r=0.012)
    df.teeth(mb, PROF, -0.775, -0.735, lambda y: mouth_z(y) - 0.006, 1, 0.035, TOOTH, r=0.010, up=1)
    df.teeth(mb, PROF, -0.73, -0.54, mouth_z, 8, 0.015, TOOTH)
    ef.surface_eye(mb, PROF, -0.67, 0.55, 0.020, (0.85, -0.3, 0.4), iris=(0.62, 0.50, 0.20))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

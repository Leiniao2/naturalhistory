"""
Procedural Belantsea montana (Early Carboniferous, Serpukhovian Bear Gulch Limestone of
Montana; a petalodont holocephalan, holotype adult 24 cm long, 9 cm deep - Lund 1989) for
map colonies (Swim style).

A deep, laterally compressed, leaf-shaped body (trunk depth ~0.37 of the length, width ~0.4
of the depth) with a short blunt head, eyes set well back, and a small terminal mouth with a
few large triangular teeth forming a beak; two large spineless, rounded dorsal fins that
together round off the top of the disc; huge, broad, rounded wing-like pectoral fins set
low behind the head; broad pelvic fins placed far back, near the tail; no anal fin; and a
short peduncle ending in a small rounded tail fin (Stanton F. Fink's restoration, Commons
"Belantsea montana.png"; holotype MV 7698; prehistoric-wildlife.com silhouette). All fins
are aerofoils with rounded, swept outlines. Colours unknown: brown-purple with darker spots,
pale belly. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/belantsea_montana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Belantsea.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_early_fish as ef  # noqa: E402
import nh_dev_fish as df  # noqa: E402
import nh_foil as nf  # noqa: E402  (aerofoil fins with round tips)

NAME = "Belantsea"

BACK = (0.28, 0.17, 0.21)
FLANK = (0.45, 0.31, 0.32)
BELLY = (0.84, 0.77, 0.71)
SPOT = (0.16, 0.08, 0.11)
FIN = (0.34, 0.21, 0.24)
FIN_EDGE = (0.50, 0.36, 0.36)
RAY = (0.22, 0.12, 0.15)
MOUTH = (0.12, 0.07, 0.08)
TOOTH = (0.93, 0.88, 0.76)

# (y, half width, top, bottom, centre z): depth 0.40 / length 1.06 = 0.38 (holotype 9/24).
PROF = ef.Profile([
    (-0.50, 0.022, 0.080, 0.040, -0.085),
    (-0.49, 0.048, 0.145, 0.075, -0.065),
    (-0.45, 0.064, 0.205, 0.115, -0.040),
    (-0.36, 0.074, 0.228, 0.150, -0.020),
    (-0.24, 0.080, 0.235, 0.180, -0.004),
    (-0.10, 0.078, 0.215, 0.186, 0.000),
    (0.04, 0.068, 0.180, 0.164, 0.002),
    (0.16, 0.052, 0.126, 0.118, 0.004),
    (0.26, 0.034, 0.072, 0.070, 0.004),
    (0.36, 0.020, 0.036, 0.034, 0.004),
    (0.44, 0.012, 0.022, 0.020, 0.004),
    (0.50, 0.004, 0.008, 0.008, 0.004),
], power=2.0)


def mouth_z(y):
    return PROF.CZ(y) - PROF.HB(y) * 0.30


def skin_color(co, u, v):
    c = ef.countershade(v, BACK, FLANK, BELLY)
    sp = nh.smoothstep(0.38, 0.46, ef.mottle(co, 22.0, 3.0)) * nh.smoothstep(-0.6, 0.0, v)
    return nh.lerp(c, SPOT, 0.75 * sp)


def fins(mb):
    """Rounded paddle fins (nh_foil.foil: aerofoil sections, round tips)."""
    def paint(n):
        rc = ef.ray_color(FIN, RAY, FIN_EDGE, n, ray_amount=0.25)
        return lambda co, nn: rc(0.5 + 3.0 * co.y, 0.6, co)

    def add(origin, chord, span, st, th, n):
        mb.add(nf.foil(origin, chord, span, st, th, rows=12, nc=9), paint(n))
    # two large rounded spineless dorsals rounding the top of the disc
    for y0, st in ((-0.31, [(0, 0, 0.27), (0.06, 0.01, 0.28), (0.12, 0.06, 0.26), (0.16, 0.10, 0.23), (0.175, 0.14, 0.21), (0.183, 0.17, 0.19)]),
                   (0.01, [(0, 0, 0.23), (0.05, 0.01, 0.24), (0.10, 0.05, 0.22), (0.14, 0.08, 0.19), (0.153, 0.11, 0.175), (0.16, 0.14, 0.155)])):
        add(Vector((0, y0, PROF.top(y0 + 0.1) - 0.03)), Vector((0, 1, 0)), Vector((0, 0.3, 1)), st, 0.024, 9)
    # small rounded tail paddle on the short peduncle: chord vertical, span tailwards
    add(Vector((0, 0.38, PROF.CZ(0.38))), Vector((0, 0, -1)), Vector((0, 1, 0)),
        [(0, -0.05, 0.05), (0.04, -0.085, 0.085), (0.10, -0.08, 0.08), (0.14, -0.045, 0.045), (0.16, -0.012, 0.012)],
        0.012, 6)
    for s in (1, -1):
        # huge wing-like pectorals: broad, rounded, out-down-back from the low flank
        root = PROF.point(-0.30, -0.85, -0.010)
        root.x *= s
        add(root, Vector((0, 1, 0.15)), Vector((0.80 * s, 0.30, -0.52)),
            [(0, 0, 0.20), (0.10, -0.02, 0.25), (0.20, -0.01, 0.255), (0.28, 0.03, 0.22), (0.33, 0.07, 0.17), (0.355, 0.11, 0.13), (0.362, 0.12, 0.125)], 0.026, 10)
        # broad pelvics far back near the tail
        root = PROF.point(0.10, -1.25, -0.008)
        root.x *= s
        add(root, Vector((0, 1, 0)), Vector((0.45 * s, 0.35, -0.80)),
            [(0, 0, 0.11), (0.07, -0.01, 0.13), (0.12, 0.02, 0.11), (0.15, 0.045, 0.08), (0.158, 0.058, 0.066)], 0.016, 6)


def build():
    mb = nh.MeshBuilder()
    df.skin(mb, PROF, PROF.y0, PROF.y1, skin_color, ny=48, na=28)
    fins(mb)
    ef.mouth_line(mb, PROF, -0.498, -0.45, mouth_z, MOUTH, grow=0.004)
    # beak of a few large triangular petal teeth
    df.teeth(mb, PROF, -0.495, -0.47, mouth_z, 3, 0.018, TOOTH, r=0.008)
    ef.surface_eye(mb, PROF, -0.38, 0.40, 0.036, (0.9, -0.3, 0.3), iris=(0.75, 0.62, 0.35))
    return df.finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **df.PREVIEW)

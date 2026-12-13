"""
Procedural Helicoplacus gilberti (early Cambrian helicoplacoid echinoderm, a few cm).

An upright inverted-pear / spindle test, its pointed lower end planted in the sea floor,
widest about two-thirds up with a rounded upper pole; the interambulacral skin is rows of
small rectangular plates in shallow, accordion-like helical pleats; a raised, biserial
triradiate ambulacrum starts at the mouth on the side - one branch spirals down about
1.5 turns, two spiral up (one and a half turn). Tan plates, reddish ambulacra (colour
inferred). Fixed: pivot on the seabed.

Output: Assets/Resources/Models/Species/Helicoplacus.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

PLATE = (0.86, 0.66, 0.44)
SEAM = (0.50, 0.32, 0.18)
AMB = (0.78, 0.30, 0.22)
AMB_SEAM = (0.46, 0.14, 0.10)
MOUTH = (0.20, 0.08, 0.06)

H = 1.0
ROWS = 34            # pleat rows of interambulacral plates up the test
MOUTH_T, MOUTH_A = 0.62, 0.0


def radius(t):
    """Inverted pear / spindle (Derstler 1985, Paul & Smith 1984 reconstructions): pointed lower
    end planted in the mud, widest ~68% up, rounded upper pole (t = 0 ground .. 1 top)."""
    R = 0.2
    if t < 0.68:
        return 0.025 + (R - 0.025) * math.sin(0.5 * math.pi * t / 0.68) ** 1.25
    return R * math.sqrt(max(0.0, 1 - ((t - 0.68) / 0.32) ** 2)) ** 0.9 + 0.003


def pleat(t, a):
    """Shallow helical pleats: phase climbs one row per turn (left-handed spiral)."""
    return ROWS * t + a / math.tau


def test_mesh():
    bm = bmesh.new()
    nz, na = 80, 48
    rings = []
    for i in range(nz + 1):
        t = 0.004 + 0.992 * i / nz
        row = []
        for j in range(na):
            a = j / na * math.tau
            ph = pleat(t, a)
            bump = 1 + 0.035 * (abs(math.cos(math.pi * ph)) ** 0.6 - 0.6) * nh.smoothstep(0.02, 0.15, t) \
                * nh.smoothstep(1.0, 0.9, t)
            r = radius(t) * bump
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), H * t)))
        rings.append(row)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(na):
            bm.faces.new((r0[j], r0[(j + 1) % na], r1[(j + 1) % na], r1[j]))
    bot = bm.verts.new((0, 0, 0))
    top = bm.verts.new((0, 0, H))
    for j in range(na):
        bm.faces.new((bot, rings[0][(j + 1) % na], rings[0][j]))
        bm.faces.new((top, rings[-1][j], rings[-1][(j + 1) % na]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def test_col(co, n):
    t = co.z / H
    a = math.atan2(co.y, co.x)
    ph = pleat(t, a)
    c = nh.lerp(SEAM, PLATE, nh.smoothstep(0.08, 0.3, abs(math.sin(math.pi * ph))))
    # small rectangular plates along each pleat row
    q = abs(math.sin(a * 46 + 1.7 * math.floor(ph)))
    return nh.lerp(SEAM, c, nh.smoothstep(0.05, 0.25, q))


def ambulacrum(t0, a0, t1, turns, n=60):
    """Raised biserial food groove following the test surface on a spiral path."""
    pts, rad = [], []
    for i in range(n + 1):
        u = i / n
        t = t0 + (t1 - t0) * u
        a = a0 + turns * math.tau * u
        r = radius(t) * 1.012 + 0.002
        pts.append((r * math.cos(a), r * math.sin(a), H * t))
        rad.append(0.015 * (1 - 0.5 * u) + 0.004)
    rad[-1] = 0.0
    return nh.tube(pts, rad, sides=6, scale_xy=(1.0, 0.35))


def amb_col(co, n):
    k = abs(math.sin(co.z * 160 + math.atan2(co.y, co.x) * 3))
    return nh.lerp(AMB_SEAM, AMB, nh.smoothstep(0.1, 0.45, k))


def build():
    mb = nh.MeshBuilder()
    mb.add(test_mesh(), test_col)
    # triradiate ambulacrum from the mouth on the side: one branch spirals down ~1.5 turns,
    # two spiral up (one full turn, one half a turn) - left-handed (Derstler 1985)
    mb.add(ambulacrum(MOUTH_T, MOUTH_A, 0.1, -1.5), amb_col)
    mb.add(ambulacrum(MOUTH_T, MOUTH_A, 0.95, 1.0), amb_col)
    mb.add(ambulacrum(MOUTH_T, MOUTH_A, 0.8, 0.5), amb_col)
    r = radius(MOUTH_T)
    mb.add(nh.uv_ellipsoid((r * 1.02, 0, H * MOUTH_T), (0.02, 0.03, 0.026), segments=10, rings=6), MOUTH)
    return ec.ground(mb.to_object("Helicoplacus", roughness=0.6))


if __name__ == "__main__":
    ec.export(build, "Helicoplacus", fixed=True)

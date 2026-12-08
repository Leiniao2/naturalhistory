"""
Procedural Bolinus brandaris (purple dye murex, spiny dye-murex; Mediterranean, shell about
6-9 cm) for the map (Swim style).

A club-shaped murex: a swollen, knobbly body whorl crowned with a ring of sharp spines on the
shoulder and a second row lower down, a low pointed spire behind, and a very long, straight
siphonal canal reaching forward, itself set with a few spines. Shell yellowish-buff to grey-
brown; soft parts cream mottled with grey, the siphon raised. Lathe shell like ecphora_gardnerae.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bolinus_brandaris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BolinusBrandaris.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.80, 0.70, 0.52)
SHELL_DARK = (0.52, 0.42, 0.30)
SPINE = (0.66, 0.56, 0.40)
FOOT = (0.80, 0.74, 0.62)
FOOT_DARK = (0.50, 0.46, 0.40)
EYE = (0.03, 0.03, 0.03)

Y0, YA = -0.85, 0.40       # canal tip, spire apex
ZC = 0.24
VARICES = 7


def radius(y, a):
    if y < -0.22:                                     # long straight canal
        t = (y - Y0) / (-0.22 - Y0)
        r = 0.035 + 0.05 * t ** 3
    elif y < 0.12:                                    # swollen body whorl
        t = (y + 0.22) / 0.34
        r = 0.085 + 0.17 * math.sin(min(1.0, t * 1.1) * math.pi * 0.62)
    else:                                             # low pointed spire with steps
        t = min(1.0, (y - 0.12) / (YA - 0.12))
        r = max(0.0, 0.23 * (1 - t) ** 1.3 + 0.015 * math.sin(t * math.pi * 3) ** 2 * (1 - t))
    # knobbly varices round the body whorl
    if -0.24 < y < 0.30:
        r *= 1.0 + 0.08 * max(0.0, math.cos(a * VARICES)) ** 3
    return r


def shell():
    bm = bmesh.new()
    nseg, n = 56, 150
    tipf = bm.verts.new((0, Y0, ZC))
    tipb = bm.verts.new((0, YA, ZC))
    rings = []
    for i in range(1, n):
        y = Y0 + (YA - Y0) * i / n
        ring = []
        for k in range(nseg):
            a = k / nseg * math.tau
            r = radius(y, a)
            x, z = math.cos(a) * r, math.sin(a) * r
            if z < 0:
                z *= 0.85
            ring.append(bm.verts.new((x, y, ZC + z)))
        rings.append(ring)
    for k in range(nseg):
        j = (k + 1) % nseg
        bm.faces.new([tipf, rings[0][j], rings[0][k]])
        bm.faces.new([tipb, rings[-1][k], rings[-1][j]])
    for a, b in zip(rings, rings[1:]):
        for k in range(nseg):
            j = (k + 1) % nseg
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def shell_col(co, n):
    c = nh.lerp(SHELL, SHELL_DARK, 0.5 * max(0.0, noise.noise(Vector((co.x * 14, co.y * 22, co.z * 14)))))
    c = nh.lerp(c, SHELL_DARK, 0.18 * (0.5 + 0.5 * math.sin(co.y * 90)))
    if co.z < ZC - 0.15 and abs(co.x) < 0.07 and -0.22 < co.y < 0.08:     # aperture below
        c = (0.88, 0.62, 0.40)
    return c


def build():
    mb = nh.MeshBuilder()
    mb.add(shell(), shell_col)
    # spines: shoulder ring, lower ring, a few on the canal
    for y, n_sp, ln, skip_down in ((0.08, 7, 0.16, True), (-0.12, 7, 0.11, True), (-0.40, 3, 0.07, True)):
        for k in range(n_sp):
            a = k / n_sp * math.tau + 0.3
            if skip_down and math.sin(a) < -0.45:
                continue
            r = radius(y, a) * 0.95
            d = Vector((math.cos(a), 0.0, math.sin(a)))
            base = Vector((0, y, ZC)) + d * r
            tip = base + (d + Vector((0, 0.35, 0))).normalized() * ln
            mb.add(nh.tube([tuple(base), tuple(tip)], [0.02, 0.0], sides=6), SPINE)
    foot = lambda co, n: nh.lerp(FOOT, FOOT_DARK, 0.6 * max(0.0, noise.noise(co * 25.0)))  # noqa: E731
    mb.add(nh.ellipsoid((0, -0.05, 0.045), (0.17, 0.40, 0.05), subdivisions=3), foot)
    mb.add(nh.ellipsoid((0, -0.40, 0.07), (0.07, 0.07, 0.045), subdivisions=2), foot)
    for sx in (-1, 1):
        b = Vector((sx * 0.04, -0.44, 0.08))
        tip = b + Vector((sx * 0.07, -0.10, 0.03))
        mb.add(nh.tube([tuple(b), tuple(tip)], [0.012, 0.0], sides=6), FOOT)
        mb.add(nh.ellipsoid(tuple(b + Vector((sx * 0.015, -0.02, 0.012))), (0.011,) * 3, subdivisions=1), EYE)
    obj = mb.to_object("BolinusBrandaris", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "BolinusBrandaris", ground=(0.74, 0.70, 0.56), views=((35, 30), (-90, 8), (160, 30), (0, 85)))

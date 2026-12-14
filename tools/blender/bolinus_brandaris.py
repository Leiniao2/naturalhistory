"""
Procedural Bolinus brandaris (purple dye murex, spiny dye-murex; Mediterranean, shell about
6-9 cm) for the map (Swim style).

A club-shaped murex: a swollen body whorl with 8 axial varices, each carrying a long curved
spine at the shoulder (the crown) and a shorter one lower down, a short turreted spire with
noded keels behind, and a very long, straight, tapering siphonal canal reaching forward, set
with smaller spines. Spiral cords are real geometry. Dossier: tools/dossiers/animals/bolinus_brandaris.md. Shell yellowish-buff to grey-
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

SHELL = (0.80, 0.68, 0.50)
SHELL_DARK = (0.55, 0.43, 0.30)
SPINE = (0.84, 0.74, 0.58)
APERTURE = (0.90, 0.66, 0.44)
FOOT = (0.80, 0.74, 0.62)
FOOT_DARK = (0.50, 0.46, 0.40)
EYE = (0.03, 0.03, 0.03)

Y0, YA = -0.70, 0.40       # canal tip, spire apex
YB, YS = -0.16, 0.10       # canal base / body whorl start, shoulder (widest)
YP = 0.16                  # spire base
ZC = 0.22
TILT = 0.10                # spire end raised a little (radians), as the shell is carried
VARICES = 8
SPIRE_WHORLS = 4


def radius(y, a):
    if y < YB:                                        # long, straight, tapering canal
        t = (y - Y0) / (YB - Y0)
        r = 0.020 + 0.030 * t + 0.016 * t ** 4
    elif y < YS:                                      # club-shaped body whorl, widest at the shoulder
        t = (y - YB) / (YS - YB)
        r = 0.066 + 0.164 * math.sin(t * math.pi * 0.5) ** 1.1
    elif y < YP:                                      # sloping shoulder
        t = (y - YS) / (YP - YS)
        r = 0.23 - 0.08 * t ** 1.4
    else:                                             # turreted spire: stepped whorls, each with a keel
        t = min(1.0, (y - YP) / (YA - YP))
        base = 0.15 * (1 - t) ** 1.15
        step = (t * SPIRE_WHORLS) % 1.0
        r = max(0.0, base * (0.86 + 0.14 * math.sin(step * math.pi) ** 0.6))
    # axial varices (rib ridges that carry the spines) and spiral cords
    if YB - 0.25 < y < YA - 0.03:
        r *= 1.0 + 0.07 * max(0.0, math.cos(a * VARICES)) ** 2
    r *= 1.0 + 0.018 * math.sin(y * 140.0)
    return r


def place(x, y, z):
    """Lathe coordinates -> model: tilt the axis so the spire end rises."""
    c, s = math.cos(TILT), math.sin(TILT)
    return Vector((x, y * c - z * s, ZC + y * s + z * c))


def shell():
    bm = bmesh.new()
    nseg, n = 40, 104
    tipf = bm.verts.new(place(0, Y0, 0))
    tipb = bm.verts.new(place(0, YA, 0))
    rings = []
    for i in range(1, n):
        y = Y0 + (YA - Y0) * i / n
        ring = []
        for k in range(nseg):
            a = k / nseg * math.tau
            r = radius(y, a)
            x, z = math.cos(a) * r, math.sin(a) * r
            if z < 0:
                z *= 0.82                              # flatter underside resting on the foot
            ring.append(bm.verts.new(place(x, y, z)))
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
    c = nh.lerp(c, SHELL_DARK, 0.10 * (0.5 + 0.5 * math.sin(co.y * 140)))
    if co.z < ZC - 0.12 and abs(co.x) < 0.09 and YB < co.y < 0.06:     # aperture below
        c = APERTURE
    return c


def spine(mb, y, a, length, thick, lean=0.55, curve=0.25):
    """One hollow-looking murex spine on a varix: thick flattened base, tapering, curving toward the apex."""
    r = radius(y, a) * 0.93
    d = Vector((math.cos(a), 0.0, math.sin(a)))
    if d.z < 0:
        d = Vector((d.x, 0.0, d.z * 0.82))
    up = Vector((0, 1, 0))
    p0 = Vector((d.x * r, y, d.z * r))
    dirn = (d + up * lean).normalized()
    p1 = p0 + dirn * length * 0.5
    p2 = p0 + (d + up * (lean + curve)).normalized() * length
    pts = [tuple(place(*p)) for p in (p0 - d * 0.02, p1, p2)]
    mb.add(nh.tube(pts, [thick, thick * 0.45, 0.0], sides=7), SPINE)


def build():
    mb = nh.MeshBuilder()
    mb.add(shell(), shell_col)
    for k in range(VARICES):
        a = k / VARICES * math.tau
        if math.sin(a) < -0.5:                         # none pointing into the foot
            continue
        spine(mb, YS - 0.005, a, 0.24, 0.034, lean=0.45, curve=0.30)    # big shoulder crown
        spine(mb, -0.06, a, 0.17, 0.026, lean=0.15, curve=0.18)          # lower row
        if math.sin(a) > -0.2:
            spine(mb, YP + 0.07, a + 0.2, 0.06, 0.013, lean=0.6, curve=0.2)  # spire keel nodes
    for k in range(5):                                 # spines along the canal, two pairs + top
        a = (0.15, 0.5, 0.85, 0.0, 1.0)[k] * math.pi
        y = (-0.28, -0.28, -0.28, -0.43, -0.43)[k]
        spine(mb, y, a, 0.085, 0.014, lean=0.5, curve=0.2)
    foot = lambda co, n: nh.lerp(FOOT, FOOT_DARK, 0.6 * max(0.0, noise.noise(co * 25.0)))  # noqa: E731
    mb.add(nh.ellipsoid((0, -0.10, 0.045), (0.15, 0.34, 0.05), subdivisions=3), foot)
    mb.add(nh.ellipsoid((0, -0.40, 0.07), (0.065, 0.07, 0.042), subdivisions=2), foot)
    for sx in (-1, 1):
        b = Vector((sx * 0.04, -0.43, 0.08))
        tip = b + Vector((sx * 0.07, -0.10, 0.03))
        mb.add(nh.tube([tuple(b), tuple(tip)], [0.012, 0.0], sides=6), FOOT)
        mb.add(nh.ellipsoid(tuple(b + Vector((sx * 0.015, -0.02, 0.012))), (0.011,) * 3, subdivisions=1), EYE)
    obj = mb.to_object("BolinusBrandaris", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "BolinusBrandaris", ground=(0.74, 0.70, 0.56), views=((35, 30), (-90, 8), (160, 30), (0, 85)))

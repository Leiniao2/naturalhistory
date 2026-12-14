"""
Procedural Clypeaster aegyptiacus (Miocene to Pliocene of the Mediterranean and
Red Sea) for map colonies: a giant "sea biscuit", a thick relative of the sand
dollars.

A heavy sea urchin up to about 15 cm across with a rounded, faintly pentagonal
outline a little longer than wide. Its profile is bell-shaped: a tall conical
petaloid dome (height about half the width) rising from a broad, thick, rounded
brim, flat to concave underneath with a sunken central mouth and five food
grooves. The five long, closed petals (the rows of breathing tube feet) are
inflated ribs on the dome, edged by sunken pore zones. Covered in a felt of tiny
spines. Faces -Y, pivot on the ground. Dossier: tools/dossiers/animals/clypeaster_aegyptiacus.md

Usage:
  blender --background --python tools/blender/clypeaster_aegyptiacus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ClypeasterAegyptiacus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

TEST = (0.60, 0.45, 0.30)
PETAL = (0.70, 0.56, 0.39)
PORE = (0.34, 0.23, 0.14)
UNDER = (0.80, 0.69, 0.52)
GROOVE = (0.48, 0.35, 0.22)

RAD = 0.75
PETAL_END = 0.64          # petals close at ~64% of the radius (photos FOS 2159-1/-3)
NA = 120                  # around the test

# upper profile (u = fraction of the outline radius, z / RAD): a tall cone over a concave knee
# into a broad thick brim; apex height / width ~0.5
TOP = [(0.0, 0.93), (0.10, 0.925), (0.20, 0.90), (0.30, 0.845), (0.40, 0.755), (0.50, 0.635),
       (0.58, 0.525), (0.65, 0.435), (0.71, 0.37), (0.77, 0.32), (0.83, 0.28), (0.88, 0.245),
       (0.92, 0.21), (0.955, 0.175), (0.98, 0.14)]
# rounded thick margin and the underside (flat, rising to a sunken central mouth)
RIM = [(0.997, 0.10), (1.0, 0.065), (0.993, 0.033), (0.975, 0.012), (0.94, 0.0)]
UNDERSIDE = [(0.80, 0.0), (0.62, 0.004), (0.45, 0.012), (0.32, 0.028), (0.21, 0.052),
             (0.13, 0.078), (0.08, 0.10), (0.06, 0.16)]
MOUTH_TOP = 0.19          # the pit's floor (z / RAD)


def outline(a):
    # near-round, faintly pentagonal (corners at the petal tips, one petal forward, -Y),
    # a little longer than wide and broadest in front
    y = math.sin(a)
    return RAD * (1.0 + 0.03 * math.cos(5 * (a + math.pi / 2))) * (1.0 + 0.05 * y * y - 0.025 * y)


def petal_field(u, a):
    """(raised, pore) for a point of the dome: raised in 0..1 over the inflated petals,
    pore in 0..1 on the sunken pore zones at their edges."""
    if u >= PETAL_END + 0.02 or u < 0.02:
        return 0.0, 0.0
    s = min(1.0, u / PETAL_END)
    width = 0.37 * math.sin(math.pi * s) ** 0.45 + 0.05       # half-angle of a petal
    best, pore = 0.0, 0.0
    for k in range(5):
        pa = -math.pi / 2 + k * math.tau / 5
        d = abs(math.atan2(math.sin(a - pa), math.cos(a - pa)))
        if d > width * 1.25:
            continue
        t = d / width
        along = math.sin(math.pi * s) ** 0.35
        best = max(best, max(0.0, 1.0 - t * t) * along)
        pore = max(pore, (1.0 - nh.smoothstep(0.0, 0.22, abs(t - 0.92))) * along * nh.smoothstep(0.04, 0.22, u))
    return best, pore


def test():
    bm = bmesh.new()
    rings = []

    def ring(u, zf, relief):
        out = []
        for j in range(NA):
            a = j / NA * math.tau
            r = outline(a) * u
            z = zf * RAD
            if relief:
                raised, pore = petal_field(u, a)
                z += RAD * (0.05 * raised - 0.025 * pore)
            out.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        return out

    apex = bm.verts.new((0, 0, TOP[0][1] * RAD))
    # resample the dome finer where the petals are
    prof = []
    for (u0, z0), (u1, z1) in zip(TOP, TOP[1:]):
        n = 3 if u1 <= PETAL_END + 0.05 else 1
        for i in range(n):
            t = i / n
            prof.append((u0 + (u1 - u0) * t, z0 + (z1 - z0) * t))
    prof.append(TOP[-1])
    for u, z in prof[1:]:
        rings.append(ring(u, z, True))
    for u, z in RIM:
        rings.append(ring(u, z, False))
    # underside with five shallow food grooves running to the mouth
    for u, z in UNDERSIDE:
        out = []
        for j in range(NA):
            a = j / NA * math.tau
            r = outline(a) * u
            g = math.cos(5 * (a + math.pi / 2))
            zz = z * RAD + RAD * 0.018 * nh.smoothstep(0.96, 1.0, g) * (1.0 - nh.smoothstep(0.75, 0.95, u))
            out.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, zz)))
        rings.append(out)
    mouth = bm.verts.new((0, 0, MOUTH_TOP * RAD))
    for j in range(NA):
        k = (j + 1) % NA
        bm.faces.new([apex, rings[0][j], rings[0][k]])
        bm.faces.new([mouth, rings[-1][k], rings[-1][j]])
    for ra, rb in zip(rings, rings[1:]):
        for j in range(NA):
            k = (j + 1) % NA
            bm.faces.new([ra[j], rb[j], rb[k], ra[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def colour(co, n):
    a = math.atan2(co.y, co.x)
    u = Vector((co.x, co.y, 0)).length / outline(a)
    felt = 0.10 * max(0.0, noise.noise(co * 60))
    if co.z < 0.03 * RAD or (n.z < -0.2 and u < 0.97):
        if u < 0.09:
            return PORE                                            # the sunken mouth
        g = math.cos(5 * (a + math.pi / 2))
        c = nh.lerp(UNDER, GROOVE, 0.8 * nh.smoothstep(0.95, 0.995, g) * (1.0 - nh.smoothstep(0.75, 0.95, u)))
        return nh.lerp(c, (1.0, 0.95, 0.85), felt)
    raised, pore = petal_field(u, a)
    c = nh.lerp(TEST, PETAL, nh.smoothstep(0.05, 0.4, raised))
    c = nh.lerp(c, PORE, 0.85 * nh.smoothstep(0.35, 0.8, pore))
    # a slightly darker brim edge
    c = nh.lerp(c, GROOVE, 0.25 * nh.smoothstep(0.9, 1.0, u))
    return nh.lerp(c, (1.0, 0.95, 0.85), felt)


def build():
    mb = nh.MeshBuilder()
    mb.add(test(), colour)
    obj = mb.to_object("ClypeasterAegyptiacus", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ClypeasterAegyptiacus", ground=(0.74, 0.70, 0.56), views=((35, 35), (-90, 8), (0, 80)))

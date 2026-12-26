"""
Procedural low-poly Didinium nasutum, a barrel-shaped ciliate that is the classic specialist
predator of Paramecium.

A squat barrel body girdled by two raised rings of stout cilia (one near the front, one at mid-
body), with a blunt conical proboscis projecting from the front, its tip the cytostome (mouth)
ringed by a darker lip of toxicysts (the sting-like organelles it fires into prey before engulfing
it, often whole and far larger than itself). A pale, faintly granular cytoplasm with a kidney-
shaped macronucleus showing through near the rear, and one round contractile vacuole. Translucent
cream with a rosy proboscis tip. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/didinium_nasutum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Didinium.fbx
About 1.0 unit long (proboscis tip to rear), ~0.62 wide. Faces -Y (proboscis first). Pivot at the
centre of the bounds (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 9
LENGTH = 0.66          # half-length of the barrel (Y), excluding the proboscis
RADIUS = 0.31
PROBOSCIS_LEN = 0.20
CILIA_RING_1 = -0.78   # t (along barrel, -1 front to +1 rear) of the front ciliary ring
CILIA_RING_2 = 0.05    # t of the mid-body ciliary ring
CILIA_PER_RING = 46
CILIA_LEN = 0.075

BODY = (0.86, 0.90, 0.80)
BODY_REAR = (0.78, 0.83, 0.70)
GRANULE = (0.70, 0.76, 0.60)
PROBOSCIS = (0.92, 0.78, 0.74)
MOUTH = (0.55, 0.22, 0.22)
NUCLEUS = (0.58, 0.52, 0.34)
VACUOLE = (0.64, 0.86, 0.94)
CILIA = (0.90, 0.93, 0.84)


def profile(t):
    """Barrel: rounded shoulders front and rear, bulging gently in the middle."""
    t = max(-1.0, min(1.0, t))
    round_end = (1.0 - abs(t) ** 2.6) ** (1 / 2.6)
    return round_end * (1.0 + 0.05 * (1.0 - t * t))


def axis(t):
    return Vector((0.0, t * LENGTH, 0.0))


def surface(t, phi):
    r = profile(t) * RADIUS
    p = axis(t) + Vector((math.cos(phi) * r, 0, 0)) + Vector((0, 0, math.sin(phi) * r))
    n = Vector((math.cos(phi), 0, math.sin(phi))).normalized()
    return p, n


def make_body():
    bm = bmesh.new()
    rings_n, sides = 36, 28
    rings = []
    for i in range(rings_n + 1):
        t = -1.0 + 2.0 * i / rings_n
        if i == 0 or i == rings_n:
            rings.append([bm.verts.new(axis(t))])
            continue
        ring = []
        for k in range(sides):
            phi = k / sides * math.tau
            p, _n = surface(t, phi)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            if len(a) == 1:
                bm.faces.new([a[0], b[j], b[k]])
            elif len(b) == 1:
                bm.faces.new([a[k], a[j], b[0]])
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        t = co.y / LENGTH
        c = nh.lerp(BODY, BODY_REAR, nh.smoothstep(0.1, 0.9, t))
        g = noise.noise(co * 14.0)
        c = tuple(k * (1.0 + 0.04 * g) for k in c)
        return nh.lerp(c, GRANULE, max(0.0, nh.smoothstep(0.3, 0.9, g)) * 0.35)

    return bm, color


def make_proboscis():
    tip = axis(-1.0) + Vector((0, -PROBOSCIS_LEN, 0))
    mid = axis(-1.0) + Vector((0, -PROBOSCIS_LEN * 0.55, 0))
    base = axis(-1.0) + Vector((0, -0.02, 0))

    def col(co, n):
        return nh.lerp(PROBOSCIS, MOUTH, nh.smoothstep(mid.y, tip.y, co.y))

    bm = nh.tube([base, mid, tip], [RADIUS * 0.62, RADIUS * 0.34, RADIUS * 0.10], sides=16)
    return bm, col


def make_cilia_ring(rng, t, count, length):
    """A raised beaded collar at t, with a cilium (thin tapered tube) standing on each bead."""
    bm = bmesh.new()
    col_fn_parts = []
    for i in range(count):
        phi = i / count * math.tau + rng.uniform(-0.03, 0.03)
        p, n = surface(t, phi)
        bead_r = 0.016
        bead = nh.ellipsoid(tuple(p + n * bead_r * 0.4), (bead_r, bead_r, bead_r), subdivisions=1)
        for v in bead.verts:
            bm.verts.new(v.co)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
        bead.free()
        tip = p + n * (length + bead_r)
        mid = p + n * (length * 0.5 + bead_r)
        cil = nh.tube([p + n * bead_r, mid, tip], [0.010, 0.007, 0.0], sides=5)
        for f in list(cil.faces):
            verts = [bm.verts.new(v.co) for v in f.verts]
            bm.faces.new(verts)
        cil.free()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, (lambda co, n: CILIA)


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())
    mb.add(*make_proboscis())

    # macronucleus, kidney-shaped, near the rear
    np_, nn = surface(0.55, math.radians(200))
    mb.add(nh.ellipsoid(tuple(np_ - nn * 0.07), (0.11, 0.16, 0.085), subdivisions=2), NUCLEUS)

    # one contractile vacuole, dorsal, mid-body
    vp, vn = surface(0.1, math.radians(90))
    mb.add(nh.ellipsoid(tuple(vp - vn * 0.03), (0.045, 0.045, 0.03), subdivisions=1), VACUOLE)

    mb.add(*make_cilia_ring(rng, CILIA_RING_1, CILIA_PER_RING, CILIA_LEN))
    mb.add(*make_cilia_ring(rng, CILIA_RING_2, CILIA_PER_RING, CILIA_LEN))

    # a light fuzz of short body cilia between the rings
    for i in range(140):
        t = rng.uniform(-0.95, 0.95)
        phi = rng.uniform(0, math.tau)
        p, n = surface(t, phi)
        tip = p + n * CILIA_LEN * 0.45
        mb.add(nh.tube([p, tip], [0.006, 0.0], sides=4), CILIA)

    obj = mb.to_object("Didinium", roughness=0.35)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "Didinium", views=((35, 35), (0, 85), (-90, 10)))

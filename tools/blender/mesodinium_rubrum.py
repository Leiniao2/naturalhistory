"""
Procedural low-poly Mesodinium rubrum, the red-tide ciliate: it steals whole chloroplasts (and
even nuclei) from cryptophyte algae it eats and keeps them running for days, photosynthesising
with stolen plastids and forming the crimson "red tides" of Mesodinium blooms.

A squat, top-shaped (bell) body, flattened at the oral end, narrowing below to a blunt base ringed
by a crown of long, stiff, rope-like compound cilia ("legs") it uses to jump in sudden hops, and a
shorter fringe of oral cilia round the wide top. Inside, the body is packed with the many small
round stolen plastids that give it its deep crimson-pink colour, denser toward the surface.
Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/mesodinium_rubrum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mesodinium.fbx
About 0.62 units tall (oral end to the base of the jumping cilia), ~0.7 across. Faces -Y with the
oral end up (+Z); shown mostly front-on. Pivot at the centre of the bounds (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 27
HALF_H = 0.24
RADIUS = 0.34
JUMP_CILIA_COUNT = 20
JUMP_CILIA_LEN = 0.30
ORAL_CILIA_COUNT = 40
ORAL_CILIA_LEN = 0.05

BODY = (0.82, 0.30, 0.34)
BODY_DEEP = (0.62, 0.16, 0.22)
PLASTID = (0.92, 0.42, 0.40)
PLASTID_DEEP = (0.70, 0.22, 0.26)
ORAL = (0.90, 0.72, 0.68)
JUMP = (0.80, 0.66, 0.56)


def profile(z):
    """z: -1 (base) .. +1 (oral, flat top). Rounded top-shape, flattened at the top."""
    z = max(-1.0, min(1.0, z))
    if z > 0.6:
        return math.sqrt(max(0.0, 1.0 - ((z - 0.6) / 0.4) ** 2)) * 0.97 + 0.03
    return (1.0 - (abs(z + 0.15) / 1.15) ** 2.0) ** 0.5


def axis(z):
    return Vector((0, 0, z * HALF_H))


def surface(z, phi):
    r = profile(z) * RADIUS
    p = axis(z) + Vector((math.cos(phi) * r, math.sin(phi) * r, 0))
    n = Vector((math.cos(phi), math.sin(phi), 0)).normalized()
    return p, n


def make_body():
    bm = bmesh.new()
    rings_n, sides = 28, 28
    rings = []
    for i in range(rings_n + 1):
        z = -1.0 + 2.0 * i / rings_n
        if i == 0:
            rings.append([bm.verts.new(axis(z))])
            continue
        ring = []
        for k in range(sides):
            phi = k / sides * math.tau
            p, _n = surface(z, phi)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    top = [bm.verts.new(axis(1.0))]
    rings.append(top)
    for a, b in zip(rings, rings[1:]):
        for k in range(len(a) if len(a) > 1 else len(b)):
            if len(a) == 1:
                j = (k + 1) % len(b)
                bm.faces.new([a[0], b[k], b[j]])
            elif len(b) == 1:
                j = (k + 1) % len(a)
                bm.faces.new([a[j], a[k], b[0]])
            else:
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        g = noise.cell(co * 7.0)
        c = nh.lerp(PLASTID, PLASTID_DEEP, min(1.0, g * 1.3))
        c = nh.lerp(BODY_DEEP, c, 0.75)
        z = co.z / HALF_H
        return nh.lerp(c, ORAL, max(0.0, nh.smoothstep(0.75, 1.0, z)) * 0.4)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())

    # crown of long rope-like jumping cilia from the base, splayed outward and down
    for i in range(JUMP_CILIA_COUNT):
        phi = i / JUMP_CILIA_COUNT * math.tau + rng.uniform(-0.05, 0.05)
        p, n = surface(-0.92, phi)
        out = (n * 0.6 + Vector((0, 0, -1)) * 0.7).normalized()
        mid = p + out * JUMP_CILIA_LEN * 0.5
        tip = p + out * JUMP_CILIA_LEN
        mb.add(nh.tube([p, mid, tip], [0.018, 0.012, 0.0], sides=5), JUMP)

    # shorter fringe of oral cilia round the flat top rim
    for i in range(ORAL_CILIA_COUNT):
        phi = i / ORAL_CILIA_COUNT * math.tau
        p, n = surface(0.9, phi)
        tip = p + n * ORAL_CILIA_LEN * 0.6 + Vector((0, 0, ORAL_CILIA_LEN))
        mb.add(nh.tube([p, tip], [0.009, 0.0], sides=4), ORAL)

    obj = mb.to_object("Mesodinium", roughness=0.35)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "Mesodinium", views=((35, 25), (0, 2), (-90, 10)))

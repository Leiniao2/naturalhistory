"""
Procedural low-poly Stentor coeruleus, the blue trumpet animalcule: one of the largest known
ciliates, famous for its extreme powers of regeneration (a cut piece regrows a whole, normal cell).

A trumpet-shaped cell: a narrow, tapering foot (a temporary holdfast) widening steadily into a
broad, flaring oral disc rimmed by a dense spiral band of fused cilia (the adoral membranelle
band) that sweeps food and water into the cytostome notched into the rim. The body itself carries
fine longitudinal ciliary rows, striped blue-green (stentorin pigment) and pale cream in alternation,
and a beaded, moniliform macronucleus -- a chain of several beads -- shows through along its length.
Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/stentor_coeruleus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Stentor.fbx
About 1.5 units long (foot to oral rim), oral disc ~1.1 across. Faces -Y (oral disc first, the
wide end). Pivot at the centre of the bounds (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 13
LENGTH = 0.78          # half extent so total trumpet length ~1.5 after offsetting
FOOT_R = 0.045
BELL_R = 0.52
STRIPES = 16
MEMBRANELLE_COUNT = 56
MEMBRANELLE_LEN = 0.075

STRIPE_A = (0.40, 0.56, 0.62)    # blue-green pigmented stripe
STRIPE_B = (0.86, 0.90, 0.80)    # pale cream stripe
RIM = (0.34, 0.48, 0.56)
MOUTH = (0.42, 0.20, 0.22)
NUCLEUS = (0.70, 0.58, 0.30)
MEMBRANELLE = (0.30, 0.44, 0.52)
FOOT = (0.72, 0.78, 0.66)


def profile(t):
    """t: -1 (foot) .. +1 (oral rim). Narrow foot flaring smoothly into a broad bell."""
    t = max(-1.0, min(1.0, t))
    u = (t + 1.0) * 0.5
    k = u ** 1.7  # slow start, fast flare near the rim
    return FOOT_R / BELL_R * (1.0 - k) + k


def axis(t):
    return Vector((0.0, -t * LENGTH, 0.0))


MOUTH_PHI = math.radians(40)  # where the cytostome notch sits on the rim


def surface(t, phi):
    r = profile(t) * BELL_R
    # a shallow notch cut into the rim near the oral end, widening toward it
    if t > 0.75:
        d = math.atan2(math.sin(phi - MOUTH_PHI), math.cos(phi - MOUTH_PHI))
        notch = math.exp(-(d / 0.5) ** 2) * nh.smoothstep(0.75, 1.0, t)
        r *= 1.0 - 0.22 * notch
    p = axis(t) + Vector((math.cos(phi) * r, 0, math.sin(phi) * r))
    n = Vector((math.cos(phi), 0, math.sin(phi))).normalized()
    return p, n


def make_body():
    bm = bmesh.new()
    rings_n, sides = 40, 40
    rings = []
    for i in range(rings_n + 1):
        t = -1.0 + 2.0 * i / rings_n
        if i == 0:
            rings.append([bm.verts.new(axis(t) - Vector((0, 0.03, 0)))])  # tiny rounded foot tip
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
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        phi = math.atan2(co.z, co.x)
        s = (math.sin(phi * STRIPES) + 1.0) * 0.5
        c = nh.lerp(STRIPE_B, STRIPE_A, nh.smoothstep(0.42, 0.58, s))
        t = -co.y / LENGTH
        c = nh.lerp(c, RIM, max(0.0, nh.smoothstep(0.85, 1.0, t)) * 0.6)
        g = noise.noise(co * 9.0)
        return tuple(k * (1.0 + 0.03 * g) for k in c)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())

    # the foot: a short tapering stalk below the narrow end
    foot_base = axis(-1.0)
    foot_tip = foot_base + Vector((0, -0.07, 0))
    mb.add(nh.tube([foot_base, foot_tip], [FOOT_R, FOOT_R * 0.5], sides=10), FOOT)

    # the cytostome, a dark pocket in the rim notch
    mp, mn = surface(0.97, MOUTH_PHI)
    mb.add(nh.ellipsoid(tuple(mp - mn * 0.02), (0.05, 0.03, 0.05), subdivisions=1), MOUTH)

    # beaded moniliform macronucleus: a curved chain of beads along the body, showing through
    beads = 6
    for i in range(beads):
        u = i / (beads - 1)
        t = -0.55 + 1.15 * u
        phi = math.radians(170) + 0.3 * math.sin(u * math.pi)
        p, n = surface(t, phi)
        r = 0.055 - 0.012 * abs(u - 0.5)
        mb.add(nh.ellipsoid(tuple(p - n * r * 0.6), (r, r, r * 0.85), subdivisions=1), NUCLEUS)

    # the adoral membranelle band: a dense spiral fringe of fused cilia just inside the oral rim
    for i in range(MEMBRANELLE_COUNT):
        phi = i / MEMBRANELLE_COUNT * math.tau
        d = math.atan2(math.sin(phi - MOUTH_PHI), math.cos(phi - MOUTH_PHI))
        if abs(d) < 0.45:
            continue  # gap at the cytostome notch
        p, n = surface(0.985, phi)
        tip = p + n * MEMBRANELLE_LEN * 0.3 + Vector((0, MEMBRANELLE_LEN, 0))
        mb.add(nh.tube([p, p + Vector((0, MEMBRANELLE_LEN * 0.4, 0)), tip], [0.012, 0.009, 0.0], sides=4),
               MEMBRANELLE)

    # a light fuzz of short somatic cilia over the body
    for _ in range(170):
        t = rng.uniform(-0.9, 0.78)
        phi = rng.uniform(0, math.tau)
        p, n = surface(t, phi)
        tip = p + n * 0.03
        mb.add(nh.tube([p, tip], [0.004, 0.0], sides=4), STRIPE_B)

    obj = mb.to_object("Stentor", roughness=0.35)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "Stentor", views=((35, 25), (0, 85), (-90, 10)))

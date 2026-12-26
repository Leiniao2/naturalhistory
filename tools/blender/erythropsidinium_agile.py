"""
Procedural low-poly Erythropsidinium agile, a warnowiid dinoflagellate: one of the strangest
single cells known, carrying a true lensed "eye" (the ocelloid) and a muscle-like piston that
shoots a long tentacle out in a flash to harpoon prey or recoil away from danger.

A small ovoid cell girdled by a transverse groove (the cingulum, ringed by a short fringe of
transverse-flagellum cilia) with a trailing longitudinal flagellum from the groove's lower lip.
Crowded into the front half sits the ocelloid: a dark pigment-cup "retina" cradling a pale,
glassy lens, the whole thing looking disconcertingly like a small eyeball. Beside it the piston,
a slender rod tipped with a small bulb, is shown half-extended forward, ready to telescope out
several body-lengths in an instant. Deep red-brown body (the "erythro-" in its name), paler toward
the rear. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/erythropsidinium_agile.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Erythropsidinium.fbx
Body ~0.7 long, piston extends ~0.9 further. Faces -Y (piston/eye side forward). Pivot at the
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

SEED = 41
LENGTH = 0.36          # half-length
RADIUS = 0.22
GIRDLE_T = 0.05        # t of the cingulum groove (-1 front .. +1 rear)
PISTON_LEN = 0.85

BODY_FRONT = (0.56, 0.20, 0.16)
BODY_REAR = (0.68, 0.34, 0.24)
GIRDLE = (0.40, 0.12, 0.10)
FLAG = (0.80, 0.56, 0.44)
OCELLOID_CUP = (0.18, 0.08, 0.10)
LENS = (0.82, 0.90, 0.92)
PUPIL = (0.04, 0.03, 0.04)
PISTON = (0.70, 0.40, 0.30)
PISTON_TIP = (0.85, 0.60, 0.46)


def profile(t):
    t = max(-1.0, min(1.0, t))
    front = (1.0 - min(1.0, -t if t < 0 else 0) ** 2.4) ** (1 / 2.4)
    rear = (1.0 - min(1.0, t if t > 0 else 0) ** 2.0) ** 0.5
    girdle_pinch = 1.0 - 0.1 * math.exp(-((t - GIRDLE_T) / 0.08) ** 2)
    return front * rear * girdle_pinch if t != 0 else front * rear


def axis(t):
    return Vector((0, -t * LENGTH, 0))


def surface(t, phi):
    r = profile(t) * RADIUS
    p = axis(t) + Vector((math.cos(phi) * r, 0, math.sin(phi) * r))
    n = Vector((math.cos(phi), 0, math.sin(phi))).normalized()
    return p, n


def make_body():
    bm = bmesh.new()
    rings_n, sides = 32, 28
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
        t = -co.y / LENGTH
        c = nh.lerp(BODY_FRONT, BODY_REAR, nh.smoothstep(-0.2, 0.8, t))
        girdle = math.exp(-((t - GIRDLE_T) / 0.05) ** 2)
        c = nh.lerp(c, GIRDLE, girdle * 0.85)
        return tuple(k * (1.0 + 0.03 * noise.noise(co * 14.0)) for k in c)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())

    # transverse flagellum fringe round the girdle groove
    for i in range(34):
        phi = i / 34 * math.tau
        p, n = surface(GIRDLE_T, phi)
        tip = p + n * 0.03
        mb.add(nh.tube([p, tip], [0.006, 0.0], sides=4), FLAG)

    # trailing longitudinal flagellum from the groove's lower lip
    base, bn = surface(GIRDLE_T + 0.04, math.radians(250))
    base = base - bn * 0.01
    pts = [base]
    n = 18
    for k in range(1, n + 1):
        u = k / n
        y = base.y + 0.55 * u
        x = base.x + 0.05 * math.sin(u * math.tau * 0.8)
        z = base.z - 0.02 * u
        pts.append(Vector((x, y, z)))
    mb.add(nh.tube(pts, [0.014 * (1.0 - 0.6 * k / n) for k in range(n + 1)], sides=5), FLAG)

    # the ocelloid: a dark pigment cup with a pale glassy lens and dark pupil, set in the front half
    op, on = surface(-0.5, math.radians(55))
    mb.add(nh.ellipsoid(tuple(op - on * 0.045), (0.085, 0.075, 0.075), subdivisions=2), OCELLOID_CUP)
    lens_c = op - on * 0.01
    mb.add(nh.ellipsoid(tuple(lens_c), (0.052, 0.052, 0.04), subdivisions=2), LENS)
    mb.add(nh.ellipsoid(tuple(lens_c + on * 0.012), (0.022, 0.022, 0.018), subdivisions=1), PUPIL)

    # the piston: shown half-extended, forward from near the ocelloid
    pp, pn = surface(-0.85, math.radians(55))
    p0 = pp - pn * 0.01
    p1 = p0 + Vector((0.02, -PISTON_LEN * 0.4, 0.03))
    p2 = p0 + Vector((0.01, -PISTON_LEN * 0.75, 0.02))
    tip = p0 + Vector((0.0, -PISTON_LEN, 0.0))
    mb.add(nh.tube([p0, p1, p2, tip], [0.045, 0.032, 0.020, 0.012], sides=10), PISTON)
    mb.add(nh.ellipsoid(tuple(tip), (0.022, 0.022, 0.022), subdivisions=1), PISTON_TIP)

    obj = mb.to_object("Erythropsidinium", roughness=0.3)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "Erythropsidinium", views=((35, 25), (-150, 15), (-90, 10)))

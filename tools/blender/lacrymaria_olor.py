"""
Procedural low-poly Lacrymaria olor, the "swan" ciliate: a tiny teardrop-shaped cell with an
extraordinarily long, extensible "neck" it coils away and shoots out, in seconds, to many times
its own body length to snatch other protists.

A small teardrop body (the bulk of the cell, full of food vacuoles) tapers into a slender, flexible
neck that winds out in a loose coil and ends in a small bulb-like head ringed with a dense tuft of
grasping cilia round its mouth. Body a warm olive-cream, the neck paler and more translucent, the
head's cilia tuft bright. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/lacrymaria_olor.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Lacrymaria.fbx
About 1.9 units from the body's rear to the head (neck loosely coiled), body ~0.5 wide. Faces -Y
(head end, loosely). Pivot at the centre of the bounds (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 21
BODY_LEN = 0.30
BODY_RAD = 0.24
NECK_LEN = 1.35
NECK_TURNS = 1.15        # loose coils the neck makes on its way out
NECK_SPREAD = 0.30       # radius of the loose coil
HEAD_RAD = 0.045
CILIA_COUNT = 30
BODY_CILIA = 90

BODY = (0.80, 0.76, 0.46)
BODY_DARK = (0.66, 0.60, 0.34)
FOOD = [(0.58, 0.46, 0.22), (0.50, 0.54, 0.26), (0.62, 0.40, 0.26)]
NECK = (0.88, 0.90, 0.78)
HEAD = (0.84, 0.82, 0.58)
MOUTH = (0.48, 0.20, 0.18)
CILIA = (0.95, 0.92, 0.70)
CILIA_HEAD = (0.98, 0.90, 0.55)


def body_profile(t):
    """t: -1 (rear, round) .. +1 (front, tapers into the neck)."""
    t = max(-1.0, min(1.0, t))
    if t < 0.3:
        return (1.0 - (abs(t - 0.3) / 1.3) ** 2.2) ** 0.5
    return max(0.05, 1.0 - ((t - 0.3) / 0.7) ** 1.4)


def make_body():
    bm = bmesh.new()
    rings_n, sides = 28, 22
    rings = []
    for i in range(rings_n + 1):
        t = -1.0 + 2.0 * i / rings_n
        y = -t * BODY_LEN
        r = body_profile(t) * BODY_RAD
        if r < 0.004:
            rings.append([bm.verts.new(Vector((0, y, 0)))])
            continue
        ring = []
        for k in range(sides):
            phi = k / sides * math.tau
            ring.append(bm.verts.new(Vector((math.cos(phi) * r, y, math.sin(phi) * r))))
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
        c = nh.lerp(BODY_DARK, BODY, nh.smoothstep(-0.9, 0.5, co.y / BODY_LEN))
        return tuple(k * (1.0 + 0.04 * noise.noise(co * 10.0)) for k in c)

    return bm, color


def neck_path():
    """Points along the coiled neck, from the body's front to the head."""
    start = Vector((0, -BODY_LEN * 0.95, 0))
    n = 48
    pts = [start]
    for i in range(1, n + 1):
        u = i / n
        a = u * NECK_TURNS * math.tau
        spread = NECK_SPREAD * math.sin(u * math.pi * 0.85) * (0.4 + 0.6 * u)
        x = math.cos(a) * spread
        z = math.sin(a) * spread * 0.6
        y = start.y - NECK_LEN * u
        pts.append(Vector((x, y, z)))
    return pts


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*make_body())

    # food vacuoles scattered through the body
    for _ in range(7):
        t = rng.uniform(-0.8, 0.4)
        phi = rng.uniform(0, math.tau)
        r = body_profile(t) * BODY_RAD * 0.55
        y = -t * BODY_LEN
        p = Vector((math.cos(phi) * r, y, math.sin(phi) * r))
        rad = rng.uniform(0.03, 0.05)
        mb.add(nh.ellipsoid(tuple(p), (rad, rad, rad), subdivisions=1), rng.choice(FOOD))

    # a light fuzz of cilia over the body
    for _ in range(BODY_CILIA):
        t = rng.uniform(-0.95, 0.55)
        phi = rng.uniform(0, math.tau)
        r = body_profile(t) * BODY_RAD
        y = -t * BODY_LEN
        n = Vector((math.cos(phi), 0, math.sin(phi)))
        p = Vector((n.x * r, y, n.z * r))
        tip = p + n * 0.035
        mb.add(nh.tube([p, tip], [0.005, 0.0], sides=4), CILIA)

    # the long coiled neck, tapering gently, ending in the small head
    pts = neck_path()
    radii = [BODY_RAD * 0.42 * (1.0 - 0.75 * (i / (len(pts) - 1)) ** 0.7) + HEAD_RAD * 0.6
             for i in range(len(pts))]
    radii[-1] = HEAD_RAD
    mb.add(nh.tube(pts, radii, sides=10), NECK)

    head = pts[-1]
    prev = pts[-2]
    fwd = (head - prev).normalized()
    mb.add(nh.ellipsoid(tuple(head + fwd * HEAD_RAD * 0.3), (HEAD_RAD, HEAD_RAD, HEAD_RAD), subdivisions=2), HEAD)
    mb.add(nh.ellipsoid(tuple(head + fwd * HEAD_RAD * 0.9), (HEAD_RAD * 0.45, HEAD_RAD * 0.45, HEAD_RAD * 0.45),
                        subdivisions=1), MOUTH)

    # dense grasping cilia tuft round the head's mouth
    side0 = Vector((1, 0, 0)) if abs(fwd.z) < 0.9 else Vector((0, 0, 1))
    side = (side0 - fwd * side0.dot(fwd)).normalized()
    up = fwd.cross(side)
    for i in range(CILIA_COUNT):
        a = i / CILIA_COUNT * math.tau
        out = (side * math.cos(a) + up * math.sin(a))
        base = head + out * HEAD_RAD * 0.9 + fwd * HEAD_RAD * 0.5
        tip = base + out * 0.05 + fwd * 0.09
        mb.add(nh.tube([base, tip], [0.007, 0.0], sides=4), CILIA_HEAD)

    obj = mb.to_object("Lacrymaria", roughness=0.35)
    vs = obj.data.vertices
    mid = Vector([(max(v.co[i] for v in vs) + min(v.co[i] for v in vs)) / 2 for i in range(3)])
    for v in vs:
        v.co -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "Lacrymaria", views=((35, 35), (0, 85), (-90, 10)))

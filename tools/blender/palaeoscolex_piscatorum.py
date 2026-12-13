"""
Procedural Palaeoscolex piscatorum (Tremadocian, Early Ordovician palaeoscolecid worm, Shineton Shales of Shropshire, England) for map
colonies (Swim style, like the other sea-floor worms).

A slender, cylindrical worm several centimetres long, a cousin of the priapulid worms:
its body is divided into many fine rings (annuli), each studded with rows of tiny
phosphatic plates and bumps, giving it a beaded, armoured skin. At the front an eversible
proboscis (introvert) ringed with small hooks could be shot out to grip the mud or
seize prey as it burrowed through the sea floor. Shown in a loose S-curve with the
proboscis out. Dull pinkish-brown, paler plates. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/palaeoscolex_piscatorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeoscolexPiscatorum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "PalaeoscolexPiscatorum"
BODY = (0.66, 0.46, 0.40)
RING = (0.42, 0.28, 0.24)
PLATE = (0.88, 0.76, 0.62)
PROBO = (0.80, 0.56, 0.46)
HOOK = (0.30, 0.20, 0.14)


def path(t):
    """Centre line, t 0 (front) .. 1 (back)."""
    y = -0.85 + 1.7 * t
    x = 0.16 * math.sin(t * math.tau * 1.1 + 0.4)
    z = 0.02 * math.sin(t * math.tau * 2.0)
    return Vector((x, y, z))


N_ANN = 110      # annuli along the trunk (fine rings, each with a row of plates)
R0 = 0.046       # trunk radius: length:width ~19:1 (slender worm, Whittard 1953 / relatives)


def body_col(co, n):
    t = (co.y + 0.85) / 1.7
    ann = 0.5 + 0.5 * math.cos(t * N_ANN * math.tau)
    c = nh.lerp(BODY, RING, 0.75 * nh.smoothstep(0.75, 1.0, ann))
    # rows of tiny plates: dots on the annuli
    dot = 0.5 + 0.5 * math.cos(math.atan2(n.z, n.x) * 10)
    c = nh.lerp(c, PLATE, 0.7 * nh.smoothstep(0.85, 1.0, dot) * (1 - nh.smoothstep(0.3, 0.6, ann)))
    return c


def build():
    mb = nh.MeshBuilder()
    n = N_ANN * 3
    pts = [path(i / n) for i in range(n + 1)]
    radii = []
    for i in range(n + 1):
        t = i / n
        r = R0 * (0.85 + 0.15 * math.sin(t * math.pi)) * (1 - nh.smoothstep(0.92, 1.0, t) * 0.45)
        # each annulus a low swollen ring, separated by narrow grooves
        r *= 0.93 + 0.07 * math.cos(t * N_ANN * math.tau) ** 2
        radii.append(r)
    radii[-1] = R0 * 0.35
    mb.add(nh.tube(pts, radii, sides=12), body_col)
    # small paired hooks at the hind end (as in other palaeoscolecids)
    pe, de = pts[-1], (pts[-1] - pts[-2]).normalized()
    se = de.cross(Vector((0, 0, 1))).normalized()
    for sx in (-1, 1):
        b = pe - de * 0.01 + se * sx * R0 * 0.3
        mb.add(nh.tube([b, b + de * 0.035 + se * sx * 0.02], [0.006, 0.0], sides=4), HOOK, smooth=False)
    # everted proboscis in front, with rings of small hooks
    p0 = pts[0]
    d = (pts[0] - pts[1]).normalized()
    probo = [p0, p0 + d * 0.05, p0 + d * 0.10, p0 + d * 0.14]
    mb.add(nh.tube(probo, [R0 * 0.95, R0 * 0.9, R0 * 0.78, R0 * 0.5], sides=14), PROBO)
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    for ring in range(3):
        c = p0 + d * (0.03 + 0.04 * ring)
        r = R0 * (0.92 - 0.12 * ring)
        for k in range(10):
            a = k / 10 * math.tau + ring * 0.3
            o = side * math.cos(a) + up * math.sin(a)
            b = c + o * r
            mb.add(nh.tube([b, b + o * 0.016 - d * 0.016], [0.005, 0.0], sides=3), HOOK, smooth=False)
    # mouth
    mb.add(nh.ellipsoid(tuple(p0 + d * 0.14), (0.016, 0.016, 0.016), 1), HOOK)
    return kit.finish_swim(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.SWIM_VIEWS)

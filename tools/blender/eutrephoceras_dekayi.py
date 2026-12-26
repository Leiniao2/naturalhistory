"""
Procedural Eutrephoceras dekayi (Late Cretaceous-Paleogene nautilid that crossed the K-Pg
extinction while every ammonite died out) for map colonies (Swim style, swims backward). A
smooth, globular, very tightly coiled shell about 15 cm across, rounder and more inflated
than its living relative Nautilus and almost entirely without surface pattern. A plain
fleshy hood, simple dark eyes and a ring of short tentacles surround the mouth. Coil
upright, aperture at the bottom front; faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/eutrephoceras_dekayi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EutrephocerasDekayi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "EutrephocerasDekayi"
SHELL = (0.90, 0.85, 0.74)
SHADE = (0.72, 0.64, 0.52)
UMB = (0.40, 0.35, 0.28)
FLESH = (0.76, 0.60, 0.50)
FLESH_LIGHT = (0.88, 0.72, 0.60)
TENT = (0.84, 0.70, 0.60)
EYE = (0.04, 0.03, 0.03)

W = 3.4
K = math.log(W) / math.tau
WHORLS = 2.8
A_END = -math.pi / 2
N_PHI = 32
PHI = [(-math.pi + (i + 0.5) / N_PHI * math.tau) for i in range(N_PHI)]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi):
    # a rounder, more globular cross-section than a typical nautiloid
    c, s = math.cos(phi), math.sin(phi)
    return math.copysign(abs(c) ** (2 / 1.9), c), math.copysign(abs(s) ** (2 / 1.9), s)


def shell():
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    while True:
        ro = outer(a)
        rd = outer(a - math.tau) * 0.06   # very tightly coiled: almost no umbilicus
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.86 * hh
        e = radial(a)
        ring, cols = [], []
        for phi in PHI:
            u, v = section(phi)
            ap = abs(phi)
            ring.append(e * (rc + u * hh) + Vector((v * hw * (1.0 - 0.1 * abs(u)), 0, 0)))
            m = noise.noise(Vector((a * 4.0, phi * 1.5, 0.0)))
            col = nh.lerp(SHELL, SHADE, 0.25 * nh.smoothstep(0.1, 0.6, m))
            col = nh.lerp(col, UMB, nh.smoothstep(2.8, 3.0, ap))
            cols.append(col)
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        visible = a > A_END - 1.2 * math.tau
        a = min(A_END, a + math.tau / (110 if visible else 22))
    last = rings[-1]
    c = sum(last, Vector()) / len(last)
    back = Vector((0.0, 0.06, 0.0))
    for k, (sc, dy, col) in enumerate(((0.86, 0.01, SHELL), (0.8, 0.08, (0.26, 0.18, 0.13)))):
        rings.append([c + (p - c) * sc + back * (dy / 0.06) for p in last])
        colors.append([col] * len(last))
    ap = radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * 0.06) / 2
    return am.grid_mesh(rings, colors), ap, (outer(A_END) - outer(A_END - math.tau) * 0.06) / 2


def soft(mb, o, r):
    o = Vector(o)
    f, s, u = Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))

    def at(a, b, c):
        return o + f * (a * r) + s * (b * r) + u * (c * r)

    def flesh(co, n):
        return nh.lerp(FLESH_LIGHT, FLESH, nh.smoothstep(-0.6, 0.6, (co - o).dot(u) / r))
    mb.add(nh.tube([at(-0.4, 0, 0), at(0.2, 0, 0), at(0.7, 0, -0.05)], [0.6 * r, 0.72 * r, 0.68 * r], sides=12,
                   scale_xy=(1.0, 0.85)), flesh)
    mb.add(nh.ellipsoid(tuple(at(0.7, 0, -0.05)), (0.68 * r, 0.3 * r, 0.6 * r), subdivisions=3), flesh)
    mb.add(nh.ellipsoid(tuple(at(0.35, 0, 0.42)), (0.8 * r, 0.6 * r, 0.38 * r), subdivisions=3), FLESH)
    for sx in (-1, 1):
        c = at(0.25, sx * 0.84, 0.05)
        mb.add(nh.ellipsoid(tuple(c), (0.14 * r, 0.26 * r, 0.26 * r), subdivisions=2), (0.5, 0.4, 0.32))
        mb.add(nh.ellipsoid(tuple(c + s * sx * 0.1 * r), (0.055 * r, 0.1 * r, 0.1 * r), subdivisions=2), EYE)
    n = 46
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        ring = 0.35 + 0.25 * (i % 2)
        ca, sa = math.cos(a), math.sin(a)
        base = at(0.72, ring * ca, ring * 0.8 * sa - 0.1)
        d = (f + (s * ca + u * sa * 0.6) * 0.3 - u * 0.15).normalized()
        L = r * (0.45 + 0.25 * ((i * 7) % 5) / 4)
        pts = [base, base + d * L * 0.5, base + (d - u * 0.2).normalized() * L]
        mb.add(nh.tube([tuple(p) for p in pts], [0.06 * r, 0.04 * r, 0.016 * r], sides=4), TENT)
    mb.add(nh.tube([tuple(at(0.2, 0, -0.55)), tuple(at(0.6, 0, -0.75))], [0.18 * r, 0.13 * r], sides=6), FLESH)


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    mb.add(nh.ellipsoid((0, 0, 0), (0.07, 0.05, 0.05), subdivisions=2), UMB)
    soft(mb, aperture + Vector((0, 0.03, 0)), hh * 0.68)
    obj = mb.to_object(NAME, roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 20), (-90, 5), (0, 10)))

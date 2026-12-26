"""
Procedural Allonautilus scrobiculatus (rare nautilus, known from only a few sightings near
Ndrova Island, Papua New Guinea) for map colonies (Swim style, swims backward). Like its
better-known relative Nautilus, a smooth-bodied coiled shell about 20 cm across, but coated
in a thick, hairy, slimy brownish-green periostracum that roughens and dulls the whole
surface rather than showing crisp stripes. A leathery mottled hood, large lensless pinhole
eyes and a ring of thin, sucker-less tentacles surround the mouth. Coil upright, aperture at
the bottom front; faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/allonautilus_scrobiculatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AllonautilusScrobiculatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

NAME = "AllonautilusScrobiculatus"
SHELL = (0.62, 0.56, 0.40)
SLIME = (0.40, 0.38, 0.26)
GRIME = (0.30, 0.27, 0.18)
UMB = (0.30, 0.27, 0.20)
HOOD = (0.36, 0.28, 0.18)
HOOD_SPOT = (0.62, 0.54, 0.40)
FLESH = (0.70, 0.56, 0.46)
TENT = (0.78, 0.66, 0.56)
EYE = (0.04, 0.03, 0.03)

W = 2.9
K = math.log(W) / math.tau
WHORLS = 3.0
A_END = -math.pi / 2
N_PHI = 34
PHI = [(-math.pi + (i + 0.5) / N_PHI * math.tau) for i in range(N_PHI)]


def outer(a):
    return math.exp(K * (a - A_END))


def radial(a):
    return Vector((0.0, -math.cos(a), math.sin(a)))


def section(phi, bump):
    c, s = math.cos(phi), math.sin(phi)
    u, v = math.copysign(abs(c) ** (2 / 2.2), c), math.copysign(abs(s) ** (2 / 2.2), s)
    return u * (1.0 + bump), v * (1.0 + bump)


def shell():
    rings, colors = [], []
    a0 = A_END - WHORLS * math.tau
    a = a0
    while True:
        ro = outer(a)
        rd = outer(a - math.tau) * 0.1
        rc, hh = (ro + rd) / 2, (ro - rd) / 2
        hw = 0.66 * hh
        e = radial(a)
        ring, cols = [], []
        for phi in PHI:
            # rough, hairy periostracum: fine irregular bumps all over
            bump = 0.025 * noise.noise(Vector((math.cos(phi) * 6.0, a * 6.0, math.sin(phi) * 6.0)))
            u, v = section(phi, bump)
            ap = abs(phi)
            ring.append(e * (rc + u * hh) + Vector((v * hw * (1.0 - 0.25 * abs(u)), 0, 0)))
            m = noise.noise(Vector((math.cos(phi) * 9.0, a * 3.0, math.sin(phi) * 9.0)) + Vector((2, 5, 1)))
            col = nh.lerp(SHELL, SLIME, 0.5 + 0.5 * m)
            col = nh.lerp(col, GRIME, nh.smoothstep(0.1, 0.6, noise.noise(Vector((a * 10.0, phi * 4.0, 0.0)))) * 0.5)
            col = nh.lerp(col, UMB, nh.smoothstep(2.7, 3.0, ap))
            cols.append(col)
        rings.append(ring)
        colors.append(cols)
        if a >= A_END - 1e-6:
            break
        visible = a > A_END - 1.3 * math.tau
        a = min(A_END, a + math.tau / (90 if visible else 18))
    last = rings[-1]
    c = sum(last, Vector()) / len(last)
    back = Vector((0.0, 0.06, 0.0))
    for k, (sc, dy, col) in enumerate(((0.86, 0.01, SHELL), (0.8, 0.08, (0.18, 0.14, 0.10)))):
        rings.append([c + (p - c) * sc + back * (dy / 0.06) for p in last])
        colors.append([col] * len(last))
    ap = radial(A_END) * (outer(A_END) + outer(A_END - math.tau) * 0.4) / 2
    return am.grid_mesh(rings, colors), ap, (outer(A_END) - outer(A_END - math.tau) * 0.4) / 2


def soft(mb, o, r):
    o = Vector(o)
    f, s, u = Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))

    def at(a, b, c):
        return o + f * (a * r) + s * (b * r) + u * (c * r)

    def flesh(co, n):
        return nh.lerp(TENT, FLESH, nh.smoothstep(-0.6, 0.6, (co - o).dot(u) / r))
    mb.add(nh.tube([at(-0.4, 0, 0), at(0.2, 0, 0), at(0.7, 0, -0.05)], [0.6 * r, 0.72 * r, 0.68 * r], sides=14,
                   scale_xy=(1.0, 0.85)), flesh)
    mb.add(nh.ellipsoid(tuple(at(0.7, 0, -0.05)), (0.68 * r, 0.3 * r, 0.6 * r), subdivisions=3), flesh)

    def hood(co, n):
        m = noise.noise(co * (10.0 / r))
        return nh.lerp(HOOD, HOOD_SPOT, 0.75 * nh.smoothstep(0.25, 0.45, m))
    mb.add(nh.ellipsoid(tuple(at(0.35, 0, 0.45)), (0.85 * r, 0.65 * r, 0.42 * r), subdivisions=3), hood)
    for sx in (-1, 1):
        c = at(0.25, sx * 0.86, 0.05)
        mb.add(nh.ellipsoid(tuple(c), (0.16 * r, 0.3 * r, 0.3 * r), subdivisions=2), (0.48, 0.42, 0.32))
        mb.add(nh.ellipsoid(tuple(c + s * sx * 0.12 * r), (0.06 * r, 0.12 * r, 0.12 * r), subdivisions=2), EYE)
    n = 56
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        ring = 0.35 + 0.25 * (i % 2)
        ca, sa = math.cos(a), math.sin(a)
        base = at(0.75, ring * ca, ring * 0.8 * sa - 0.12)
        d = (f + (s * ca + u * sa * 0.6) * 0.3 - u * 0.15).normalized()
        L = r * (0.5 + 0.28 * ((i * 7) % 5) / 4)
        pts = [base, base + d * L * 0.5, base + (d - u * 0.2).normalized() * L]
        mb.add(nh.tube([tuple(p) for p in pts], [0.065 * r, 0.045 * r, 0.018 * r], sides=4), TENT)
    mb.add(nh.tube([tuple(at(0.2, 0, -0.6)), tuple(at(0.65, 0, -0.8))], [0.2 * r, 0.15 * r], sides=6), FLESH)


def build():
    mb = nh.MeshBuilder()
    bm, aperture, hh = shell()
    mb.add(bm, None)
    mb.add(nh.ellipsoid((0, 0, 0), (0.1, 0.07, 0.07), subdivisions=3), UMB)
    soft(mb, aperture + Vector((0, 0.04, 0)), hh * 0.8)
    obj = mb.to_object(NAME, roughness=0.55)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, views=((35, 20), (-90, 5), (0, 10)))

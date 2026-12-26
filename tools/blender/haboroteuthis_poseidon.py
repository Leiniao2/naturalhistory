"""
Procedural Haboroteuthis poseidon (giant Late Cretaceous coleoid known only from a pair of
fossil lower jaws, Hokkaido, Japan) for map colonies (Swim style, swims backward). Modelled
as a giant squid-like predator, comparable in size to today's giant and Humboldt squids: a
long, muscular, torpedo-shaped mantle with a pair of fins near the tail, a head with large
eyes, a robust parrot-like beak (the one part actually known from fossils), eight thick
arms and two longer tentacles. Deep reddish-brown. Body plan speculative beyond the jaws;
pivot at the body centre, arms forward (-Y), back up (+Z).

Usage:
  blender --background --python tools/blender/haboroteuthis_poseidon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HaboroteuthisPoseidon.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

PALE = (0.62, 0.30, 0.22)
DORSAL = (0.34, 0.11, 0.09)
SPOT = (0.24, 0.07, 0.07)
FIN = (0.52, 0.22, 0.18)
FIN_EDGE = (0.32, 0.12, 0.10)
ARM = (0.46, 0.20, 0.17)
HOOK = (0.88, 0.80, 0.70)
BEAK = (0.12, 0.08, 0.06)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.50, 0.42, 0.22)

MANTLE_R = [(-0.40, 0.145), (-0.30, 0.158), (-0.08, 0.165), (0.18, 0.158), (0.38, 0.138),
            (0.55, 0.108), (0.68, 0.078), (0.80, 0.048), (0.90, 0.022), (0.95, 0.004)]
ARM_BASE_Y = -0.50
ARM_LEN = 0.92
TENT_TIP_Y = -4.1


def _interp(table, y):
    if y <= table[0][0]:
        return table[0][1]
    for (y0, v0), (y1, v1) in zip(table, table[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1]


def mr(y):
    return _interp(MANTLE_R, y)


def mantle():
    bm = bmesh.new()
    ny, na = 36, 24
    rings = []
    for i in range(ny):
        y = -0.42 + 1.39 * i / (ny - 1)
        r = mr(y)
        if i == ny - 1:
            rings.append([bm.verts.new((0, y, 0))])
            continue
        rings.append([bm.verts.new((r * math.cos(k / na * math.tau), y, r * 0.92 * math.sin(k / na * math.tau)))
                      for k in range(na)])
    bm.faces.new(list(reversed(rings[0])))
    for a, b in zip(rings, rings[1:]):
        for k in range(na):
            j = (k + 1) % na
            if len(b) == 1:
                bm.faces.new([a[k], a[j], b[0]])
            else:
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def body_color(p, n):
    r = max(math.hypot(p.x, p.z), 1e-3)
    up = nh.smoothstep(-0.3, 0.7, p.z / r)
    col = nh.lerp(PALE, DORSAL, up * 0.85)
    sp = noise.noise(p * 14.0)
    col = nh.lerp(col, SPOT, nh.smoothstep(0.28, 0.5, sp) * (0.3 + 0.6 * up))
    return col


def fin(sign):
    import nh_foil
    st = [(0.0, -0.02, 0.26), (0.05, 0.0, 0.25), (0.1, 0.04, 0.22), (0.14, 0.09, 0.18), (0.16, 0.13, 0.15)]
    return nh_foil.foil((sign * 0.003, 0.0, 0.0), (0, 1, 0), (sign, 0, 0), st, 0.02, rows=12, nc=8)


def fin_color(co, n):
    u = abs(co.x) - mr(co.y) * 0.75
    col = nh.lerp(FIN, FIN_EDGE, nh.smoothstep(0.04, 0.12, u))
    return nh.lerp(col, SPOT, nh.smoothstep(0.3, 0.5, noise.noise(co * 20.0)) * 0.4)


def arm_path(k, n_arms=8):
    a = k / n_arms * math.tau + math.pi / n_arms
    ring = 0.065
    length = ARM_LEN * (1.0 + 0.06 * math.cos(a * 2.0))
    pts, radii = [], []
    n = 16
    for i in range(n):
        t = i / (n - 1)
        spread = ring * (1.0 + 1.1 * math.sin(t * math.pi * 0.75)) * (1.0 - 0.15 * t)
        curl = 0.05 * t * t
        x = math.cos(a) * spread + curl * math.cos(a + 1.2)
        z = math.sin(a) * spread * 0.9 + curl * math.sin(a + 1.2)
        pts.append((x, ARM_BASE_Y + 0.05 - length * t, z))
        radii.append(0.036 * (1.0 - t) ** 0.9 + 0.003)
    radii[-1] = 0.0
    return pts, radii, a


def tentacle(sx):
    pts, radii = [], []
    n = 40
    y0 = ARM_BASE_Y + 0.02
    for i in range(n):
        t = i / (n - 1)
        x = sx * (0.03 + 0.16 * t ** 1.4)
        z = -0.02 + 0.05 * math.sin(t * math.pi * 2.0 + sx * 0.7) * t
        pts.append((x, y0 + (TENT_TIP_Y - y0) * t, z))
        club = nh.smoothstep(0.80, 0.85, t) * (1.0 - nh.smoothstep(0.94, 1.0, t))
        radii.append(0.018 * (1.0 - 0.3 * t) + 0.024 * club)
    radii[-1] = 0.0
    return pts, radii


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(mantle(), grey)
    parts.add(nh.ellipsoid(center=(0, -0.52, 0.0), radii=(0.112, 0.13, 0.10), subdivisions=3), grey)
    for s in (-1, 1):
        parts.add(nh.ellipsoid(center=(s * 0.078, -0.52, 0.01), radii=(0.062, 0.084, 0.076), subdivisions=3), grey)
    parts.add(nh.ellipsoid(center=(0, -0.42, 0.0), radii=(0.10, 0.05, 0.09), subdivisions=3), grey)
    fused = parts.fuse(voxel=0.02, smooth=4, smooth_factor=0.5, max_tris=11000)

    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    for s in (-1, 1):
        mb.add(fin(s), color=fin_color)
        c = Vector((s * 0.122, -0.52, 0.01))
        mb.add(nh.ellipsoid(center=c, radii=(0.034, 0.070, 0.066), subdivisions=4),
               color=lambda co, n, s=s: (0.02, 0.02, 0.03) if n.x * s > 0.9
               else ((0.55, 0.52, 0.55) if n.x * s > 0.5 else body_color(co, n)))
    for k in range(8):
        pts, radii, a = arm_path(k)
        mb.add(nh.tube(pts, radii, sides=8, cap_start=False), ARM)
        for i in range(2, 13, 2):
            p = Vector(pts[i])
            inward = Vector((-math.cos(a), 0, -math.sin(a))) * radii[i]
            mb.add(nh.ellipsoid(tuple(p + inward), (0.01, 0.01, 0.01), 1), HOOK)
    for sx in (-1, 1):
        pts, radii = tentacle(sx)
        mb.add(nh.tube(pts, radii, sides=7, cap_start=False), ARM)
    # a robust, parrot-like beak between the arm bases - the one part actually known from fossils
    beak_pts = [(0, ARM_BASE_Y + 0.03, -0.02), (0, ARM_BASE_Y - 0.06, -0.05), (0, ARM_BASE_Y - 0.11, -0.085)]
    mb.add(nh.tube(beak_pts, [0.045, 0.034, 0.006], sides=8), BEAK)
    obj = mb.to_object("HaboroteuthisPoseidon", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "HaboroteuthisPoseidon", background=(0.04, 0.1, 0.16), views=((35, 25), (-90, 8), (0, 90)))

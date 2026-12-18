"""
Procedural Spanish dancer (Hexabranchus sanguineus, a giant nudibranch of Indo-Pacific
reefs) for the map.

One of the largest sea slugs, up to about 40 cm long: a long, soft, oval body ringed by a
broad, thin mantle skirt that it unrolls and flaps in slow waves to swim. Blood red all
over, the skirt's frilled rim edged in white, the back mottled darker red with a pale,
white-blotched band down the middle. At the front a pair of red, ringed (lamellate)
rhinophores in little sheaths; at the rear, round the anus, six separate feathery gill
tufts, white striped with red.

Shown swimming, the skirt spread and rolled into waves, its edges flaring upward.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/hexabranchus_sanguineus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HexabranchusSanguineus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_fish as fish  # noqa: E402

RED = (0.80, 0.04, 0.05)
DARK = (0.52, 0.02, 0.04)
PINK = (0.98, 0.62, 0.62)
WHITE = (0.99, 0.94, 0.92)
GILL_RED = (0.86, 0.10, 0.10)

RX, RY = 0.13, 0.38    # body half-width and half-length


def skirt_point(u, v):
    """Skirt surface at u (0..1 round the body, 0 = the right side) and v (0 at the body, 1 at the rim)."""
    a = u * math.tau
    ca, sa = math.cos(a), math.sin(a)
    side = abs(ca)                                    # wide at the flanks, narrow at head and tail
    w = 0.06 + 0.16 * side ** 0.8
    x = ca * (RX * 0.8 + v * w)
    y = sa * (RY * 0.92 + v * w * 0.55)
    wave = 0.11 * math.sin(3 * a + 0.7) + 0.05 * math.sin(7 * a + 1.3)
    z = 0.0 + v ** 1.5 * wave * (0.35 + 0.65 * side) + 0.07 * v * v * side   # the rim flares up at the flanks
    z += v ** 3 * 0.018 * math.sin(13 * a)              # and is finely frilled
    return Vector((x, y, z))


def skirt_color(u, v, co):
    if v > 0.92:
        return WHITE
    if v > 0.84:
        return nh.lerp(RED, PINK, (v - 0.84) / 0.08)
    m = noise.noise(co * 9.0)
    return nh.lerp(RED, DARK, 0.6 * nh.smoothstep(0.1, 0.5, m))


def skirt(nu=144, nv=13):
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    top, bot, cols = {}, {}, {}
    for i in range(nu):
        u = i / nu
        for j in range(nv + 1):
            v = j / nv
            p = skirt_point(u, v)
            th = 0.016 * (1 - v) + 0.005
            top[i, j] = bm.verts.new(p + Vector((0, 0, th * 0.5)))
            bot[i, j] = bm.verts.new(p - Vector((0, 0, th * 0.5)))
            cols[i, j] = skirt_color(u, v, p)
    def face(vs, cs):
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        for l, c in zip(f.loops, cs):
            l[col] = (*c, 1.0)
    for i in range(nu):
        k = (i + 1) % nu
        for j in range(nv):
            q = [(i, j), (k, j), (k, j + 1), (i, j + 1)]
            face([top[x] for x in q], [cols[x] for x in q])
            face([bot[x] for x in reversed(q)], [nh.lerp(cols[x], RED, 0.3) for x in reversed(q)])
        q = [(i, nv), (k, nv)]   # the rim
        face([top[q[0]], top[q[1]], bot[q[1]], bot[q[0]]], [WHITE] * 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def body_color(co, n):
    c = RED
    m = noise.noise(co * 12.0)
    c = nh.lerp(c, DARK, 0.5 * nh.smoothstep(0.15, 0.55, m))
    if n.z > 0.4 and abs(co.x) < 0.07 and -0.25 < co.y < 0.22:   # pale, white-blotched mid-back
        b = noise.noise(co * 18.0 + Vector((2.0, 0.0, 0.0)))
        c = nh.lerp(c, WHITE, nh.smoothstep(-0.05, 0.25, b) * (1 - abs(co.x) / 0.07))
    return c


def gill_tuft(mb, base, out):
    """A feathery gill: a short stem branching into curled plumes, white striped red."""
    base, out = Vector(base), Vector(out).normalized()
    up = Vector((0, 0, 1))
    side = out.cross(up).normalized()
    for k in range(5):
        a = (k - 2) * 0.45
        d = (up * 1.0 + out * 0.7 + side * a).normalized()
        tip = base + d * 0.07
        mid = base + d * 0.04 + up * 0.01

        def col(co, _n, b=base):
            return GILL_RED if ((Vector(co) - b).length * 60.0) % 1.0 < 0.5 else WHITE
        stem = [base.lerp(mid, i / 4) for i in range(4)] + [mid.lerp(tip + out * 0.012, i / 4) for i in range(5)]
        mb.add(nh.tube([tuple(p) for p in stem], [0.010 - 0.0011 * i for i in range(8)] + [0.0], sides=6), col)
        for s in (0.45, 0.75):   # side branchlets
            p = base.lerp(tip, s)
            for sd in (1, -1):
                q = p + (side * sd * 0.6 + d * 0.5).normalized() * 0.02
                mb.add(nh.tube([tuple(p), tuple(q)], [0.004, 0.0], sides=4), WHITE)


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.uv_ellipsoid((0, 0, 0.02), (RX, RY, 0.075), 32, 16,
                              deform=lambda v: 1.0 + 0.05 * max(0.0, -v.y)), grey)
    parts.add(nh.ellipsoid((0, -0.30, 0.03), (0.09, 0.09, 0.06), subdivisions=3), grey)   # head
    fused = parts.fuse(voxel=0.010, smooth=5, smooth_factor=0.5, max_tris=5000)

    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    mb.add(skirt(), color=None)
    # rhinophores in raised sheaths, red with paler rings
    for sx in (-1, 1):
        b = Vector((sx * 0.045, -0.30, 0.075))
        mb.add(nh.tube([tuple(b - Vector((0, 0, 0.02))), tuple(b + Vector((0, 0, 0.01)))], [0.022, 0.018], sides=10), RED)
        tip = b + Vector((sx * 0.01, -0.02, 0.075))

        def rh(co, _n, b=b):
            return nh.lerp(RED, PINK, 0.5) if ((co.z - b.z) * 110.0) % 1.0 < 0.35 else RED
        mb.add(nh.tube([tuple(b), tuple(b.lerp(tip, 0.5) + Vector((0, 0, 0.004))), tuple(tip)], [0.014, 0.012, 0.0], sides=8), rh)
    # six gill tufts in a ring round the anus at the rear of the back
    centre = Vector((0.0, 0.26, 0.075))
    for k in range(6):
        a = k / 6 * math.tau + 0.3
        out = Vector((math.cos(a), math.sin(a), 0.0))
        gill_tuft(mb, centre + out * 0.04, out)
    obj = mb.to_object("HexabranchusSanguineus", roughness=0.3)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "HexabranchusSanguineus", background=(0.05, 0.16, 0.22), views=((35, 30), (-90, 8), (0, 85)))

"""
Procedural Michelinia vesiculosa (end-Permian tabulate coral) for the map, Fixed style.

A massive cerioid tabulate coral colony, close kin to Favosites: thick-walled, bubbly-looking
prismatic corallites packed together like a honeycomb over a low-domed mound. Unlike
Favosites' thin, even walls, Michelinia's corallite walls are thicker and more irregularly
swollen ("vesicular"), so the cells are modelled larger and lumpier and the colony overall
squatter. Pale buff-grey, with darker pits and a bare, wrinkled basal epitheca.
Adapted from the shared lathe-plus-hex-pit approach in favosites_gothlandicus.py.
Fixed style: pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/michelinia_vesiculosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Michelinia.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 41
SEGMENTS = 50
SAMPLES = 30
CELL = 0.13
CELL_R = 0.60
PROUD = 0.016
CENTRE_PROUD = 0.006
CROWN_R = 0.22
MIN_NZ = -0.05
PROFILE = [
    (0.00, 0.00), (0.26, 0.00), (0.38, 0.04), (0.55, 0.10), (0.66, 0.17),
    (0.70, 0.26), (0.66, 0.37), (0.54, 0.48), (0.32, 0.56), (0.00, 0.59),
]
LOBES = 0.16

WALL = (0.80, 0.76, 0.68)
RIM = (0.76, 0.70, 0.60)
PIT = (0.34, 0.26, 0.20)
POLYP = (0.40, 0.34, 0.22)
EPITHECA = (0.62, 0.54, 0.42)
WRINKLE = (0.46, 0.38, 0.28)
WARP = Vector((9.1, 4.2, 1.1))


def catmull(points, n):
    pts = [Vector((p[0], p[1])) for p in points]
    dense = []
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        for k in range(20):
            t = k / 20
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    dense.append(pts[-1])
    acc = [0.0]
    for a, b in zip(dense, dense[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n):
        s = acc[-1] * i / (n - 1)
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        t = (s - acc[j]) / max(1e-9, acc[j + 1] - acc[j])
        out.append(dense[j].lerp(dense[j + 1], t))
    return out


def surface(p, a, top_z):
    h = p.y / top_z
    d = Vector((math.cos(a), math.sin(a), 0.0))
    lump = 1.0 + LOBES * noise.noise(d * 1.3 + Vector((0, 0, h * 1.4)) + WARP)
    return d * p.x * lump + Vector((0, 0, p.y))


def lathe(profile, segments):
    top_z = profile[-1].y
    bm = bmesh.new()
    bottom = bm.verts.new((0, 0, profile[0].y))
    top = bm.verts.new((0, 0, top_z))
    rings = [[bm.verts.new(surface(p, k / segments * math.tau, top_z)) for k in range(segments)]
             for p in profile[1:-1]]
    for k in range(segments):
        j = (k + 1) % segments
        bm.faces.new([bottom, rings[0][j], rings[0][k]])
        bm.faces.new([top, rings[-1][k], rings[-1][j]])
    for a, b in zip(rings, rings[1:]):
        for k in range(segments):
            j = (k + 1) % segments
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def on_body(tree, co, fallback_n, lift):
    hit, n, _i, _d = tree.find_nearest(co)
    if hit is None:
        return co + fallback_n * lift
    return hit + n * lift


def pit(mb, tree, c, nn, tu, tv, r, rng):
    bm = bmesh.new()
    angles = [i / 6 * math.tau + math.pi / 6 + rng.uniform(-0.07, 0.07) for i in range(6)]

    def hexring(scale, lift):
        return [bm.verts.new(on_body(tree, c + (tu * math.cos(t) + tv * math.sin(t)) * r * scale, nn, lift))
                for t in angles]

    rim = hexring(1.0, PROUD)
    deep = hexring(0.68, CENTRE_PROUD + (PROUD - CENTRE_PROUD) * 0.2)
    cpos = on_body(tree, c, nn, CENTRE_PROUD)
    centre = bm.verts.new(cpos)
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new([centre, deep[i], deep[j]])
        bm.faces.new([deep[i], rim[i], rim[j], deep[j]])
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(nn) < 0:
            f.normal_flip()
    tint = rng.uniform(0.9, 1.08)

    def col(co, _n, c=c, r=r, tint=tint):
        t = (co - c).length / r
        k = nh.lerp(POLYP, PIT, nh.smoothstep(0.15, 0.45, t)) if t < 0.74 else RIM
        return tuple(min(1.0, x * tint) for x in k)

    mb.add(bm, col)


def corallites(mb, tree, rng):
    fine = catmull(PROFILE, 360)
    top_z = fine[-1].y
    acc = [0.0]
    for a, b in zip(fine, fine[1:]):
        acc.append(acc[-1] + (b - a).length)
    row_step = CELL * 0.86
    row, s, j = 0, 0.0, 0
    ring_min = 9.0
    while s < acc[-1] - row_step * 0.45:
        while acc[j + 1] < s:
            j += 1
        p, q = fine[j], fine[j + 1]
        tan2 = (q - p).normalized()
        nrm2 = Vector((tan2.y, -tan2.x))
        if nrm2.y >= MIN_NZ and p.x > CROWN_R:
            n = max(1, round(math.tau * p.x / CELL))
            ring_min = min(ring_min, p.x)
            off = 0.5 * (row % 2) + rng.uniform(-0.1, 0.1)
            for k in range(n):
                a = (k + off) / n * math.tau
                d = Vector((math.cos(a), math.sin(a), 0.0))
                c = surface(p, a, top_z)
                nn = (d * nrm2.x + Vector((0, 0, nrm2.y))).normalized()
                tu = Vector((-d.y, d.x, 0.0))
                tv = nn.cross(tu).normalized()
                r = CELL * CELL_R * min(1.0, (math.tau * p.x / n) / CELL) * rng.uniform(0.9, 1.08)
                pit(mb, tree, c, nn, tu, tv, r, rng)
        row += 1
        s += row_step
    # crown: a flat hex lattice seen from above, dropped onto the body (no pinched rows at the pole)
    rows = int(ring_min / (CELL * 0.86)) + 2
    for i in range(-rows, rows + 1):
        for k in range(-rows, rows + 1):
            x = (k + 0.5 * (i % 2)) * CELL + rng.uniform(-0.008, 0.008)
            y = i * CELL * 0.86
            if math.hypot(x, y) > ring_min - CELL * 0.80:
                continue
            hit, nn, _i, _d = tree.ray_cast(Vector((x, y, 0)) + Vector((0, 0, 3.0)), Vector((0, 0, -1)))
            if hit is None:
                continue
            tu = Vector((1, 0, 0)) - nn * nn.x
            tu.normalize()
            tv = nn.cross(tu).normalized()
            pit(mb, tree, hit, nn, tu, tv, CELL * CELL_R * rng.uniform(0.9, 1.08), rng)


def build():
    rng = random.Random(SEED)
    profile = catmull(PROFILE, SAMPLES)
    body = lathe(profile, SEGMENTS)
    body.normal_update()
    tree = BVHTree.FromBMesh(body)

    def body_col(co, n):
        under = nh.smoothstep(MIN_NZ + 0.15, MIN_NZ - 0.15, n.z)
        wrinkle = 0.5 + 0.5 * math.sin(math.hypot(co.x, co.y) * 55 + noise.noise(co * 3 + WARP) * 2)
        c = nh.lerp(WALL, nh.lerp(EPITHECA, WRINKLE, wrinkle * 0.7), under)
        k = 0.95 + 0.1 * noise.noise(co * 2.4 + WARP)
        return tuple(min(1.0, x * k) for x in c)

    mb = nh.MeshBuilder()
    mb.add(body, body_col)
    corallites(mb, tree, rng)
    obj = mb.to_object("Michelinia", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Michelinia", ground=(0.55, 0.50, 0.42), background=(0.03, 0.14, 0.18),
           views=((35, 25), (0, 70), (-90, 10)))

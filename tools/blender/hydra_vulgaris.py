"""
Procedural Hydra (Hydra vulgaris) for the map, Fixed style.

A tiny freshwater polyp: a slender tube-shaped column standing on a sticky basal disc, flaring
slightly at the free end into a ring of 6-8 thin tapering tentacles round the mouth (hypostome).
A single small bud part-way down the column shows the asexual, out-budding reproduction the
species is famous for. Translucent tan-brown body, paler tentacles.
Pivot at the base (z = 0). Faces -Y.

Usage:
  blender --background --python tools/blender/hydra_vulgaris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hydra.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 4
COL_H = 0.46
COL_R0 = 0.045   # base radius
COL_R1 = 0.065   # radius just below the tentacle ring
TENTACLES = 7
TENT_LEN = 0.30
TENT_R = 0.009

BASE = (0.52, 0.42, 0.24)
BODY = (0.68, 0.56, 0.32)
BODY_LIGHT = (0.80, 0.70, 0.46)
HYPOSTOME = (0.86, 0.60, 0.40)
TENT = (0.74, 0.62, 0.38)
TENT_TIP = (0.90, 0.80, 0.56)
BUD = (0.70, 0.58, 0.34)


def column():
    n_t, n_z = 24, 20
    bm = bmesh.new()
    rings = []
    for i in range(n_z + 1):
        t = i / n_z
        z = COL_H * t
        wobble = 0.06 * math.sin(t * 9.0) * (1.0 - t)
        r = (COL_R0 + (COL_R1 - COL_R0) * nh.smoothstep(0.0, 1.0, t)) * (1.0 + wobble)
        ring = []
        for j in range(n_t):
            a = j / n_t * math.tau
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    base = bm.verts.new((0, 0, -0.01))
    for j in range(n_t):
        bm.faces.new([base, rings[0][(j + 1) % n_t], rings[0][j]])
    for a, b in zip(rings, rings[1:]):
        for j in range(n_t):
            k = (j + 1) % n_t
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        t = co.z / COL_H
        c = nh.lerp(BASE, BODY, nh.smoothstep(0.0, 0.3, t))
        return nh.lerp(c, BODY_LIGHT, nh.smoothstep(0.5, 1.0, t) * 0.6)

    return bm, color


def hypostome():
    # a small dome at the top, the mouth
    bm = nh.ellipsoid((0, 0, COL_H + 0.01), (COL_R1 * 0.65, COL_R1 * 0.65, 0.03), subdivisions=2)
    return bm, HYPOSTOME


def tentacle(rng, a):
    out = Vector((math.cos(a), math.sin(a), 0.0))
    root = out * COL_R1 * 0.9 + Vector((0, 0, COL_H))
    ln = TENT_LEN * rng.uniform(0.85, 1.15)
    tilt = rng.uniform(55, 85)  # degrees from vertical, splayed outward
    tr = math.radians(tilt)
    tip_dir = (out * math.sin(tr) + Vector((0, 0, math.cos(tr)))).normalized()
    pts, radii = [], []
    steps = 6
    phase = rng.uniform(0, math.tau)
    for s in range(steps + 1):
        t = s / steps
        sway = 0.03 * ln * math.sin(t * 3.0 + phase) * t
        side = Vector((-out.y, out.x, 0.0)) * sway
        pts.append(root + tip_dir * (ln * t) + side)
        radii.append(TENT_R * (1.0 - 0.75 * t))
    bm = nh.tube(pts, radii, sides=5, cap_start=False)

    def col(co, n):
        tt = (co - root).length / ln
        return nh.lerp(TENT, TENT_TIP, min(1.0, tt))

    return bm, col


def bud(mb, rng):
    # a miniature polyp budding from the side of the column
    a = rng.uniform(0, math.tau)
    out = Vector((math.cos(a), math.sin(a), 0.0))
    base = out * COL_R0 * 0.9 + Vector((0, 0, COL_H * 0.32))
    stalk = nh.tube([base, base + out * 0.03 + Vector((0, 0, 0.01))], [0.018, 0.022], sides=8)
    mb.add(stalk, BUD)
    head = base + out * 0.07 + Vector((0, 0, 0.02))
    mb.add(nh.ellipsoid(tuple(head), (0.028, 0.028, 0.034), subdivisions=2), BUD)
    for i in range(4):
        ta = a + (i - 1.5) * 0.5
        tbm, tcol = _bud_tentacle(rng, head, ta)
        mb.add(tbm, tcol)


def _bud_tentacle(rng, head, a):
    out = Vector((math.cos(a), math.sin(a), 0.0))
    ln = 0.06
    pts = [head, head + out * ln * 0.5 + Vector((0, 0, 0.01)), head + out * ln + Vector((0, 0, 0.015))]
    radii = [0.006, 0.004, 0.0]
    bm = nh.tube(pts, radii, sides=4, cap_start=False)
    return bm, TENT_TIP


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*column())
    mb.add(*hypostome())
    for i in range(TENTACLES):
        a = i / TENTACLES * math.tau + rng.uniform(-0.1, 0.1)
        mb.add(*tentacle(rng, a))
    bud(mb, rng)
    obj = mb.to_object("Hydra", roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Hydra", background=(0.05, 0.16, 0.10), ground=(0.25, 0.30, 0.18),
           views=((30, 20), (0, 70), (-90, 10)))

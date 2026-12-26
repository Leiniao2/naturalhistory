"""
Procedural Otavia (Otavia antiqua) for the map, Fixed style.

One of the oldest proposed animal fossils: a tiny, irregular, lumpy sponge-grade mass only a
few millimetres across, with no clear symmetry, a few shallow pore-like dimples and a single
larger osculum-like opening at the top where filtered water left the body. Olive-grey, mottled.
Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/otavia_antiqua.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Otavia.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 6
R = 0.17
H = 0.14

BODY = (0.56, 0.54, 0.42)
BODY_DARK = (0.40, 0.38, 0.28)
PORE = (0.30, 0.28, 0.20)
OSCULUM = (0.18, 0.16, 0.12)


def mound(rng):
    n_t, n_z = 28, 14
    seed = Vector((rng.random() * 30, rng.random() * 30, rng.random() * 30))
    bm = bmesh.new()
    rings = []
    for i in range(n_z + 1):
        t = i / n_z
        z = H * (1.0 - (1.0 - t) ** 2.2)
        rr = R * math.sqrt(max(0.0, 1.0 - t * t * 0.7)) * (1.0 - 0.15 * t)
        ring = []
        for j in range(n_t):
            a = j / n_t * math.tau
            d = Vector((math.cos(a), math.sin(a), 0.0))
            lump = 1.0 + 0.30 * noise.noise(d * 2.0 + Vector((0, 0, t * 2.0)) + seed)
            rv = rr * lump
            pore = 0.015 * max(0.0, noise.noise(d * 7.0 + Vector((0, 0, t * 5.0)) + seed * 1.3))
            ring.append(bm.verts.new((math.cos(a) * rv, math.sin(a) * rv, z - pore)))
        rings.append(ring)
    base = bm.verts.new((0, 0, -0.01))
    top = bm.verts.new((0, 0, H * 1.05))
    for j in range(n_t):
        bm.faces.new([base, rings[0][(j + 1) % n_t], rings[0][j]])
        bm.faces.new([top, rings[-1][j], rings[-1][(j + 1) % n_t]])
    for a, b in zip(rings, rings[1:]):
        for j in range(n_t):
            k = (j + 1) % n_t
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        pore = max(0.0, noise.noise(co * 40.0 + seed * 1.3))
        c = nh.lerp(BODY, BODY_DARK, 0.4 + 0.3 * noise.noise(co * 25.0 + seed))
        c = nh.lerp(c, PORE, 0.5 * nh.smoothstep(0.35, 0.6, pore))
        osc = nh.smoothstep(0.03, 0.0, math.hypot(co.x, co.y)) * nh.smoothstep(H * 0.8, H, co.z)
        return nh.lerp(c, OSCULUM, osc)

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*mound(rng))
    # two smaller satellite lumps fused onto the main mass
    for dx, dy, s in [(0.14, -0.05, 0.55), (-0.11, 0.09, 0.42)]:
        sub_r, sub_h = R * s, H * s
        seed2 = Vector((rng.random() * 30, rng.random() * 30, rng.random() * 30))

        def sub_color(co, n, seed2=seed2):
            c = nh.lerp(BODY, BODY_DARK, 0.4 + 0.3 * noise.noise(co * 25.0 + seed2))
            return c

        bm = nh.ellipsoid((dx, dy, sub_h * 0.4), (sub_r, sub_r, sub_h),
                          subdivisions=2, deform=lambda n, seed2=seed2: 1.0 + 0.2 * noise.noise(n * 3.0 + seed2))
        mb.add(bm, sub_color)
    obj = mb.to_object("Otavia", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Otavia", ground=(0.42, 0.40, 0.34), background=(0.03, 0.14, 0.20),
           views=((35, 30), (0, 75), (-90, 10)))

"""
Procedural blue coral (Heliopora coerulea) for the map, Fixed style.

A reef-building octocoral that looks much like a stony coral: a solid, massive colony of
several fused, rounded-topped columns and lobes, pale blue-grey on the outside (as in life,
where the blue skeleton is usually covered by brownish living tissue) with the characteristic
blue of the aragonite skeleton showing through breaks and the base. Small dimples over the
upper surfaces stand for the tiny octocoral polyps (eight-tentacled, unlike a stony coral's
six), too small to model individually at map scale.
Pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/heliopora_coerulea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BlueCoral.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 17
LOBES = [
    # (x, y, height, radius)
    (0.0, 0.0, 0.52, 0.30),
    (0.26, 0.10, 0.36, 0.20),
    (-0.22, -0.08, 0.30, 0.18),
    (0.05, -0.24, 0.24, 0.15),
    (-0.15, 0.20, 0.20, 0.13),
]

TISSUE = (0.36, 0.48, 0.64)       # blue-grey living tissue over most of the colony
TISSUE_DARK = (0.24, 0.34, 0.48)
SKELETON = (0.22, 0.42, 0.78)     # vivid blue aragonite showing at the base and in breaks
POLYP = (0.52, 0.62, 0.74)


def lobe(rng, x, y, h, r, seed):
    n_z, n_t = 14, 28
    bm = bmesh.new()
    rings = []
    warp = Vector((seed * 3.1, seed * 1.7, seed * 0.5))
    for i in range(n_z + 1):
        t = i / n_z
        z = h * t
        rr = r * (1.0 - 0.15 * t) * (1.0 + 0.10 * nh.smoothstep(0.7, 1.0, t))
        lump = 1.0 + 0.10 * noise.noise(Vector((t * 3.0, 0, 0)) + warp)
        ring = []
        for j in range(n_t):
            a = j / n_t * math.tau
            bump = 0.03 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, t * 6.0)) + warp)
            rv = rr * lump + bump * nh.smoothstep(0.1, 0.6, t)
            ring.append(bm.verts.new((x + math.cos(a) * rv, y + math.sin(a) * rv, z)))
        rings.append(ring)
    base = bm.verts.new((x, y, -0.02))
    top = bm.verts.new((x, y, h * 1.05))
    for j in range(n_t):
        bm.faces.new([base, rings[0][(j + 1) % n_t], rings[0][j]])
        bm.faces.new([top, rings[-1][j], rings[-1][(j + 1) % n_t]])
    for a, b in zip(rings, rings[1:]):
        for j in range(n_t):
            k = (j + 1) % n_t
            bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    for i, (x, y, h, r) in enumerate(LOBES):
        mb.add(lobe(rng, x, y, h, r, i + 1), TISSUE)
    fused = mb.fuse(voxel=0.016, smooth=4, smooth_factor=0.5, max_tris=7000)

    def color(co, n):
        base = nh.smoothstep(0.03, -0.01, co.z)
        c = nh.lerp(TISSUE, TISSUE_DARK, 0.4 + 0.3 * noise.noise(co * 5.0))
        c = nh.lerp(c, SKELETON, base)
        dimple = 0.5 + 0.5 * math.sin(co.x * 90 + co.z * 40) * math.sin(co.y * 90 - co.z * 30)
        c = nh.lerp(c, POLYP, 0.18 * max(0.0, dimple - 0.5) * nh.smoothstep(0.0, 0.1, n.z))
        return c

    out = nh.MeshBuilder()
    out.add(fused, color)
    obj = out.to_object("BlueCoral", roughness=0.7)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "BlueCoral", ground=(0.70, 0.66, 0.52), background=(0.03, 0.16, 0.22),
           views=((35, 25), (0, 75), (-90, 8)))

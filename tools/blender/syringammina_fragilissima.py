"""
Procedural low-poly Syringammina fragilissima, a giant xenophyophore: a single cell, among the
largest known, that cements sand grains and sediment into a sponge-like, finely branching tangle
of tubes up to 20 cm across on the floor of the deep sea. Classed within the foraminifera
(Rhizaria).

An irregular, lumpy, dome-shaped mass resting on the seabed, its surface a dense frill of short
branching tubelets and knobs (never free-standing: the whole thing reads as one fused, spongy
mound), riddled all over with small dark pore openings, in dull sandy-beige tones, built of
agglutinated sediment, a little darker and more compact low down where it has grown longest.
Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/syringammina_fragilissima.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Syringammina.fbx
About 1.3 units across, 0.55 tall. Faces -Y. Pivot at the base, on the seabed (Fixed).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 52
LOBES = 9
TUBELETS = 150

DOME_RX, DOME_RY, DOME_RZ = 0.62, 0.56, 0.34

SAND = (0.80, 0.70, 0.52)
SAND_DEEP = (0.62, 0.52, 0.38)
SAND_BASE = (0.54, 0.45, 0.33)
PORE = (0.28, 0.22, 0.17)


def _fibonacci_dome(n, rng):
    """Points over a hemisphere (unit), denser toward the equator, for rooting tubelets."""
    pts = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        y = (i + 0.5) / n  # 0..1, 0 = pole, 1 = equator-ish after the sqrt below
        z = math.sqrt(max(0.0, 1.0 - y))  # 1 at top, 0 at the rim
        r = math.sqrt(max(0.0, 1.0 - z * z))
        theta = golden * i
        v = Vector((math.cos(theta) * r, math.sin(theta) * r, z))
        pts.append(v)
    return pts


def make_mound(rng):
    """A lumpy dome: several overlapping noisy lobes, fused into one mound."""
    tangle = nh.MeshBuilder()
    centers = [Vector((0, 0, 0))]
    for _ in range(LOBES - 1):
        a = rng.uniform(0, math.tau)
        r = rng.uniform(0.15, 0.55)
        centers.append(Vector((math.cos(a) * r, math.sin(a) * r, rng.uniform(-0.05, 0.15))))
    for c in centers:
        s = rng.uniform(0.55, 0.85)
        rx, ry, rz = DOME_RX * s, DOME_RY * s, DOME_RZ * s * rng.uniform(0.85, 1.1)

        def deform(n, seed=rng.random() * 100):
            return 1.0 + 0.10 * noise.noise(n * 2.3 + Vector((seed, seed * 1.7, seed * 0.6)))

        bm = nh.ellipsoid(tuple(c), (rx, ry, max(0.05, rz)), subdivisions=3, deform=deform)
        # clip off anything that would dip below the seabed
        for v in bm.verts:
            if v.co.z < 0.0:
                v.co.z = 0.0
        bm.normal_update()
        tangle.add(bm, SAND)
    fused = tangle.fuse(voxel=0.05, smooth=5, smooth_factor=0.5, max_tris=6000)
    return fused


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()

    fused = make_mound(rng)

    def mound_color(co, n):
        c = nh.lerp(SAND_BASE, SAND_DEEP, nh.smoothstep(0.02, 0.18, co.z))
        g = noise.noise(co * 9.0)
        return tuple(max(0.0, min(1.0, k * (1.0 + 0.04 * g))) for k in c)

    mb.add(fused, mound_color)

    # a frill of short branching tubelets rooted all over the mound, a few forking once
    bounds_r = max(DOME_RX, DOME_RY)
    for d in _fibonacci_dome(TUBELETS, rng):
        base = Vector((d.x * DOME_RX, d.y * DOME_RY, d.z * DOME_RZ))
        if base.z < 0.03 and rng.random() < 0.5:
            continue  # thin the fringe right at the base
        out = Vector((d.x, d.y, max(0.25, d.z))).normalized()
        length = rng.uniform(0.06, 0.13)
        p1 = base + out * length * 0.55 + Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
        tip = base + out * length
        r0 = rng.uniform(0.012, 0.02)
        mb.add(nh.tube([base, p1, tip], [r0, r0 * 0.7, r0 * 0.3], sides=5), SAND)
        if rng.random() < 0.35:
            side = (out + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.0, 0.4)))).normalized()
            stip = p1 + side * length * 0.5
            mb.add(nh.tube([p1, stip], [r0 * 0.6, 0.0], sides=4), SAND)

    # scattered dark pore dimples directly on the mound surface
    for _ in range(90):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.1, 1.0))).normalized()
        p = Vector((d.x * DOME_RX, d.y * DOME_RY, abs(d.z) * DOME_RZ))
        if p.length < 0.1:
            continue
        r = rng.uniform(0.015, 0.03)
        mb.add(nh.ellipsoid(tuple(p * 0.97), (r, r, r * 0.6), subdivisions=1), PORE)

    obj = mb.to_object("Syringammina", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Syringammina", background=(0.02, 0.07, 0.10), views=((25, 25), (-130, 20), (0, 75)))

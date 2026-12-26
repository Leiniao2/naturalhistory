"""
Procedural giant siphonophore (Praya dubia) for the map (Drift style).

A colonial hydrozoan built as a thread-thin chain: two paired translucent swimming bells
(nectophores) at the front pulse to tow the whole colony, trailing a very long, slender stem
lined with small feeding zooids (gastrozooids) and fine stinging tentacles that hang and trail
off to the sides. Pale blue-white nectophores and stem, deeper blue zooids, near-transparent
tentacles.
Pivot at the body centre. Faces -Y (the nectophores lead).

Usage:
  blender --background --python tools/blender/praya_dubia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantSiphonophore.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 33
STEM_LEN = 2.6          # along +Y from the nectophores
NECTO_R = (0.10, 0.075)
ZOOID_COUNT = 26
TENT_COUNT = 14

NECTO_COL = (0.78, 0.88, 0.95)
NECTO_EDGE = (0.90, 0.96, 1.00)
STEM_COL = (0.70, 0.80, 0.90)
ZOOID_COL = (0.32, 0.48, 0.76)
ZOOID_TIP = (0.55, 0.68, 0.90)
TENT_COL = (0.55, 0.68, 0.88)
TENT_TIP = (0.78, 0.86, 0.96)


def nectophore(center, r, flip=1.0):
    """A bell-shaped swimming zooid: a short lathed cone, open end trailing (+Y)."""
    prof = [(0.0, -r * 1.1), (r * 0.5, -r * 0.6), (r, -r * 0.1), (r * 0.9, r * 0.15), (r * 0.55, r * 0.3), (0.0, r * 0.35)]
    bm = bmesh.new()
    segs = 16
    rings = []
    top = bm.verts.new((center.x, center.y + prof[0][1], center.z))
    bottom = bm.verts.new((center.x, center.y + prof[-1][1], center.z))
    for rr, yy in prof[1:-1]:
        ring = []
        for k in range(segs):
            a = k / segs * math.tau
            ring.append(bm.verts.new((center.x + math.cos(a) * rr * flip, center.y + yy, center.z + math.sin(a) * rr)))
        rings.append(ring)
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new([top, rings[0][j], rings[0][k]])
        bm.faces.new([bottom, rings[-1][k], rings[-1][j]])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        return nh.lerp(NECTO_COL, NECTO_EDGE, max(0.0, n.y) * 0.6)

    return bm, color


def stem():
    pts, radii = [], []
    n = 60
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((0.02 * math.sin(t * 6.0), t * STEM_LEN, 0.015 * math.sin(t * 4.0))))
        radii.append(0.009 * (1.0 - 0.5 * t) + 0.003)
    bm = nh.tube(pts, radii, sides=6)
    return bm, STEM_COL


def gastrozooid(rng, y):
    x = 0.02 * math.sin(y * 6.0 / STEM_LEN * math.tau * 0.5)
    side = rng.choice([-1, 1])
    base = Vector((x, y, 0.0)) + Vector((side * 0.012, 0, 0))
    length = rng.uniform(0.03, 0.06)
    pts = [base, base + Vector((side * 0.02, 0.0, -length * 0.5)), base + Vector((side * 0.03, 0.0, -length))]
    r = rng.uniform(0.006, 0.010)
    bm = nh.tube(pts, [r, r * 0.8, r * 0.3], sides=6)

    def color(co, n):
        return nh.lerp(ZOOID_COL, ZOOID_TIP, nh.smoothstep(base.z, base.z - length, co.z))

    return bm, color


def trailing_tentacle(rng, y):
    x = 0.02 * math.sin(y * 6.0 / STEM_LEN * math.tau * 0.5)
    side = rng.choice([-1, 1])
    base = Vector((x + side * 0.01, y, -0.005))
    length = rng.uniform(0.25, 0.65)
    phase = rng.uniform(0, math.tau)
    pts, radii = [], []
    steps = 14
    for s in range(steps + 1):
        t = s / steps
        coil = 0.02 * (0.3 + 0.7 * t)
        ang = phase + t * 2.2 * math.tau
        pts.append(base + Vector((side * 0.01 + math.cos(ang) * coil, 0.0, -length * t)))
        radii.append(0.0025 * (1.0 - 0.85 * t) + 0.0006)
    bm = nh.tube(pts, radii, sides=4, cap_start=False)

    def color(co, n):
        return nh.lerp(TENT_COL, TENT_TIP, min(1.0, (base.z - co.z) / length))

    return bm, color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(*nectophore(Vector((-0.07, 0.0, 0.0)), NECTO_R[0], flip=1.0))
    mb.add(*nectophore(Vector((0.07, 0.015, 0.0)), NECTO_R[1], flip=1.0))
    mb.add(*stem())
    for i in range(ZOOID_COUNT):
        y = 0.25 + (i / ZOOID_COUNT) * (STEM_LEN - 0.3)
        mb.add(*gastrozooid(rng, y))
    for i in range(TENT_COUNT):
        y = 0.35 + (i / TENT_COUNT) * (STEM_LEN - 0.45)
        mb.add(*trailing_tentacle(rng, y))
    obj = mb.to_object("GiantSiphonophore", roughness=0.25)
    # pivot at the body centre
    ys = [v.co.y for v in obj.data.vertices]
    mid = (min(ys) + max(ys)) / 2
    for v in obj.data.vertices:
        v.co.y -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "GiantSiphonophore", background=(0.01, 0.04, 0.10), views=((20, 10), (90, 5), (0, 60)))

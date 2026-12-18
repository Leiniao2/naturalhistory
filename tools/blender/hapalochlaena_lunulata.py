"""
Procedural greater blue-ringed octopus (Hapalochlaena lunulata, shallow Indo-Pacific reefs)
for the map.

A small octopus, about 10 cm across the arms (mantle about 4-5 cm): a smooth, rounded,
egg-shaped mantle, a short head with raised eyes, and eight fairly short arms (about twice
the mantle length) webbed at the base. Skin sandy ochre-yellow, mottled browner, covered
with about sixty large rings - an iridescent electric-blue ring round a dark brown centre,
outlined in black - big on the mantle and head, smaller and closer down the arms. Pale
undersides with cream suckers.

The rings are real geometry: each is an annulus laid onto the fused skin (projected onto
the surface and lifted a hair along its normal), so they stay crisp at the map's size and
through the LODs; the dark centre of each ring is painted into the skin under it.

Shown crawling with its arms spread and curling. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/hapalochlaena_lunulata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HapalochlaenaLunulata.fbx
"""

import math
import random
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

SKIN = (0.90, 0.71, 0.25)      # sandy ochre-yellow
MOTTLE = (0.70, 0.50, 0.17)
CENTRE = (0.32, 0.22, 0.08)    # dark brown ring centre
BLUE = (0.08, 0.38, 1.00)      # electric blue
RIM = (0.03, 0.04, 0.10)
UNDER = (0.92, 0.82, 0.60)
SUCKER = (0.97, 0.92, 0.80)


def arm_points(k):
    """Arm k of 8: leaves the arm crown, spreads over the bottom and curls at the tip."""
    a = (k + 0.5) / 8 * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    side = Vector((-d.y, d.x, 0))
    curl = 1 if k % 2 else -1
    length = 0.50 if d.y < 0 else 0.44
    pts, radii = [], []
    n = 20
    for i in range(n):
        t = i / (n - 1)
        r = 0.09 + length * t
        bend = side * curl * (0.12 * t * t + 0.03 * math.sin(t * 4 + k))
        z = -0.07 - 0.03 * math.sin(t * math.pi * 0.7) + 0.06 * nh.smoothstep(0.7, 1.0, t)
        p = d * r + bend + Vector((0, -0.03, z))
        if t > 0.78:  # the tip curls up and over
            u = (t - 0.78) / 0.22
            p += -d * 0.05 * u * u + side * curl * 0.03 * u + Vector((0, 0, 0.03 * u))
        pts.append(tuple(p))
        radii.append(0.042 * (1 - t) ** 1.1 + 0.003)
    radii[-1] = 0.0
    return pts, radii


def ring_size(co):
    """Ring radius at a point: big on the mantle and head, shrinking down the arms."""
    r = math.hypot(co.x, co.y + 0.03)
    if co.z > -0.03 and r < 0.17:
        return 0.036
    t = max(0.0, min(1.0, (r - 0.12) / 0.48))
    return 0.026 * (1.0 - 0.55 * t)


def place_rings(fused, seed=7):
    """Poisson-disc ring centres over the upper and outer skin."""
    rnd = random.Random(seed)
    verts = [v for v in fused.verts if v.normal.z > -0.35]
    rnd.shuffle(verts)
    centres = []
    cell = 0.03
    grid = {}
    for v in verts:
        co = v.co.copy()
        R = ring_size(co)
        key = (int(co.x // cell), int(co.y // cell), int(co.z // cell))
        ok = True
        reach = int(0.1 // cell) + 1
        for dx in range(-reach, reach + 1):
            for dy in range(-reach, reach + 1):
                for dz in range(-reach, reach + 1):
                    for c, cr in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if (c - co).length < (R + cr) * 1.12:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            centres.append((co, v.normal.copy(), R))
            grid.setdefault(key, []).append((co, R))
    return centres


def skin_color(centres_kd, centres):
    def fn(co, n):
        c = SKIN
        w = noise.noise(Vector(co) * 14.0)
        c = nh.lerp(c, MOTTLE, 0.5 * nh.smoothstep(0.1, 0.6, w))
        _co, idx, dist = centres_kd.find(co)
        if idx is not None and dist < centres[idx][2] * 0.62:
            c = CENTRE
        if n.z < -0.45 and co.z < -0.04:   # pale undersides of the arms with sucker rows
            s = 0.5 + 0.5 * math.sin(math.hypot(co.x, co.y) * 150.0)
            c = nh.lerp(UNDER, SUCKER, nh.smoothstep(0.4, 0.8, s))
        return c
    return fn


def ring_decal(tree, centre, normal, R, segs=12):
    """A blue annulus with a black outer rim, projected onto the skin."""
    n = normal.normalized()
    t = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    b = n.cross(t)
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    loops = []
    for frac, c in ((0.58, BLUE), (0.84, BLUE), (1.0, RIM)):
        loop = []
        for k in range(segs):
            a = k / segs * math.tau
            p = centre + (t * math.cos(a) + b * math.sin(a)) * R * frac
            hit, hn, _i, _d = tree.find_nearest(p)
            if hit is None:
                hit, hn = p, n
            loop.append((bm.verts.new(hit + hn.normalized() * 0.0025), c))
        loops.append(loop)
    for a, b2 in zip(loops, loops[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            f = bm.faces.new([a[k][0], a[j][0], b2[j][0], b2[k][0]])
            for l in f.loops:
                c = next(cc for vv, cc in a + b2 if vv is l.vert)
                l[col] = (*c, 1.0)
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    return bm


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    # smooth egg-shaped mantle rising behind the head
    parts.add(nh.ellipsoid((0, 0.10, 0.10), (0.13, 0.16, 0.14), subdivisions=4), grey)
    parts.add(nh.ellipsoid((0, -0.03, 0.0), (0.11, 0.10, 0.08), subdivisions=3), grey)       # head
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.07, -0.05, 0.05), (0.04, 0.04, 0.04), subdivisions=3), grey)  # eye bulges
    parts.add(nh.ellipsoid((0, -0.03, -0.07), (0.18, 0.18, 0.035), subdivisions=3), grey)    # web
    for k in range(8):
        pts, radii = arm_points(k)
        parts.add(nh.tube(pts, radii, sides=10, cap_start=False), grey)
    fused = parts.fuse(voxel=0.009, smooth=5, smooth_factor=0.5, max_tris=11000)
    fused.normal_update()

    centres = place_rings(fused)
    kd = KDTree(len(centres))
    for i, (c, _n, _r) in enumerate(centres):
        kd.insert(c, i)
    kd.balance()
    tree = BVHTree.FromBMesh(fused)
    decals = [ring_decal(tree, c, n, R) for c, n, R in centres]

    mb = nh.MeshBuilder()
    mb.add(fused, color=skin_color(kd, centres))
    for d in decals:
        mb.add(d, color=None)
    for sx in (-1, 1):
        at = Vector((sx * 0.095, -0.065, 0.075))
        nh.eye(mb, at, (sx * 0.8, -0.4, 0.45), 0.018, SKIN, iris=(0.85, 0.75, 0.40))
    print(f"{len(centres)} rings")
    obj = mb.to_object("HapalochlaenaLunulata", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "HapalochlaenaLunulata", background=(0.05, 0.16, 0.22), views=((35, 30), (-90, 8), (0, 85)))

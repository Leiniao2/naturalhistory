"""
Procedural Bohadschia argus (leopard sea cucumber / eyed sea cucumber, Indo-Pacific reefs,
about 40 cm long) for map colonies.

A thick, soft sausage of a body: a high rounded back, a broad flattened sole (cream, stippled
with tiny tube feet) and gently tapered, blunt ends. At the front end, turned down to the sand,
the mouth ringed by twenty short stubby peltate tentacles (a stalk ending in a flat disc); at
the rear the anus. The pale cream-beige skin is slightly bumpy and densely covered, back and
flanks, with the species' "eye spots": dark brown rings round a pale yellowish centre, a few
with a small dark pupil. All colour is per-vertex, so the body is a dense ring/segment grid
(not a voxel fuse) so the ring spots stay crisp. Faces -Y, pivot on the seabed (lowest point
of the sole at z = 0).

Usage:
  blender --background --python tools/blender/bohadschia_argus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BohadschiaArgus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "BohadschiaArgus"

SKIN = (0.80, 0.70, 0.52)       # cream-beige back
SKIN_DARK = (0.62, 0.50, 0.34)  # light-brown mottling
SOLE = (0.88, 0.82, 0.70)       # pale sole
FOOT = (0.70, 0.60, 0.48)       # tube-feet stipple
RING = (0.24, 0.14, 0.07)       # dark-brown eye-spot ring
EYE = (0.96, 0.88, 0.62)        # pale yellowish centre
PUPIL = (0.36, 0.22, 0.10)
SPECK = (0.38, 0.25, 0.14)       # small plain dots between the eyes
HALO = (0.90, 0.84, 0.68)
TENT = (0.56, 0.48, 0.38)
TENT_DISC = (0.66, 0.58, 0.46)
MOUTH = (0.20, 0.13, 0.09)

L = 1.6           # body length (y)
W = 0.23          # half-width at mid-body
H_TOP = 0.19      # back above the centreline
H_BOT = 0.075     # sole below the centreline
RINGS, SIDES = 104, 96


def profile(u):
    """Cross-section scale along the body, u in [-1 (front), 1 (rear)]: blunt superellipse ends."""
    p = 2.6
    return max(0.0, 1.0 - abs(u) ** p) ** (1.0 / p)


def centre_z(u):
    # the front end bends down toward the sand (mouth on the bottom), the rear slightly up
    return H_BOT - 0.05 * nh.smoothstep(0.55, 1.0, -u) + 0.015 * nh.smoothstep(0.6, 1.0, u)


def section(u, theta):
    """Point on the body surface at length u and angle theta (0 = top, increasing toward +x)."""
    f = profile(u)
    s, c = math.sin(theta), math.cos(theta)
    width = W * (1.0 + 0.04 * math.sin(u * 2.2))  # slightly fatter behind the middle
    if c >= 0:  # back and upper flanks: a high dome
        x = width * s
        z = H_TOP * c
    else:       # lower flanks bulge out, sole flat
        x = width * math.copysign(abs(s) ** 0.55, s)
        z = -H_BOT * abs(c) ** 0.35
    # ends: the section shrinks toward a rounded point; the flat sole rounds off there
    fz = f ** 0.8
    return Vector((x * f, u * L / 2, centre_z(u) + z * fz))


def ring_params():
    """u values at (roughly) uniform arc length along the top meridian, so the ends aren't sparse."""
    fine = [-1 + 2 * i / 4000 for i in range(4001)]
    pts = [section(u, 0.0) for u in fine]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, j = [], 0
    for k in range(1, RINGS):
        target = acc[-1] * k / RINGS
        while acc[j + 1] < target:
            j += 1
        t = (target - acc[j]) / max(acc[j + 1] - acc[j], 1e-9)
        out.append(fine[j] + (fine[j + 1] - fine[j]) * t)
    return out


def body_mesh():
    bm = bmesh.new()
    us = ring_params()
    rings = []
    for u in us:
        rings.append([bm.verts.new(section(u, k / SIDES * math.tau)) for k in range(SIDES)])
    front = bm.verts.new(section(-1.0, 0.0))
    rear = bm.verts.new(section(1.0, 0.0))
    for a, b in zip(rings, rings[1:]):
        for k in range(SIDES):
            j = (k + 1) % SIDES
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for k in range(SIDES):
        j = (k + 1) % SIDES
        bm.faces.new([front, rings[0][j], rings[0][k]])
        bm.faces.new([rear, rings[-1][k], rings[-1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    # slightly bumpy skin (low warts on the back), tiny tube-feet pimples on the sole
    for v in bm.verts:
        n = v.normal
        if n.z > -0.55:
            d = 0.007 * max(0.0, noise.noise(v.co * 26.0)) + 0.003 * noise.noise(v.co * 60.0)
        else:
            d = 0.0025 * max(0.0, noise.noise(v.co * 90.0))
        v.co += n * d
    return bm


def spots(bm, rng):
    """Dart-throws eye-spot centres (point, radius, has_pupil) over the back and flanks."""
    bm.normal_update()
    cand = [(v.co.copy(), v.normal.copy()) for v in bm.verts if v.normal.z > -0.35]
    rng.shuffle(cand)
    placed = []
    # big spots first, then smaller ones filling the gaps between them
    for lo, hi, gap in ((0.044, 0.062, 1.12), (0.026, 0.036, 1.04)):
        for co, n in cand:
            if abs(co.y) > L / 2 * 0.95:
                continue
            r = rng.uniform(lo, hi) * (0.75 if n.z < 0.1 else 1.0)
            if all((p - co).length >= (pr + r) * gap for (p, pr, _) in placed):
                placed.append((co, r, rng.random() < 0.35))
    kd = KDTree(len(placed))
    for i, (p, _, _) in enumerate(placed):
        kd.insert(p, i)
    kd.balance()
    return placed, kd


def body_colour(placed, kd):
    def fn(co, n):
        co = Vector(co)
        m = noise.noise(co * 7.0) * 0.5 + 0.5
        base = nh.lerp(SKIN, SKIN_DARK, 0.55 * nh.smoothstep(0.45, 0.85, m))
        base = nh.lerp(base, SKIN_DARK, 0.4 * nh.smoothstep(0.35, 0.6, noise.noise(co * 30.0)))
        sole_k = nh.smoothstep(-0.45, -0.75, n.z)
        sole = SOLE
        if noise.noise(co * 110.0) > 0.25:
            sole = nh.lerp(SOLE, FOOT, 0.7)
        col = base
        near = [(dist / placed[idx][1], idx) for (_p, idx, dist) in kd.find_n(co, 4)]
        d, idx = min(near) if near else (9.0, 0)
        if d < 1.25:
            pupil = placed[idx][2]
            if placed[idx][1] < 0.041:  # the small ones between the eyes: plain brown dots
                return nh.lerp(nh.lerp(SPECK, base, nh.smoothstep(0.45, 0.9, d)), sole, sole_k)
            # smooth bands (vertex colours are sampled per vertex: hard steps look pixelated)
            c = nh.lerp(EYE, RING, nh.smoothstep(0.34, 0.6, d))
            if pupil:
                c = nh.lerp(PUPIL, c, nh.smoothstep(0.08, 0.26, d))
            c = nh.lerp(c, HALO, nh.smoothstep(0.86, 1.06, d))
            c = nh.lerp(c, base, nh.smoothstep(1.02, 1.25, d))
            col = c
        return nh.lerp(col, sole, sole_k)
    return fn


def tentacles(mb):
    """The mouth at the front end, turned down, and its ring of short peltate tentacles."""
    tip = section(-1.0, 0.0)
    axis = Vector((0, -0.55, -1.0)).normalized()   # the mouth faces down and forward
    mouth = tip + Vector((0, 0.035, -0.03))
    side = Vector((1, 0, 0))
    up = axis.cross(side).normalized()
    mb.add(nh.ellipsoid(tuple(mouth + axis * 0.004), (0.05, 0.04, 0.028), subdivisions=2), MOUTH)
    n = 20
    for k in range(n):
        a = k / n * math.tau
        radial = side * math.cos(a) + up * math.sin(a)
        root = mouth + radial * 0.05 - axis * 0.012
        out = (axis * 0.8 + radial * 0.6).normalized()
        ln = 0.05 + 0.008 * math.sin(k * 1.7)
        pts = [root, root + out * ln * 0.5, root + out * ln]
        mb.add(nh.tube(pts, [0.011, 0.009, 0.008], sides=6), TENT)
        disc_c = root + out * ln
        # peltate tip: a flat disc across the stalk
        rot = out.to_track_quat("Z", "Y").to_matrix()
        mb.add(nh.ellipsoid(tuple(disc_c), (0.02, 0.02, 0.008), subdivisions=2, rotation=rot), TENT_DISC)


def anus(mb):
    tip = section(1.0, 0.0)
    mb.add(nh.ellipsoid(tuple(tip + Vector((0, -0.006, 0.0))), (0.026, 0.014, 0.022), subdivisions=2), MOUTH)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    body = body_mesh()
    placed, kd = spots(body, rng)
    mb.add(body, body_colour(placed, kd))
    tentacles(mb)
    anus(mb)
    obj = mb.to_object(NAME, roughness=0.55)
    # pivot on the sole; tentacle discs that would poke under the sand rest flat on it instead
    for v in obj.data.vertices:
        v.co.z = max(v.co.z, 0.002)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.62, 0.56, 0.44),
           views=((35, 25), (-90, 8), (0, 75), (150, 30)))

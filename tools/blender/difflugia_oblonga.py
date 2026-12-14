"""
Procedural low-poly Difflugia oblonga (testate amoeba, Arcellinida) for colony instancing.

A pear/flask-shaped test (shell) lying along Y: a rounded oblong body (fundus at +Y) narrowing
to a neck with a round aperture at the -Y end, the test agglutinated from cemented mineral
grains. The smooth test is painted as a mosaic of grains (grey, tan, ochre, pale quartz,
rust) in dark cement, then ~200 lumpy polyhedral grains and a few flat diatom fragments are
stuck half-sunk on its surface and everything is fused into one lumpy shell. Inside the
aperture the pale granular cell shows, and a few long, blunt, finger-like lobopodia reach out
forward and down onto the substrate. The test is tilted slightly aperture-down, the way it
crawls. Colour is in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/difflugia_oblonga.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Difflugia.fbx
About 1.9 units long (test ~1.45 + pseudopods), aperture and pseudopods toward -Y.
Pivot at the centre (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

import nh_model as nh  # noqa: E402

SEED = 7
TILT = math.radians(12)   # aperture end down
SHELL_TRIS = 1800
SEGMENTS = 48             # lathe segments round the axis (before fusing)

# Outer profile (y, r): fundus at +Y down the body, into the neck, flared lip; then the lip
# rolls into the aperture and the cell surface closes the solid a little way inside.
PROFILE = [   # pyriform: an oblong body tapering gradually into a broad neck (aperture ~0.45 of the width)
    (0.66, 0.0), (0.645, 0.095), (0.60, 0.195), (0.52, 0.28), (0.40, 0.34), (0.24, 0.37),
    (0.06, 0.37), (-0.12, 0.345), (-0.28, 0.30), (-0.42, 0.25), (-0.55, 0.208), (-0.66, 0.183),
    (-0.75, 0.172), (-0.80, 0.186), (-0.825, 0.18), (-0.835, 0.16), (-0.825, 0.137),
    (-0.80, 0.13), (-0.76, 0.125), (-0.745, 0.09), (-0.74, 0.045), (-0.738, 0.0),
]
CELL_Y = -0.75            # profile points nearer the aperture than this (and inside) are cell

CEMENT = (0.20, 0.17, 0.13)
GRAINS = [
    ((0.56, 0.55, 0.51), 3),   # grey
    ((0.36, 0.35, 0.33), 2),   # dark grey
    ((0.68, 0.58, 0.42), 3),   # tan
    ((0.74, 0.50, 0.20), 2),   # ochre
    ((0.88, 0.86, 0.80), 1),   # pale quartz
    ((0.52, 0.35, 0.21), 1),   # rust
    ((0.52, 0.54, 0.46), 1),   # greenish grey
]
DIATOM = (0.82, 0.84, 0.78)
CELL = (0.86, 0.84, 0.74)
CELL_GRAIN = (0.68, 0.66, 0.56)
POD = (0.95, 0.92, 0.82)        # hyaline tip
POD_BASE = (0.82, 0.78, 0.64)   # granular base


def pick_grain(rng):
    total = sum(w for _, w in GRAINS)
    x = rng.uniform(0, total)
    for c, w in GRAINS:
        x -= w
        if x <= 0:
            return c
    return GRAINS[0][0]


def vary(c, rng, amt=0.08):
    k = 1.0 + rng.uniform(-amt, amt)
    return tuple(min(1.0, max(0.0, x * k + rng.uniform(-0.02, 0.02))) for x in c)


def resample(pts, n):
    """Catmull-Rom through the profile, resampled evenly by arc length."""
    P = [Vector((y, r)) for y, r in pts]
    dense = []
    for i in range(len(P) - 1):
        p0, p1, p2 = P[max(i - 1, 0)], P[i], P[i + 1]
        p3 = P[min(i + 2, len(P) - 1)]
        for k in range(20):
            t = k / 20
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(P[-1])
    acc = [0.0]
    for a, b in zip(dense, dense[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n + 1):
        target = acc[-1] * i / n
        while j < len(dense) - 2 and acc[j + 1] < target:
            j += 1
        t = (target - acc[j]) / max(acc[j + 1] - acc[j], 1e-9)
        out.append(dense[j].lerp(dense[j + 1], t))
    out[0].y, out[-1].y = 0.0, 0.0
    return [(p.x, max(p.y, 0.0)) for p in out]


def lathe(profile):
    """Closed surface of revolution around the Y axis."""
    bm = bmesh.new()
    rings = []
    for y, r in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0.0, y, 0.0))])
            continue
        rings.append([bm.verts.new((math.cos(a) * r, y, math.sin(a) * r))
                      for a in (k / SEGMENTS * math.tau for k in range(SEGMENTS))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(SEGMENTS):
                bm.faces.new([a[0], b[k], b[(k + 1) % SEGMENTS]])
        elif len(b) == 1:
            for k in range(SEGMENTS):
                bm.faces.new([a[k], a[(k + 1) % SEGMENTS], b[0]])
        else:
            for k in range(SEGMENTS):
                j = (k + 1) % SEGMENTS
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def outer_points(profile):
    """(position, outward normal) samples spread evenly over the outer test wall."""
    tip = min(range(len(profile)), key=lambda i: profile[i][0])  # the lip's leading edge
    outer = profile[:tip + 1]
    out = []
    for (y0, r0), (y1, r1) in zip(outer, outer[1:]):
        seg = math.hypot(y1 - y0, r1 - r0)
        rm = (r0 + r1) / 2
        n = Vector((r1 - r0, -(y1 - y0))).normalized()  # (dy-ish, dr) of the outward normal in (y, r)
        out.append(((y0 + y1) / 2, rm, seg * rm * math.tau, n))
    return out


def sample_surface(rng, bands):
    total = sum(b[2] for b in bands)
    x = rng.uniform(0, total)
    for y, r, area, n in bands:
        x -= area
        if x <= 0:
            break
    a = rng.uniform(0, math.tau)
    radial = Vector((math.cos(a), 0.0, math.sin(a)))
    pos = radial * r + Vector((0, y, 0))
    normal = (radial * n.y + Vector((0, n.x, 0))).normalized()
    return pos, normal


def grain(rng, pos, normal, size, flat, colour, plate=False):
    """A lumpy polyhedron lying on the surface at pos, flattened along the normal."""
    if plate:  # diatom fragment: thin elongated plate
        radii = (size * rng.uniform(1.8, 2.6), size * 0.75, size * 0.22)
    else:
        radii = (size * rng.uniform(0.8, 1.25), size * rng.uniform(0.8, 1.25), size * flat)
    bm = nh.ellipsoid((0, 0, 0), radii, subdivisions=1 if size > 0.05 or plate else 0)
    for v in bm.verts:
        v.co *= rng.uniform(0.82, 1.12)
    # orient: local Z along the surface normal, random spin around it
    rot = normal.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
    nh.transform(bm, Matrix.Translation(pos) @ rot)
    return bm, colour


def make_shell(rng):
    profile = resample(PROFILE, 70)
    bands = outer_points(profile)

    # mosaic of small grains painted over the smooth test, in dark cement
    seeds = [sample_surface(rng, bands)[0] for _ in range(520)]
    kd = KDTree(len(seeds))
    for i, p in enumerate(seeds):
        kd.insert(p, i)
    kd.balance()
    seed_col = [vary(pick_grain(rng), rng) for _ in seeds]

    def colour(co, _n):
        r = math.hypot(co.x, co.z)
        if co.y < CELL_Y and r < 0.11:
            g = nh.smoothstep(0.2, 0.6, noise.noise(co * 40.0))
            return nh.lerp(CELL, CELL_GRAIN, g * 0.7)
        (p1, i1, d1), (p2, i2, d2) = kd.find_n(co, 2)
        edge = nh.smoothstep(0.0, 0.018, d2 - d1)  # cement in the cracks between grains
        return nh.lerp(CEMENT, seed_col[i1], 0.25 + 0.75 * edge)

    mb = nh.MeshBuilder()
    mb.add(lathe(profile), colour)

    # grains stuck on the test: many small, some medium, a few large; plus diatom plates
    for k in range(200):
        pos, n = sample_surface(rng, bands)
        u = rng.random()
        size = 0.035 + 0.02 * u if u < 0.7 else (0.055 + 0.02 * rng.random() if u < 0.95 else 0.075 + 0.02 * rng.random())
        mb.add(*grain(rng, pos, n, size, rng.uniform(0.4, 0.6), vary(pick_grain(rng), rng, 0.12)))
    for k in range(9):
        pos, n = sample_surface(rng, bands)
        if pos.y < -0.6:
            continue
        mb.add(*grain(rng, pos, n, rng.uniform(0.05, 0.07), 0.2, vary(DIATOM, rng), plate=True))
    # pale cytoplasm plug filling the aperture
    mb.add(nh.ellipsoid((0, -0.76, 0), (0.105, 0.06, 0.105), subdivisions=2), CELL)

    return mb.fuse(voxel=0.014, smooth=2, smooth_factor=0.4, max_tris=SHELL_TRIS)


def lobopod(rng, start, direction, length, radius):
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    wig = rng.uniform(0, 3)
    pts, radii = [], []
    for k in range(7):
        t = k / 6
        p = Vector(start) + d * (length * t) + side * 0.03 * math.sin(t * 3.5 + wig) \
            + Vector((0, 0, -0.10 * t * t))  # tips sag onto the substrate
        pts.append(p)
        radii.append(radius * (1.25 - 0.3 * t + 0.07 * math.sin(t * 8.0 + wig)))
    body = nh.tube(pts, radii, sides=9, cap_start=False, cap_end=False)
    tip = nh.uv_ellipsoid(tuple(pts[-1]), (radii[-1],) * 3, segments=9, rings=6)
    return body, tip, pts[0], length


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()
    mb.add(make_shell(rng))

    # long, blunt, finger-like lobopodia out of the aperture, forward (-Y) and down
    for ang, spread, length, rad in ((55, 0.45, 0.62, 0.064), (150, 0.60, 0.52, 0.058),
                                     (245, 0.35, 0.50, 0.060), (330, 0.65, 0.58, 0.056)):
        a = math.radians(ang + rng.uniform(-10, 10))
        out = Vector((math.cos(a), 0.0, math.sin(a)))
        start = Vector((0, -0.76, 0)) + out * 0.04
        d = Vector((0, -1, 0)) + out * spread + Vector((0, 0, -0.15))
        body, tip, base, ln = lobopod(rng, start, d, length, rad)

        def col(co, _n, base=base, ln=ln):
            t = nh.smoothstep(0.0, ln, (co - base).length)
            g = nh.smoothstep(0.3, 0.7, noise.noise(co * 35.0)) * (1 - t)
            return nh.lerp(nh.lerp(POD_BASE, POD, t), CELL_GRAIN, g * 0.5)

        mb.add(body, col)
        mb.add(tip, POD)

    obj = mb.to_object("Difflugia", roughness=0.7)
    rot = Matrix.Rotation(TILT, 3, "X")  # aperture end down
    for v in obj.data.vertices:
        v.co = rot @ v.co
    lo = [min(v.co[a] for v in obj.data.vertices) for a in range(3)]
    hi = [max(v.co[a] for v in obj.data.vertices) for a in range(3)]
    for v in obj.data.vertices:
        for a in range(3):
            v.co[a] -= (lo[a] + hi[a]) / 2
    return obj


if __name__ == "__main__":
    nh.run(build, "Difflugia", views=((55, 20), (90, 5), (-20, 35)))

"""Procedural spotted seahorse (Hippocampus kuda), about 17 cm tall: swims upright. The head is
set at nearly a right angle to the deep, compressed trunk, like a horse's, with a long tube snout
ending in a small toothless mouth, a low rounded coronet on the crown and eyes on the sides. The
trunk is built of bony rings, its front (the male's brood pouch) bulging forward; it narrows
into a long square-ringed prehensile tail that curls forward under the body. Small fan dorsal
fin on the back, tiny pectoral fins behind the head, no tail fin. Golden yellow (kuda may also be
black or sandy), with darker ring lines, fine dark speckles and a few white spots.
Output: Assets/Resources/Models/Species/HippocampusKuda.fbx (Swim: pivot at the body centre,
facing -Y, upright)."""
import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_fish as fish  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_vg_fish as vg  # noqa: E402

GOLD = (0.86, 0.64, 0.16)
OCHRE = (0.58, 0.38, 0.09)
PALE = (0.93, 0.80, 0.42)
SPECK = (0.30, 0.20, 0.07)
WHITE = (0.96, 0.94, 0.86)
FIN = (0.92, 0.80, 0.48)

# centreline of the trunk and tail in side view: (y, z, half depth in the side plane, half width)
SPINE = [
    (0.035, 0.365, 0.044, 0.034),
    (0.010, 0.300, 0.062, 0.044),
    (-0.012, 0.220, 0.080, 0.052),
    (-0.016, 0.135, 0.083, 0.053),
    (-0.004, 0.055, 0.068, 0.046),
    (0.020, -0.020, 0.048, 0.037),
    (0.038, -0.110, 0.035, 0.030),
    (0.046, -0.210, 0.028, 0.025),
    (0.044, -0.300, 0.023, 0.021),
    (0.025, -0.380, 0.019, 0.018),
    (-0.020, -0.430, 0.016, 0.015),
    (-0.075, -0.425, 0.013, 0.013),
    (-0.105, -0.380, 0.011, 0.011),
    (-0.095, -0.330, 0.009, 0.009),
    (-0.062, -0.318, 0.007, 0.007),
    (-0.045, -0.345, 0.004, 0.004),
]


def spine_at(t):
    """Catmull-Rom through SPINE at t in 0..1."""
    pts = [(i / (len(SPINE) - 1), p) for i, p in enumerate(SPINE)]
    return tuple(vg.curve([(s, p[k]) for s, p in pts], t) for k in range(4))


def skin(arc, co, front):
    """Gold, a darker line at each bony ring, fine speckles, a few white spots, paler pouch."""
    col = GOLD
    if front > 0.4 and co.z > -0.05 and co.z < 0.30:
        col = nh.lerp(col, PALE, 0.35 * (front - 0.4) / 0.6)
    if 0.62 < (arc / 0.030) % 1.0 < 0.92:
        col = nh.lerp(col, OCHRE, 0.6)
    n = vg.blotch(co, 120.0, 4.0)
    if n > 0.70:
        col = SPECK
    elif vg.blotch(co, 60.0, 11.0) > 0.80:
        col = WHITE
    return col


def trunk_and_tail():
    bm = bmesh.new()
    col_of = {}
    n_st, ring = 220, 18
    samples = [spine_at(i / n_st) for i in range(n_st + 1)]
    arcs = [0.0]
    for a, b in zip(samples, samples[1:]):
        arcs.append(arcs[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    rings = []
    for i, (y, z, d, w) in enumerate(samples):
        a0 = samples[max(i - 1, 0)]
        a1 = samples[min(i + 1, n_st)]
        ty, tz = a1[0] - a0[0], a1[1] - a0[1]
        L = math.hypot(ty, tz) or 1.0
        ny, nz = -tz / L, ty / L          # in-plane normal (the tangent turned a quarter, no flips)
        rv = []
        for k in range(ring):
            a = k / ring * math.tau
            c, s = math.cos(a), math.sin(a)
            # squarish cross-section on the tail (its four ridges), rounder trunk
            sq = 0.75 if i > 40 else 0.9
            cc = math.copysign(abs(c) ** sq, c)
            ss = math.copysign(abs(s) ** sq, s)
            ridge = 1.0 + 0.07 * max(0.0, math.cos((arcs[i] / 0.030) * math.tau)) ** 4  # the bony rings
            p = Vector((w * ss * ridge, y + ny * d * cc * ridge, z + nz * d * cc * ridge))
            v = bm.verts.new(p)
            col_of[v] = skin(arcs[i], p, max(0.0, (y - p.y) / d))
            rv.append(v)
        rings.append(rv)
    for a, b in zip(rings, rings[1:]):
        for k in range(ring):
            j = (k + 1) % ring
            bm.faces.new([a[k], a[j], b[j], b[k]])
    tip = bm.verts.new(Vector((0.0, *SPINE[-1][:2])))
    col_of[tip] = GOLD
    for k in range(ring):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % ring], tip])
    top = bm.verts.new(Vector((0.0, SPINE[0][0] + 0.01, SPINE[0][1] + 0.02)))
    col_of[top] = GOLD
    for k in range(ring):
        bm.faces.new([rings[0][(k + 1) % ring], rings[0][k], top])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, col_of


def head_col(co, _n):
    col = GOLD
    if vg.blotch(co, 120.0, 2.0) > 0.72:
        col = SPECK
    return col


def build():
    mb = nh.MeshBuilder()
    bm, col_of = trunk_and_tail()
    fish.add_colored(mb, bm, col_of)
    # horse head: skull at nearly a right angle to the trunk, deep cheeks
    from mathutils import Matrix
    tilt = Matrix.Rotation(math.radians(-18), 3, "X")
    mb.add(nh.ellipsoid((0.0, -0.030, 0.405), (0.036, 0.062, 0.046), subdivisions=3, rotation=tilt), head_col)
    mb.add(nh.ellipsoid((0.0, 0.010, 0.395), (0.033, 0.040, 0.042), subdivisions=3), head_col)
    # long tube snout, slightly flared at the mouth
    mb.add(nh.tube([(0.0, -0.070, 0.392), (0.0, -0.130, 0.378), (0.0, -0.185, 0.366), (0.0, -0.200, 0.363)],
                   [0.022, 0.0165, 0.0155, 0.018], sides=12), head_col)
    # coronet: a low rounded crown with small knobs
    mb.add(nh.ellipsoid((0.0, 0.004, 0.452), (0.020, 0.022, 0.020), subdivisions=2), OCHRE)
    fused = mb.fuse(voxel=0.0055, smooth=3, max_tris=9000)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for k in range(5):
        a = k / 5 * math.tau
        mb.add(nh.tube([(0.014 * math.cos(a), 0.004 + 0.014 * math.sin(a), 0.462),
                        (0.020 * math.cos(a), 0.004 + 0.020 * math.sin(a), 0.480)], [0.005, 0.0015], sides=5), OCHRE)
    # a small ridge knob over each eye and the cheek spine
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.026, -0.040, 0.437), (0.008, 0.010, 0.007), subdivisions=1), OCHRE)
    # mouth at the snout tip
    mb.add(nh.ellipsoid((0.0, -0.203, 0.363), (0.010, 0.004, 0.008), subdivisions=1), (0.12, 0.07, 0.03))
    # eyes on the sides of the head
    fish.eyes(mb, -0.045, 0.415, 0.036, 0.0125, (0.62, 0.42, 0.10))

    # dorsal fin: a small fan on the back where trunk meets tail
    base, edge = [], []
    for i in range(9):
        u = i / 8
        y, z, d, w = spine_at(0.31 + 0.14 * u)
        base.append((0.0, y + d * 0.85, z))
        edge.append((0.0, y + d * 0.85 + 0.050 * math.sin(math.pi * (0.15 + 0.7 * u)) ** 0.5, z + 0.01))
    fish.fin(mb, base, edge, lambda u, v, co: FIN if (u * 10) % 1.0 > 0.15 else nh.lerp(FIN, OCHRE, 0.5), rows=3,
             th0=0.004, th1=0.002)
    # tiny pectoral fins behind the head
    for sx in (1, -1):
        base = [(sx * 0.034, 0.030, 0.352 + 0.007 * j) for j in range(5)]
        edge = [(sx * 0.048, 0.044, 0.350 + 0.010 * j) for j in range(5)]
        fish.fin(mb, base, edge, lambda u, v, co: nh.lerp(GOLD, FIN, v), rows=2, th0=0.004, th1=0.002)

    obj = mb.to_object("HippocampusKuda", roughness=0.5)
    # pivot at the centre of the body
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) * 0.5
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "HippocampusKuda", **fish.PREVIEW)

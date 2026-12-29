"""
Procedural Eomanis waldi (middle Eocene, 47.8-46.3 Ma, Messel Pit, Germany) for map colonies: the
earliest known true, scaled pangolin, close in size and anatomy to living Manis (about 50 cm long)
(tools/dossiers/animals/eomanis_waldi.md).

Built like a small Asian pangolin with what the Messel fossils show differently: one continuous,
spindle-shaped body from a small conical head to a tapering tail, the back arched highest over the
loins; overlapping keratin scales - rounded in front, drawn to a point behind, lifted at the back
edge, in alternating rows - over the crown, neck, back and flanks only; the tail and legs furred, NOT
scaled (Storch 1978; Gaudin et al. 2009). Short legs, the forefeet walked on their knuckles with
long curved digging claws folded under, plantigrade hind feet. Face furred grey, a small eye, a tiny
ear fold. Warm brown scales, grey fur (after the restorations on Commons; inferred).

Species-specific build, self-contained in this script. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eomanis_waldi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EomanisWaldi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "EomanisWaldi"
REAL_HB = 0.28          # head and body, m (total ~0.5 m)

# Body from the nose (y -0.5) to the vent (+0.5) and on down the tail: (y, z top, z bottom, half
# width), head and body = 1. Back arched highest over the loins, belly ~0.12 off the ground.
BODY = [
    (-0.500, 0.168, 0.153, 0.007),
    (-0.475, 0.182, 0.145, 0.016),
    (-0.440, 0.200, 0.140, 0.027),
    (-0.395, 0.224, 0.138, 0.038),
    (-0.345, 0.252, 0.136, 0.050),
    (-0.290, 0.288, 0.134, 0.068),
    (-0.215, 0.330, 0.128, 0.098),
    (-0.110, 0.375, 0.120, 0.125),
    (0.030, 0.415, 0.118, 0.142),
    (0.170, 0.438, 0.124, 0.148),
    (0.320, 0.422, 0.140, 0.140),
    (0.450, 0.378, 0.165, 0.124),
    (0.560, 0.330, 0.168, 0.108),
    (0.720, 0.270, 0.140, 0.092),
    (0.900, 0.200, 0.093, 0.074),
    (1.080, 0.125, 0.047, 0.054),
    (1.220, 0.070, 0.022, 0.030),
    (1.270, 0.050, 0.033, 0.005),
]
EYE_Y, EYE_Z, EYE_R = -0.405, 0.190, 0.0085
EAR_Y = -0.345
SCALE_START, SCALE_END = -0.385, 0.52        # crown to the root of the tail: tail and legs furred
SCALE_W, SCALE_T, SCALE_LIFT, ROW_STEP = 1.25, 0.045, 0.05, 0.48


def SCALE_LEN(y):
    zt, zb, hw = section(y)
    return 0.030 + 0.42 * hw


def COVER(y, ang):
    """Crown and neck: the top only; body: down the flanks to the belly fringe."""
    lim = 60.0 + 65.0 * nh.smoothstep(-0.37, -0.20, y)
    return ang <= lim


SCALE = (0.36, 0.22, 0.11)       # warm brown keratin (inferred)
SCALE_EDGE = (0.58, 0.42, 0.25)
FUR = (0.46, 0.43, 0.39)         # grey fur: tail, legs, belly (restorations)
SKIN = (0.55, 0.51, 0.47)        # short grey fur on the face
NOSE = (0.22, 0.19, 0.18)
CLAW = (0.30, 0.25, 0.20)

FRONT = dict(joints=[(0.085, -0.120, 0.250), (0.115, -0.090, 0.140), (0.105, -0.140, 0.055), (0.100, -0.150, 0.035)],
             radii=[0.050, 0.040, 0.034, 0.030])
HIND = dict(joints=[(0.090, 0.400, 0.290), (0.125, 0.320, 0.160), (0.115, 0.430, 0.055), (0.112, 0.440, 0.032)],
            radii=[0.062, 0.046, 0.036, 0.032])
STRIDE = 0.035
TAIL_FUR = True
VOXEL, BODY_TRIS = 0.008, 4200


def extra_body(b):
    pass


def extra_details(mb, tree):
    pass


# ---------------------------------------------------------------- pangolin kit (species-local copy)

def _catmull(rows, n):
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, m - 1)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(rows[-1])
    return out


def section(y):
    """(z top, z bottom, half width) of the body at y, interpolated from BODY."""
    for r0, r1 in zip(BODY, BODY[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / (r1[0] - r0[0])
            return tuple(a + (b - a) * t for a, b in zip(r0[1:], r1[1:]))
    return BODY[0][1:] if y < BODY[0][0] else BODY[-1][1:]


def tail_swing(y):
    """The tail is carried low and swings a little to one side toward the tip (not a straight rod)."""
    u = max(0.0, (y - 0.56) / 0.71)
    return 0.10 * u * u


def body_loft(rows, sides=30):
    """One continuous loft from the nose to the tail tip: egg sections (y, z top, z bottom, half
    width), a little narrower over the spine and flat-bellied."""
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw in _catmull([tuple(r) for r in rows], 3):
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.12 * max(0.0, sa) ** 1.6)
            z = zc + hh * (sa if sa > 0 else -(abs(sa) ** 1.5))
            ring.append(bm.verts.new((ca * w + tail_swing(y), y, z)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def limb(b, joints, radii, sx):
    P = [Vector((sx * p[0], p[1], p[2])) for p in joints]
    b.add(nh.tube([tuple(p) for p in P], radii, sides=12), (1, 1, 1))
    return P


def scale_plate(c, n, back, L, W, T, lift, tree=None):
    """A pangolin scale: a thin shield, rounded in front and drawn to a point at the back, domed
    with a low keel, its back edge lifted off the skin. c: root on the skin; n: skin normal;
    back: direction the tip points."""
    n = Vector(n).normalized()
    back = (Vector(back) - n * Vector(back).dot(n)).normalized()
    side = n.cross(back).normalized()
    bm = bmesh.new()
    N = 12
    ring = []
    for k in range(N):
        th = k / N * math.tau
        v = -math.cos(th)                       # -1 front .. +1 back tip
        g = (0.5 + 0.5 * math.cos(th)) ** 0.33  # width shrinks to a point at the back
        x = W * math.sin(th) * (0.35 + 0.65 * g)
        y = L * (0.5 + 0.5 * v)
        up = lift * (0.5 + 0.5 * v) ** 1.3
        p = c + side * x + back * y
        if tree is not None:     # shingle hugging the body: projected onto the skin, then lifted
            q, qn, _i, _d = tree.find_nearest(p)
            p = q + Vector(qn) * (L * 0.02)
            ring.append(bm.verts.new(p + Vector(qn) * up))
        else:
            ring.append(bm.verts.new(p + n * up))
    mid = c + back * L * 0.45
    if tree is not None:
        q, qn, _i, _d = tree.find_nearest(mid)
        mid, n = q + Vector(qn) * (L * 0.02), Vector(qn)
    top = bm.verts.new(mid + n * (T + lift * 0.4))
    bot = bm.verts.new(mid + n * (lift * 0.4 - T * 0.5))
    for k in range(N):
        j = (k + 1) % N
        bm.faces.new([ring[k], ring[j], top])
        bm.faces.new([ring[j], ring[k], bot])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def lay_scales(mb, tree, colour_fn):
    """Rows of overlapping scales from the crown to the tail, alternately offset, sized to the
    local girth; COVER(y, angle) says where they grow (angle 0 = on the spine)."""
    y = SCALE_START
    row = 0
    while y < SCALE_END:
        zt, zb, hw = section(y)
        zc = (zt + zb) / 2
        L = SCALE_LEN(y)
        W = L * SCALE_W
        arc = math.pi * (hw + (zt - zb) / 2) / 2
        ncirc = max(3, int(round(arc * 2.0 / (W * 1.55))))
        for k in range(-ncirc, ncirc + 1):
            a = (k + 0.5 * (row % 2)) / ncirc * math.radians(150)
            if not COVER(y, math.degrees(abs(a))):
                continue
            d = Vector((math.sin(a), 0, math.cos(a)))
            o = Vector((0, y, zc))
            loc, nrm, _i, _d = tree.ray_cast(o + d * 2.0, -d)
            if loc is None:
                continue
            back = Vector((0, 1, 0))
            sh = 0.5 + 0.5 * noise.noise(loc * 23.0)
            mb.add(scale_plate(loc, nrm, back, L, W, L * SCALE_T, L * SCALE_LIFT, tree),
                   lambda co, n, c0=loc, L=L, sh=sh: colour_fn(co, c0, L, sh))
        y += L * ROW_STEP
        row += 1


# ---------------------------------------------------------------- build

def skin_colour(co, n):
    co = Vector(co)
    if co.y < -0.34:                                            # naked face, pinker nose
        return nh.lerp(SKIN, NOSE, nh.smoothstep(-0.46, -0.495, co.y))
    c = FUR if TAIL_FUR or co.y < 0.52 else SCALE
    return nh.lerp(c, nh.lerp(SKIN, FUR, 0.5), 0.5 * nh.smoothstep(-0.3, -0.8, n.z))


def scale_colour(co, c0, L, sh):
    d = (Vector(co) - Vector(c0)).y / L
    c = nh.lerp(SCALE, nh.lerp(SCALE, (0.0, 0.0, 0.0), 0.25), sh * 0.6)
    return nh.lerp(c, SCALE_EDGE, nh.smoothstep(0.45, 0.95, d))


def feet(b, claws, P, sx, front):
    w = P[-1]
    if front:
        # knuckle-walking forefoot: a rounded fist on the ground, the long middle claws folded under
        fist = w + Vector((0, -0.020, -0.012))
        b.add(nh.ellipsoid(tuple(fist), (0.032, 0.036, 0.026), subdivisions=3), (1, 1, 1))
        for a, ln in ((-0.45, 0.6), (-0.15, 1.0), (0.15, 1.0), (0.45, 0.7)):
            root = fist + Vector((sx * a * 0.040, -0.028, 0.004))
            claws.append((root, Vector((0, -0.2, -1)), 0.030 * ln, True))
    else:
        heel = Vector((w.x, w.y + 0.010, 0.016))
        ball = heel + Vector((0, -0.060, -0.002))
        b.add(nh.tube([tuple(heel), tuple(ball)], [0.026, 0.028], sides=10, scale_xy=(1.2, 0.6)), (1, 1, 1))
        for a in (-0.6, -0.3, 0.0, 0.3, 0.6):
            root = ball + Vector((a * 0.045, -0.010 + abs(a) * 0.012, 0.0))
            claws.append((root, Vector((sx * a * 0.3, -1, -0.35)), 0.022, False))


def build():
    b = nh.MeshBuilder()
    claws = []
    b.add(body_loft(BODY), (1, 1, 1))
    for sx, fs, hs in ((-1, -STRIDE, STRIDE * 0.8), (1, STRIDE * 0.8, -STRIDE)):
        J = [(p[0], p[1] + fs * k, p[2]) for p, k in zip(FRONT["joints"], (0, 0.4, 0.9, 1.0))]
        feet(b, claws, limb(b, J, FRONT["radii"], sx), sx, True)
        J = [(p[0], p[1] + hs * k, p[2]) for p, k in zip(HIND["joints"], (0, 0.3, 0.8, 1.0))]
        feet(b, claws, limb(b, J, HIND["radii"], sx), sx, False)
    extra_body(b)
    fused = b.fuse(voxel=VOXEL, smooth=12, smooth_factor=0.6, max_tris=BODY_TRIS)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = skin_colour(l.vert.co, l.vert.normal)
            l[col] = (c[0], c[1], c[2], 1.0)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    lay_scales(mb, tree, scale_colour)
    # small dark eye under a skin lid, tiny ear fold behind it
    for sx in (-1, 1):
        loc, nrm, _i, _d = tree.ray_cast(Vector((0, EYE_Y, EYE_Z)) + Vector((sx * 2.0, 0, 0)), Vector((-sx, 0, 0)))
        nrm = (Vector(nrm) + Vector((0, -0.25, 0.15))).normalized()
        c = loc - nrm * EYE_R * 0.45
        mb.add(nh.ellipsoid(tuple(c), (EYE_R,) * 3, subdivisions=2), (0.03, 0.025, 0.02))
        mb.add(nh.ellipsoid(tuple(c - nrm * EYE_R * 0.55), (EYE_R * 1.3, EYE_R * 1.3, EYE_R * 1.3), subdivisions=2),
               tuple(x * 0.6 for x in SKIN))   # darker lid ring, nearly flush
        zt, zb, hw = section(EAR_Y)
        loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 2.0, EAR_Y, (zt + zb) / 2 + 0.01)), Vector((-sx, 0, 0)))
        mb.add(nh.ellipsoid(tuple(loc + nrm * 0.004), (0.006, 0.016, 0.014), subdivisions=2), tuple(x * 0.8 for x in SKIN))
    for root, d, ln, front in claws:
        d = d.normalized()
        if front:   # long curved claw folded back under the fist
            pts = [root, root + d * ln * 0.5 + Vector((0, -ln * 0.15, 0)), root + d * ln * 0.8 + Vector((0, ln * 0.15, 0)),
                   root + d * ln * 0.75 + Vector((0, ln * 0.45, 0))]
            mb.add(nh.tube([tuple(p) for p in pts], [ln * 0.20, ln * 0.17, ln * 0.12, 0.0], sides=6), CLAW,
                   alpha=nh.HORN_ALPHA)
        else:
            mb.add(nh.tube([tuple(root), tuple(root + d * ln * 0.6 + Vector((0, 0, -ln * 0.15))), tuple(root + d * ln)],
                           [ln * 0.22, ln * 0.15, 0.0], sides=6), CLAW, alpha=nh.HORN_ALPHA)
    extra_details(mb, tree)
    bm = mb.bm
    bmesh.ops.scale(bm, vec=(REAL_HB,) * 3, verts=bm.verts)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    H = max(v.co.z for v in obj.data.vertices)
    zt, zb, hw = section(0.1)
    print(f"{NAME}: belly at {zb * REAL_HB:.4f}, height {H:.4f}, mapHip ~ {zb * REAL_HB / H:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.33, 0.30, 0.20), views=((35, 25), (-90, 5), (0, 10)))

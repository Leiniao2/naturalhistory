"""
Procedural Platybelodon grangeri (Middle Miocene of China and Mongolia) for map
colonies: the "shovel-tusker", an amebelodontid gomphothere.

A mid-sized proboscidean (about 2.5-3 m at the shoulder) walking: an elephant-
like barrel body on pillar legs, the back sloping down from high withers to
lower hips, a long, low head with small rounded ears. The lower jaw (the
mandibular symphysis) is drawn out into a long, broad, flat shovel, a shallow
trough that widens toward the front and ends in two flat, wide, plate-like lower
incisors set side by side as its cutting edge. The jaw angles well down from the
face. A thick, slightly flattened trunk leaves the face, rests in the trough of
the shovel and droops over its cutting edge. A pair of short upper tusks curve down beside it. A thin
tail ends in a tuft of dark hair.

Body, legs, head, lower jaw and trunk are built from overlapping parts and fused
into one seamless surface, sculpted with a network of wrinkles (rings across the
flat trunk, folds at the knees and on the neck, cracked skin everywhere) and
painted grey-brown with darker creases. Ears, tusks, incisors, eyes, toenails
and the tail tuft are crisp details on top.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/platybelodon_grangeri.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/PlatybelodonGrangeri.fbx
        (--quality: also _LOD1, _LOD2, _Hero and the _N normal map, see nh_quality.py)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SKIN = (0.43, 0.38, 0.33)        # grey-brown
SKIN_DARK = (0.25, 0.22, 0.19)   # creases, underside
SKIN_DUST = (0.54, 0.47, 0.37)   # dusty back
LIP = (0.36, 0.29, 0.27)         # the wet edge of the shovel, under the trunk
EAR_INNER = (0.47, 0.38, 0.35)
IVORY = (0.93, 0.89, 0.78)
IVORY_BASE = (0.74, 0.63, 0.44)  # stained ivory near the gum
NAIL = (0.68, 0.63, 0.55)
EYE = (0.10, 0.06, 0.04)
HAIR = (0.08, 0.06, 0.05)

VOXEL = 0.012
BODY_TRIS = 19000
X = Vector((1, 0, 0))


# ---------------------------------------------------------------- helpers

def oriented(center, radii, pitch=0.0, yaw=0.0, roll=0.0, segments=20, rings=14, deform=None):
    """UV ellipsoid rotated about X (pitch), Y (roll) then Z (yaw), degrees, moved to center."""
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings, deform=deform)
    rot = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
           @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def decimate(bm, max_tris):
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
    mod.use_symmetry = True
    mod.symmetry_axis = "X"
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def relax_folds(bm, passes=4):
    """Decimation leaves a few folded triangles (facing against their neighbours) that render as
    dark or bright chips: pull their corners to the average of the surrounding vertices."""
    for _ in range(passes):
        bm.normal_update()
        bad = set()
        for f in bm.faces:
            nb = [g.normal for e in f.edges for g in e.link_faces if g is not f]
            if nb and sum(nb, Vector()).dot(f.normal) < 0.2 * len(nb):
                bad.update(f.verts)
        if not bad:
            break
        for v in bad:
            ring = [e.other_vert(v).co for e in v.link_edges]
            v.co = v.co.lerp(sum(ring, Vector()) / len(ring), 0.8)
    bm.normal_update()
    return bm


def catmull(points, steps):
    """Smooth resample of a polyline (any extra per-point values ride along as more coordinates)."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def smooth_tube(points, radii, steps=4, sides=14, **kw):
    pts = catmull([(*p, r) for p, r in zip(points, radii)], steps)
    return nh.tube([p.xyz for p in pts], [max(0.0, p.w) for p in pts], sides=sides, **kw)


def frames(path):
    """(point, forward, up) along a path in the y-z plane; side is always +X."""
    out = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        fwd = (b - a).normalized()
        out.append((p, fwd, fwd.cross(X).normalized()))
    return out


def loft(path, section, sides=28):
    """Closed tube along `path` whose cross-section at station i is section(i, angle) -> (x, z)
    in the local (side = X, up) frame. Capped at both ends."""
    bm = bmesh.new()
    rings = []
    for i, (p, _fwd, up) in enumerate(frames(path)):
        ring = []
        for k in range(sides):
            x, z = section(i, k / sides * math.tau)
            ring.append(bm.verts.new(p + X * x + up * z))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def spow(v, e):
    return math.copysign(abs(v) ** e, v)


# ---------------------------------------------------------------- anatomy
#
# The lower jaw: a long symphysis running forward and a little down from under the head. Per
# control point: (y, z, half-width, half-thickness, trough depth). It widens and flattens into a
# spatulate shovel toward the tip.

JAW = [(-0.70, 0.98, 0.16, 0.15, 0.00), (-0.85, 0.84, 0.15, 0.12, 0.02), (-0.99, 0.71, 0.155, 0.09, 0.03),
       (-1.15, 0.58, 0.18, 0.072, 0.036), (-1.31, 0.47, 0.215, 0.056, 0.034), (-1.44, 0.395, 0.24, 0.05, 0.028),
       (-1.485, 0.375, 0.235, 0.042, 0.02)]
JAW_S = [Vector(p) for p in catmull([(0.0, *row) for row in JAW], 6)]  # (x, y, z, w, h, d)
JAW_PATH = [s.to_3d() for s in JAW_S]
JAW_F = frames(JAW_PATH)

TRUNK_GAP = 0.006


def shovel_top(i):
    """Point on the floor of the shovel's trough at station i, and the local up there."""
    p, _f, up = JAW_F[i]
    s = JAW_S[i]
    return p + up * (s[4] - s[5]), up


def trunk_path():
    """The broad trunk: out of the face, down, then lying in the trough of the shovel."""
    pts, radii = [Vector((0, -0.84, 1.17)), Vector((0, -0.94, 1.06)), Vector((0, -1.00, 0.95))], [0.115, 0.108, 0.10]
    first = next(i for i, s in enumerate(JAW_S) if s[1] < -1.04)
    last = next(i for i, s in enumerate(JAW_S) if s[1] < -1.32)
    for i in range(first, last + 1, 3):
        top, up = shovel_top(i)
        r = 0.088 - 0.010 * (i - first) / max(1, last - first)
        pts.append(top + up * (r * TRUNK_FLAT + TRUNK_GAP))
        radii.append(r)
    # past the cutting edge the trunk leaves the shovel and droops over it, the tip curling back
    top, up = shovel_top(len(JAW_S) - 1)
    fwd = JAW_F[-1][1]
    r = radii[-1]
    down = Vector((0, 0, -1))
    lip = top + up * (r * TRUNK_FLAT + TRUNK_GAP + 0.02) + fwd * 0.06
    pts += [lip, lip + fwd * 0.07 + down * 0.07, lip + fwd * 0.08 + down * 0.16, lip + fwd * 0.05 + down * 0.22]
    radii += [r * 0.95, r * 0.88, r * 0.8, r * 0.6]
    dense = catmull([(*p, r) for p, r in zip(pts, radii)], 3)
    return [d.xyz for d in dense], [d.w for d in dense]


TRUNK_FLAT = 0.72  # thickness / width of the (slightly flattened) trunk
TRUNK, TRUNK_R = trunk_path()

FLOOR = -0.22  # the legs reach down to here (the body was first drawn on legs this much shorter)
LEGS = {  # name: (x, y, stride) — walking: left-front and right-hind forward
    "lf": (-0.21, -0.30, -0.10), "rf": (0.21, -0.30, 0.06),
    "lh": (-0.21, 0.50, 0.05), "rh": (0.21, 0.50, -0.10),
}


def torso(b):
    def barrel(n):
        k = 1.0 + 0.07 * max(0.0, -n.z)              # sagging belly
        return k
    b.add(oriented((0, 0.10, 0.95), (0.35, 0.66, 0.36), pitch=-8, segments=28, rings=20, deform=barrel))
    b.add(oriented((0, -0.26, 1.03), (0.34, 0.32, 0.36)))           # deep chest, high shoulders
    b.add(oriented((0, -0.24, 1.30), (0.15, 0.22, 0.09)))           # withers peak
    b.add(oriented((0, 0.48, 0.90), (0.30, 0.28, 0.28)))            # rump, well below the shoulders
    b.add(oriented((0, 0.50, 1.11), (0.13, 0.15, 0.06)))            # hip bones
    b.add(oriented((0, 0.08, 0.62), (0.31, 0.48, 0.17)))            # belly, deep
    for s in (-1, 1):
        b.add(oriented((s * 0.21, -0.32, 1.00), (0.15, 0.23, 0.30), pitch=-10))  # shoulder
        b.add(oriented((s * 0.20, 0.48, 0.90), (0.15, 0.25, 0.27), pitch=10))    # haunch


def lz(z, top):
    """Height on a leg first drawn from z=0 up to top, stretched down to the real ground FLOOR."""
    return FLOOR + z * (top - FLOOR) / top


def leg(b, name):
    x, y, stride = LEGS[name]
    front = y < 0
    top = 0.95 if front else 0.86
    knee_z = 0.47 if front else 0.49
    r_top, r_knee, r_foot = (0.20, 0.15, 0.15) if front else (0.21, 0.145, 0.142)
    knee_y = y + stride * 0.5 + (0.0 if front else -0.03)
    pts = [(x * 0.95, y, top), (x, y + stride * 0.15, lz(0.71, top)), (x, knee_y, lz(knee_z, top)),
           (x, y + stride * 0.85, lz(0.24, top)), (x, y + stride, FLOOR + 0.07), (x, y + stride, FLOOR)]
    radii = [r_top, r_top * 0.88, r_knee, r_knee * 0.93, r_foot, r_foot * 1.05]
    b.add(smooth_tube(pts, radii, steps=3, sides=18))
    if front:  # the elbow point behind the upper arm
        b.add(oriented((x, y + stride * 0.15 + 0.08, lz(0.66, top)), (r_knee * 0.85, r_knee * 0.8, 0.07)))
    b.add(oriented((x, knee_y - (0.02 if front else -0.02), lz(knee_z, top)), (r_knee * 1.02, r_knee * 0.98, 0.07)))
    b.add(oriented((x, y + stride - 0.01, FLOOR + 0.05), (r_foot * 1.12, r_foot * 1.18, 0.055)))  # round foot pad


def head(b):
    # a long, low skull (no tall elephant dome), held forward
    b.add(oriented((0, -0.67, 1.18), (0.24, 0.30, 0.22), pitch=-18, segments=24, rings=16))  # cranium
    b.add(oriented((0, -0.84, 1.17), (0.16, 0.15, 0.13), pitch=-35))                         # face, trunk base
    for s in (-1, 1):
        b.add(oriented((s * 0.08, -0.77, 1.27), (0.10, 0.12, 0.075), pitch=-25))  # forehead bulges
        b.add(oriented((s * 0.13, -0.84, 1.07), (0.07, 0.09, 0.07)))            # upper-tusk sheaths
        b.add(oriented((s * 0.15, -0.72, 0.98), (0.07, 0.15, 0.09), pitch=-25))  # cheeks / jaw muscles
    b.add(smooth_tube([(0, -0.48, 1.08), (0, -0.64, 1.16)], [0.27, 0.25], steps=1, sides=18))  # neck

    # the lower jaw: deep at the back, drawn out into the long flat shovel
    def section(i, a):
        s = JAW_S[i]
        w, h, d = s[3], s[4], s[5]
        x = w * spow(math.cos(a), 0.45)
        z = h * spow(math.sin(a), 0.75)
        if z > 0:  # raised rims either side of the trough the trunk lies in
            z -= d * (1.0 - min(1.0, (x / w) ** 2)) ** 1.5
        return x, z
    b.add(loft(JAW_PATH, section, sides=32))
    b.add(oriented((0, -0.76, 0.98), (0.16, 0.18, 0.13), pitch=-20))  # chin, under the gape
    # the broad flat trunk
    b.add(nh.tube(TRUNK, TRUNK_R, sides=20, scale_xy=(1.0, TRUNK_FLAT)))


def tail(b):
    pts = [(0, 0.72, 1.02), (0, 0.80, 0.90), (0, 0.82, 0.74), (0.02, 0.81, 0.60)]
    b.add(smooth_tube(pts, [0.038, 0.024, 0.017, 0.013], steps=3, sides=8))


# ---------------------------------------------------------------- skin

def trunk_param(p):
    """(distance to trunk axis, arc position 0..1, height above the axis in the trunk's frame)."""
    best = (1e9, 0.0, 0.0)
    total = len(TRUNK) - 1
    for i in range(total):
        a, c = TRUNK[i], TRUNK[i + 1]
        ab = c - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        q = a + ab * t
        d = (q - p).length
        if d < best[0]:
            up = ab.normalized().cross(X)
            best = (d, (i + t) / total, (p - q).dot(up))
    return best


def jaw_param(p):
    """(station, height above the shovel's mid-plane, across) of the nearest jaw station."""
    best, bi = 1e9, 0
    for i, (q, _f, _u) in enumerate(JAW_F):
        d = (p.y - q.y) ** 2 + (p.z - q.z) ** 2
        if d < best:
            best, bi = d, i
    q, _f, up = JAW_F[bi]
    return bi, (p - q).dot(up), p.x


def on_trunk(p):
    d, s, h = trunk_param(p)
    r = TRUNK_R[min(len(TRUNK_R) - 1, int(s * (len(TRUNK_R) - 1)))]
    return d < r * 1.25 and h > -r * TRUNK_FLAT * 0.9, s


def cracks(p, scale, width):
    """1 on the thin lines between voronoi cells (the cracked pattern of proboscidean skin)."""
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def wrinkles(p, n):
    """0..1 crease depth at p."""
    w = 0.0
    trunk, s = on_trunk(p) if p.y < -0.82 else (False, 0.0)
    if trunk:
        ring = 0.5 + 0.5 * math.sin(s * 120.0 + noise.noise(p * 8.0) * 1.5)
        w = max(w, nh.smoothstep(0.72, 0.98, ring) * nh.smoothstep(0.04, 0.16, s))
    w = max(w, 0.55 * cracks(p, 9.0, 0.06), 0.4 * cracks(p, 24.0, 0.06))
    if p.z < 0.42:  # horizontal folds round the knees and ankles (the knees sit near z=0.25)
        for x, y, stride in LEGS.values():
            if math.hypot(p.x - x, p.y - (y + stride * 0.5)) < 0.21:
                band = 0.5 + 0.5 * math.sin(p.z * 90.0 + noise.noise(p * 6.0) * 2.0)
                w = max(w, 0.9 * nh.smoothstep(0.75, 0.97, band) * nh.smoothstep(0.08, 0.2, p.z - FLOOR))
    if -0.62 < p.y < -0.42 and p.z > 0.85:  # vertical folds on the neck behind the head
        w = max(w, 0.8 * nh.smoothstep(0.8, 0.97, 0.5 + 0.5 * math.sin(p.y * 150.0 + p.z * 8.0)))
    return w


def sculpt(bm):
    bm.normal_update()
    offs = []
    for v in bm.verts:
        p, n = v.co, v.normal
        k = 0.5 if p.y < -1.0 and not on_trunk(p)[0] else 1.0  # the shovel's skin is tight on the bone
        d = (-0.007 * wrinkles(p, n) + 0.002 * noise.noise(p * 7.0)) * k
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def skin_color(p, n):
    c = nh.lerp(SKIN, SKIN_DUST, 0.45 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(1.0, 1.3, p.z))
    c = nh.lerp(c, SKIN_DARK, 0.45 * nh.smoothstep(-0.3, -0.85, n.z))
    c = nh.lerp(c, SKIN_DARK, 0.8 * wrinkles(p, n))
    c = nh.lerp(c, SKIN_DUST, 0.35 * nh.smoothstep(0.33, 0.05, p.z - FLOOR))  # mud on the lower legs
    if p.y < -0.9 and not on_trunk(p)[0]:
        # the shovel: a darker, wetter trough round the trunk, mud along the cutting edge
        i, h, _x = jaw_param(p)
        top = nh.smoothstep(0.0, 0.6, n.dot(JAW_F[i][2]))
        c = nh.lerp(c, LIP, 0.55 * top * nh.smoothstep(-0.95, -1.15, p.y))
        c = nh.lerp(c, SKIN_DUST, 0.4 * nh.smoothstep(-1.40, -1.55, p.y))
    m = noise.noise(p * 5.0)
    return tuple(max(0.0, v * (1.0 + 0.08 * m)) for v in c)


# ---------------------------------------------------------------- details

EAR_SHAPE = [  # (back, up), clockwise from the root: a small rounded ear, lobe low at the front
    (0.0, 0.08), (0.06, 0.15), (0.16, 0.17), (0.25, 0.12), (0.29, 0.02), (0.28, -0.09),
    (0.22, -0.18), (0.13, -0.24), (0.06, -0.25), (0.02, -0.18), (0.0, -0.08),
]


def ear_outline():
    closed = EAR_SHAPE + EAR_SHAPE[:3]
    pts = catmull([(u, v, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(EAR_SHAPE)]
    return [tuple(p) for p in pts]


def ear(mb, s):
    bm = nh.flat_panel(ear_outline(), thickness=0.018)
    for v in bm.verts:  # cupped, the back rim curling in
        u, w = v.co.x, v.co.y
        v.co.z += 0.018 * math.sin(math.pi * min(1.0, u / 0.29)) - 0.02 * (u / 0.29) ** 3 + 0.006 * math.sin(w * 9.0)
    rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()  # local x=back, y=up, z=out -> world
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Scale(1.2, 4))
    nh.transform(bm, Matrix.Rotation(math.radians(-12), 4, "X"))      # top tipped back
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 14), 4, "Z"))  # laid back along the neck
    nh.transform(bm, Matrix.Translation(Vector((s * 0.215, -0.60, 1.14))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        inner = nh.smoothstep(-0.1, -0.5, n.x * s)
        c = nh.lerp(skin_color(co, n), EAR_INNER, inner)
        vein = 1.0 - nh.smoothstep(0.0, 0.12, noise.cell(co * 16.0))
        return nh.lerp(c, SKIN_DARK, 0.45 * vein)
    mb.add(bm, color)
    mb.add(oriented((s * 0.185, -0.595, 1.14), (0.04, 0.05, 0.10), yaw=-s * 20, segments=12, rings=8), skin_color)


def upper_tusks(mb):
    """Short, down-curving upper tusks either side of the trunk, tips beside the shovel's rims."""
    for s in (-1, 1):
        pts = [(s * 0.13, -0.86, 1.06), (s * 0.15, -0.93, 1.00), (s * 0.165, -0.98, 0.93),
               (s * 0.17, -1.00, 0.87), (s * 0.165, -0.995, 0.84)]
        rad = [0.036, 0.032, 0.026, 0.016, 0.0]
        color = nh.horn_gradient(pts[0], pts[-1], nh.contrast(IVORY_BASE, SKIN, 0.3), IVORY, start=0.1)
        mb.add(smooth_tube(pts, rad, steps=4, sides=12), color, alpha=nh.IVORY_ALPHA)


PLATE_H = 0.012


def incisors(mb):
    """The two flat, wide lower incisors side by side: the shovel's cutting edge. Each is a thin
    plate lying in the front of the symphysis, its top showing in the trough and its squared,
    bevelled edge standing out beyond the bone."""
    n = len(JAW_S)
    start = next(i for i, s in enumerate(JAW_S) if s[1] < -1.30)
    p_end, f_end, up_end = JAW_F[-1]
    path = [JAW_F[i][0] for i in range(start, n)] + [p_end + f_end * 0.025, p_end + f_end * 0.05]
    ups = [JAW_F[i][2] for i in range(start, n)] + [up_end, up_end]
    m = len(path)
    for s in (-1, 1):
        def section(i, a, s=s):
            t = i / (m - 1)
            w = 0.098 - 0.004 * t                                # half-width of one plate
            h = PLATE_H * (1.0 if t < 0.85 else 0.5)              # bevelled cutting edge
            x = w * spow(math.cos(a), 0.4)
            z = h * spow(math.sin(a), 0.9) + 0.008 * (x / w) ** 2  # following the trough's curve
            return s * (0.102 + x * 0.985), z
        bm = bmesh.new()
        rings = []
        last_lift = 0.0
        for i, (p, up) in enumerate(zip(path, ups)):
            j = JAW_S[min(n - 1, start + i)]
            # top flush with the trough floor (the rims of the bone hold the plates' outer edges)
            lift = j[4] - j[5] - PLATE_H + 0.013 if i < m - 2 else last_lift
            lift -= 0.035 * (1.0 - nh.smoothstep(0.0, 0.45, i / (m - 1)))  # the roots dive into the bone
            last_lift = lift
            ring = []
            for k in range(20):
                x, z = section(i, k / 20 * math.tau)
                ring.append(bm.verts.new(p + X * x + up * (z + lift)))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for k in range(20):
                q = (k + 1) % 20
                bm.faces.new([a[k], a[q], b[q], b[k]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if s < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)  # the mirrored plate's winding
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        root = path[0]
        color = nh.horn_gradient(root, path[-1], nh.contrast(IVORY_BASE, SKIN, 0.22), IVORY, start=0.2)
        mb.add(bm, color, alpha=nh.IVORY_ALPHA)


class Parts(nh.MeshBuilder):
    """Body builder: parts are plain skin until the fused surface is repainted."""

    def add(self, src, color=SKIN, smooth=True):
        super().add(src, color, smooth)


def build():
    b = Parts()
    torso(b)
    for name in LEGS:
        leg(b, name)
    head(b)
    tail(b)
    fused = b.fuse(voxel=VOXEL, smooth=14, smooth_factor=0.5)
    sculpt(fused)
    fused = relax_folds(decimate(fused, BODY_TRIS))

    mb = nh.MeshBuilder()
    mb.add(fused, skin_color)
    for s in (-1, 1):
        ear(mb, s)
        # small eyes high on the long face, with a wrinkled lid ring
        mb.add(oriented((s * 0.163, -0.82, 1.165), (0.02, 0.028, 0.02), yaw=s * 30), SKIN_DARK)
        mb.add(oriented((s * 0.171, -0.827, 1.165), (0.013, 0.018, 0.014), yaw=s * 30), EYE)
    upper_tusks(mb)
    incisors(mb)
    for name, (x, y, stride) in LEGS.items():  # toenails: 4 on the front feet, 3 on the hind feet
        front = y < 0
        r = 0.15 if front else 0.142
        for k in range(4 if front else 3):
            a = math.radians((-45 + k * 30) if front else (-35 + k * 35))
            cx, cy = x + math.sin(a) * r * 1.08, y + stride - 0.01 - math.cos(a) * r * 1.12
            mb.add(oriented((cx, cy, FLOOR + 0.035), (0.036, 0.021, 0.027), yaw=math.degrees(a), segments=10, rings=6), NAIL)
    for k in range(7):  # tail tuft
        a = k / 7 * math.tau
        base = Vector((0.02, 0.81, 0.62))
        mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.022, math.sin(a) * 0.018, -0.10))],
                       [0.007, 0.0], sides=4), HAIR)

    obj = mb.to_object("PlatybelodonGrangeri", roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PlatybelodonGrangeri", ground=(0.55, 0.48, 0.32),
           views=((35, 22), (-90, 6), (20, 60), (0, 8), (-50, 14)))

"""
Procedural Chalicotherium (Anisodon) grande (Middle Miocene of Europe) for map colonies.

A browsing odd-toed ungulate related to horses and rhinos, with a gorilla-like
stance: long, massive forelimbs raise the withers high above the short, stout
hind legs, so the back slopes steeply to a low, rounded rump. It walked on the
knuckles of its forefeet, the long hooked claws curled under and off the ground.
Deep, barrel-shaped chest, heavy shoulders, a short thick neck carrying a
tapir/horse-like head at about withers height, hardly any tail.
Shoulder height about 1.5 m (model built at that scale; length ~2.1 m).

Built with nh_neo_quad.py's neck, eyes and claws; the trunk, the legs and the head
are custom (the shared builder's single-girth trunk, thin limbs and tube head can't
make the steep, heavy chalicothere body or its short, deep, blunt-muzzled face),
patched in for this script's process only. The fused skin is sculpted (nostrils,
mouth line) before decimation, and the decimation spares the face.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/anisodon_grande.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AnisodonGrande.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# trunk sections along the sloping spine: (y, centre z, half-width, half-height); withers high, rump low
TRUNK = [  # 2026-12-28: belly raised ~0.15 m (DB24: belly 0.36 of height mid-trunk; was 0.26, a sagging bear barrel)
    (-0.66, 1.12, 0.20, 0.25),
    (-0.50, 1.14, 0.27, 0.36),
    (-0.30, 1.08, 0.31, 0.38),
    (-0.05, 0.98, 0.32, 0.36),
    (0.20, 0.90, 0.30, 0.28),
    (0.42, 0.80, 0.27, 0.24),
    (0.60, 0.72, 0.23, 0.20),
    (0.72, 0.66, 0.14, 0.13),
]
SHOULDER = Vector((0.0, -0.42, 1.05))   # shoulder joint height / position (x set per side)
HIP = Vector((0.0, 0.50, 0.74))


class Layout(q.Layout):
    """Neck from the front of the high withers, head held forward at about withers height."""

    def __init__(self, s):
        super().__init__(s)
        self.ys, self.yh = SHOULDER.y, HIP.y
        self.zf, self.zh = 1.07, 0.66
        a = math.radians(s.neck_angle)
        self.neck0 = Vector((0, -0.60, 1.24))
        self.neck_dir = Vector((0, -math.cos(a), math.sin(a)))
        self.head0 = self.neck0 + self.neck_dir * s.neck_len
        self.hb = self.head0 - self.F * s.head_r[1] * 0.4

    def axis_z(self, y):
        for (y0, z0, _w, _h), (y1, z1, _w1, _h1) in zip(TRUNK, TRUNK[1:]):
            if y <= y1:
                return z0 + (z1 - z0) * max(0.0, (y - y0) / (y1 - y0))
        return TRUNK[-1][1]


def torso(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    # the barrel: elliptical sections, a little deeper than wide, belly hanging below the axis
    pts = [(0, y, z) for y, z, _w, _h in TRUNK]
    for k in range(len(TRUNK) - 1):
        (y0, z0, w0, h0), (y1, z1, w1, h1) = TRUNK[k], TRUNK[k + 1]
        for j in range(3):
            t = j / 3
            y, z, w, hh = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
            b.add(nh.ellipsoid((0, y, z - hh * 0.06), (w, 0.22 + hh * 0.25, hh), subdivisions=3), c)
    b.add(nh.tube(pts, [h for _y, _z, _w, h in TRUNK], sides=18,
                  scale_xy=(0.80, 1.0)), c)
    # withers: high, rounded shoulder hump over the shoulder blades
    b.add(nh.ellipsoid((0, -0.42, 1.30), (0.20, 0.30, 0.20), subdivisions=3), c)
    # deep, rounded belly and the low, round rump
    b.add(nh.ellipsoid((0, 0.10, 0.74), (0.29, 0.34, 0.16), subdivisions=3), c)
    b.add(nh.ellipsoid((0, 0.55, 0.75), (0.26, 0.22, 0.20), subdivisions=3), c)


def _claw(s, tip, d, r):
    s._claws.append((tip, d.normalized(), r))


def leg_front(b, L, x, stride):
    """Long, heavy, nearly straight foreleg, slanting a little forward; the hand rests on the backs
    of the curled fingers (knuckle-walking), the big hooked claws folded in, tips toward the wrist."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    lc = q.colour_of(s, q.LEG)
    sx = 1 if x > 0 else -1
    sh = Vector((x * 0.95, SHOULDER.y + 0.02, SHOULDER.z))
    elbow = Vector((x * 1.04, SHOULDER.y + 0.08 + stride * 0.3, 0.68))
    wrist = Vector((x * 0.98, SHOULDER.y - 0.22 + stride, 0.17))
    # shoulder blade and the heavy upper arm (deltoid / triceps), fused into the chest
    b.add(nh.ellipsoid(tuple(sh + Vector((-sx * 0.03, 0.02, 0.10))), (0.12, 0.22, 0.26)), c)
    b.add(nh.ellipsoid(tuple(sh.lerp(elbow, 0.5) + Vector((0, 0.02, 0))), (0.15, 0.19, 0.30)), c)
    b.add(nh.tube([tuple(sh), tuple(elbow)], [0.16, 0.13], sides=14), c)
    # elbow point (olecranon) and the forearm, thick and tapering to the wrist
    b.add(nh.ellipsoid(tuple(elbow + Vector((0, 0.06, 0.02))), (0.09, 0.09, 0.10)), c)
    b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)], [0.12, 0.088, 0.068], sides=14), lc)
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.2) + Vector((0, -0.01, 0))), (0.11, 0.12, 0.19)), lc)
    # the hand: a broad pad on the backs of the curled fingers
    hand = wrist + Vector((0, -0.05, -0.08))
    b.add(nh.ellipsoid(tuple(hand), (0.095, 0.12, 0.085)), lc)
    b.add(nh.ellipsoid(tuple(wrist.lerp(hand, 0.5)), (0.085, 0.09, 0.10)), lc)
    for a in (-0.35, 0.0, 0.35):
        k = hand + Vector((sx * a * 0.17 + 0.0, -0.07, -0.02))
        b.add(nh.ellipsoid(tuple(k), (0.035, 0.05, 0.05)), lc)
        # claws curled down and back under the knuckles
        _claw(s, k + Vector((0, -0.02, 0.0)), Vector((sx * a * 0.2, 0.55, -0.35)), 0.11)


def leg_hind(b, L, x, stride):
    """Short, stout hind leg with a massive thigh; the foot semi-plantigrade, three clawed toes."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    lc = q.colour_of(s, q.LEG)
    sx = 1 if x > 0 else -1
    hip = Vector((x * 0.85, HIP.y, HIP.z))
    knee = Vector((x * 1.02, HIP.y - 0.07 + stride * 0.4, 0.42))
    hock = Vector((x * 0.98, HIP.y + 0.05 + stride * 0.7, 0.19))
    foot = Vector((x * 0.98, HIP.y - 0.02 + stride * 0.8, 0.05))
    # thigh and buttock as one heavy mass down to the knee
    b.add(nh.ellipsoid(tuple(hip.lerp(knee, 0.40) + Vector((0, 0.03, 0.02))), (0.18, 0.25, 0.30)), c)
    b.add(nh.tube([tuple(hip), tuple(knee)], [0.17, 0.13], sides=14), c)
    # shank, swelling below the knee, to the heel
    b.add(nh.tube([tuple(knee), tuple(knee.lerp(hock, 0.5)), tuple(hock)], [0.12, 0.10, 0.075], sides=14), lc)
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.35)), (0.10, 0.115, 0.16)), lc)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.03, 0.0))), (0.06, 0.06, 0.07)), lc)   # heel
    # short broad foot to the toes
    b.add(nh.tube([tuple(hock), tuple(foot), tuple(foot + Vector((0, -0.08, -0.01)))], [0.07, 0.075, 0.06], sides=12,
                  scale_xy=(1.25, 0.8)), lc)
    for a in (-0.4, 0.0, 0.4):
        tip = foot + Vector((sx * a * 0.14, -0.11 - 0.02 * (1 - abs(a)), -0.015))
        b.add(nh.ellipsoid(tuple(tip + Vector((0, 0.03, 0.01))), (0.03, 0.045, 0.03)), lc)
        _claw(s, tip, Vector((sx * a * 0.3, -1.0, -0.35)), 0.075)


# ---------------------------------------------------------------- head and face
# Face from the Bogdanov restorations (C. brevirostris DB24, C. goldfussi DB1) and the Anisodon grande
# museum models (Commons "Anisodon grande models"): a short, deep horse/tapir head; a blunt, rounded
# muzzle ending in a broad nose pad with two big nostrils facing forward-out; a fleshy upper lip
# overhanging a small lower lip (adults shed the incisors: lips + gum pad); deep, rounded cheeks over
# the massive jaw; a fairly small eye about mid-head under a brow ridge; upright oval ears behind it.

# head profile, in head lengths along the head axis: (t, top u, bottom u, half-width)
HEAD = [
    (-0.04, 0.182, -0.14, 0.149),
    (0.06, 0.294, -0.308, 0.19),
    (0.18, 0.343, -0.504, 0.218),
    (0.31, 0.35, -0.546, 0.224),
    (0.44, 0.301, -0.462, 0.201),
    (0.57, 0.266, -0.392, 0.172),
    (0.7, 0.256, -0.364, 0.149),
    (0.82, 0.252, -0.35, 0.147),
    (0.91, 0.245, -0.336, 0.155),
    (0.97, 0.227, -0.301, 0.155),
    (1.01, 0.196, -0.238, 0.144),
    (1.035, 0.112, -0.168, 0.098),
]
NOSTRIL = (1.02, 0.098, 0.042)   # t, side, u of each nostril (head lengths)
MOUTH = [(0.76, -0.203), (0.84, -0.224), (0.92, -0.238), (0.98, -0.238), (1.03, -0.217)]  # mouth line (t, u)


def _frame(L):
    return Matrix((Vector((1, 0, 0)), L.F, L.U)).transposed()


def _local(L, co):
    """Model point -> (t, side, u) in head lengths."""
    d = Vector(co) - L.hb
    HL = L.s.head_len
    return d.dot(L.F) / HL, d.x / HL, d.dot(L.U) / HL


def _head_loft(L, sides=24):
    """The head as one loft of egg-shaped rings: narrower over the nasal bones than across the jaw."""
    HL = L.s.head_len
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in HEAD:
        mid, hh = (top + bot) / 2, (top - bot) / 2
        narrow = 0.12 + 0.20 * nh.smoothstep(0.3, 0.7, t)   # face: nasal bridge narrower than the cheeks
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = w * ca * (1 - narrow * max(0.0, sa) ** 1.5) * (1 + 0.06 * max(0.0, -sa))
            ring.append(bm.verts.new(Vector(L.h(t, x, mid + hh * sa))))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def neck_head(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    R = _frame(L)

    def ell(t, sd, u, r, col=c):
        b.add(nh.ellipsoid(L.h(t, sd, u), tuple(x * HL for x in r), subdivisions=3, rotation=R), col)

    # neck, as before, into the back of the skull and the deep throat
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    mc = q.colour_of(s, q.MANE)
    for i in range(6):
        t = i / 5
        p = n0.lerp(n1, 0.05 + t * 0.8) + Vector((0, 0, 1)) * (s.neck_r[0] * (1 - t) + s.neck_r[1] * t) * 0.75
        b.add(nh.ellipsoid(tuple(p + Vector((0, 0, s.mane * 0.4))), (0.025 + s.mane * 0.15, s.neck_len * 0.13 + 0.03,
                                                                     s.mane * 0.7)), mc)
    b.add(_head_loft(L), c)
    for sx in (-1, 1):
        ell(0.27, sx * 0.149, -0.224, (0.086, 0.17, 0.21))        # masseter: the deep, round cheek over the jaw
        ell(0.43, sx * 0.155, 0.091, (0.057, 0.14, 0.056))        # zygomatic arch, a ridge under the eye
        ell(0.42, sx * 0.13, 0.25, (0.055, 0.12, 0.045))      # brow ridge over the eye
        ell(0.09, sx * 0.145, 0.19, (0.05, 0.05, 0.05))          # ear base
        ell(0.995, sx * 0.103, 0.07, (0.063, 0.045, 0.091))        # nostril wing (alar fold)
        ell(0.90, sx * 0.115, -0.133, (0.057, 0.1, 0.098))        # fleshy upper-lip sides
    ell(0.99, 0, -0.126, (0.138, 0.07, 0.105))                    # mobile upper lip, overhanging
    ell(0.94, 0, -0.285, (0.09, 0.06, 0.06))                  # small lower lip and chin, set back
    ell(1.01, 0, 0.028, (0.144, 0.04, 0.14))                  # broad nose pad


def sculpt(L):
    """Displacement of the fused skin (model units): nostril pits, the mouth crease, the hollow above the eye."""
    s = L.s
    HL = s.head_len
    noses = [Vector(L.h(NOSTRIL[0], sx * NOSTRIL[1], NOSTRIL[2])) for sx in (-1, 1)]
    mouth = []
    for (t0, u0), (t1, u1) in zip(MOUTH, MOUTH[1:]):
        for j in range(4):
            f = j / 4
            t, u = t0 + (t1 - t0) * f, u0 + (u1 - u0) * f
            mouth.append((t, u))
    mouth.append(MOUTH[-1])

    def f(co, n):
        t, sd, u = _local(L, co)
        if t < 0.55:
            return 0.0
        d = 0.0
        for p in noses:   # comma-shaped pits: taller than wide
            v = co - p
            vt, vu = v.dot(L.F), v.dot(L.U)
            r2 = (v.x / (0.036 * HL)) ** 2 + (vu / (0.058 * HL)) ** 2 + (vt / (0.06 * HL)) ** 2
            d -= 0.045 * HL * math.exp(-r2 * 1.0)
        if abs(sd) > 0.05 or u < -0.21:
            best = min((t - mt) ** 2 + (u - mu) ** 2 for mt, mu in mouth)
            d -= 0.03 * HL * math.exp(-best / (0.014 ** 2))
        return d

    return f


def face_colour(L):
    s = L.s
    noses = [Vector(L.h(NOSTRIL[0], sx * NOSTRIL[1], NOSTRIL[2])) for sx in (-1, 1)]
    muzzle = (0.70, 0.64, 0.55)
    dark = (0.08, 0.06, 0.05)
    lip = (0.24, 0.20, 0.18)

    mouth = []
    for (t0, u0), (t1, u1) in zip(MOUTH, MOUTH[1:]):
        mouth += [(t0 + (t1 - t0) * j / 4, u0 + (u1 - u0) * j / 4) for j in range(4)]
    mouth.append(MOUTH[-1])

    def pat(co, n, c, _s):
        t, sd, u = _local(L, co)
        if t < -0.1 or t > 1.2 or abs(sd) > 0.35 or u < -0.5 or u > 0.45:
            return c
        # paler cheeks and muzzle
        c = nh.lerp(c, muzzle, 0.85 * nh.smoothstep(0.45, 0.8, t) + 0.35 * nh.smoothstep(0.0, -0.28, u)
                    * nh.smoothstep(0.1, 0.4, t))
        # darker brow / forehead
        c = nh.lerp(c, s.dark, 0.35 * nh.smoothstep(0.17, 0.34, u) * nh.smoothstep(0.75, 0.4, t))
        if t > 0.6:
            best = min((t - mt) ** 2 + (u - mu) ** 2 for mt, mu in mouth)
            c = nh.lerp(c, dark, 0.85 * math.exp(-best / 0.0005))
            for p in noses:
                d = (Vector(co) - p).length / s.head_len
                c = nh.lerp(c, dark, nh.smoothstep(0.075, 0.035, d))
            c = nh.lerp(c, lip, 0.8 * nh.smoothstep(0.94, 1.0, t))      # dark, bare nose pad and lips
        return c

    return pat


def ear(mb, L, sx):
    """Upright oval ear with a rounded tip, cupped open forward-outward; dark inside."""
    s = L.s
    HL = s.head_len
    ln, wd, th, cup = 0.34 * HL, 0.10 * HL, 0.026 * HL, 0.065 * HL
    bm = nh.ellipsoid((0, 0, 0), (th, wd, ln * 0.5), subdivisions=3)
    col = bm.loops.layers.color.new("Col")
    coat, inner = s.coat, (0.20, 0.15, 0.12)
    for v in bm.verts:
        y, z = v.co.y / wd, (v.co.z / (ln * 0.5))
        # widest a little above the base, rounded tip
        v.co.y *= 1.0 - 0.45 * max(0.0, z) ** 2
        v.co.x -= cup * (1 - min(1.0, y * y)) * (0.4 + 0.6 * (1 - abs(z)))
        v.co.z += ln * 0.5
    for f in bm.faces:
        for lp in f.loops:
            inside = lp.vert.normal.x > 0.25 and lp.vert.co.z > ln * 0.12
            k = 0.85 if inside else 0.0
            cc = nh.lerp(coat, inner, k)
            lp[col] = (cc[0], cc[1], cc[2], 1.0)
    base = Vector(L.h(0.08, sx * 0.155, 0.28))
    up = Vector((sx * 0.55, 0.2, 1.0)).normalized()                   # up, a little out and back
    out = Vector((sx * 0.75, -1.0, 0.0))
    out = (out - up * out.dot(up)).normalized()                        # the opening faces forward-outward
    side = up.cross(out).normalized()
    nh.transform(bm, Matrix((out, side, up)).transposed().to_4x4())
    nh.transform(bm, Matrix.Translation(base))
    mb.add(bm)


def head_details(mb, L, surf):
    for sx in (-1, 1):
        ear(mb, L, sx)


def fuse_sculpt(b, voxel, smooth, smooth_factor, max_tris, disp, keep):
    """nh.MeshBuilder.fuse, plus a displacement of the smoothed skin (disp(co, n) -> offset along the
    normal) before decimating, and a decimation that spares the head (keep(co) -> 0..1)."""
    from mathutils.bvhtree import BVHTree
    src = b.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    col = b.col
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = voxel
    rem.adaptivity = 0.0
    sm = obj.modifiers.new("smooth", "SMOOTH")
    sm.factor = smooth_factor
    sm.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    for v in m2.vertices:
        d = disp(v.co, v.normal)
        if d:
            v.co = v.co + v.normal * d
    o2 = bpy.data.objects.new("_fuse_sc", m2)
    bpy.context.scene.collection.objects.link(o2)
    vg = o2.vertex_groups.new(name="keep")
    for v in m2.vertices:
        vg.add([v.index], keep(v.co), "REPLACE")
    n = len(m2.polygons)
    m2.calc_loop_triangles()
    n = len(m2.loop_triangles)
    dec = o2.modifiers.new("decimate", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.ratio = min(1.0, max_tris / max(n, 1))
    dec.vertex_group = "keep"
    dec.invert_vertex_group = True
    dec.vertex_group_factor = 3.0
    dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(4):   # the protected head makes the plain ratio undershoot: refine it
        got = sum(len(p.vertices) - 2 for p in o2.evaluated_get(dg).data.polygons)
        if abs(got - max_tris) < max_tris * 0.03:
            break
        dec.ratio = min(1.0, dec.ratio * max_tris / max(got, 1))
        dg.update()
    out = bmesh.new()
    out.from_mesh(o2.evaluated_get(dg).to_mesh())
    o2.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(o2)
    bpy.data.meshes.remove(m2)
    vert_col = {}
    for v in out.verts:
        hit, _n, idx, _d = tree.find_nearest(v.co)
        if idx is None:
            vert_col[v] = (0.5, 0.5, 0.5)
            continue
        f = src.faces[idx]
        ls = f.loops
        a, bb, cc = (lp.vert.co for lp in ls)
        w = nh._barycentric(hit, a, bb, cc)
        vert_col[v] = tuple(sum(w[k] * ls[k][col][i] for k in range(3)) for i in range(3))
    out_col = out.loops.layers.color.new("Col")
    for f in out.faces:
        f.smooth = True
        for lp in f.loops:
            c = vert_col[lp.vert]
            lp[out_col] = (c[0], c[1], c[2], 1.0)
    src.free()
    b.bm = bmesh.new()
    b.col = b.bm.loops.layers.color.new("Col")
    return out


def build(s):
    """nh_neo_quad.build with this script's head: the fused skin is sculpted (nostrils, mouth) and the
    head keeps more of the triangle budget when decimated."""
    s._claws.clear()
    L = Layout(s)
    s.pattern = face_colour(L)
    s.extra_details = head_details
    b = nh.MeshBuilder()
    torso(b, L)
    gy = s.girth[0]
    leg_front(b, L, -gy * 0.62, -s.stride)
    leg_front(b, L, gy * 0.62, s.stride * 0.8)
    leg_hind(b, L, -gy * 0.62, s.stride * 0.7)
    leg_hind(b, L, gy * 0.62, -s.stride)
    neck_head(b, L)
    q.tail(b, L)

    def keep(co):
        t, sd, u = _local(L, co)
        return nh.smoothstep(0.0, 0.5, t) * (1.0 if u > -0.6 else 0.0)

    # a finer voxel (more smoothing passes, so the body's joins stay as soft) for the face's detail
    fused = fuse_sculpt(b, s.voxel * q.DETAIL * 0.7, q.SMOOTH * 2, 0.6, int(s.max_tris * q.TRIS), sculpt(L), keep)
    fused.normal_update()
    if s.shag > 0:
        for v in fused.verts:
            if v.co.z < 0.03 or _local(L, v.co)[0] > 0.0:   # the face stays smooth
                continue
            a = s.shag * (0.6 + 0.4 * noise.noise(v.co * 9.0)) * max(0.0, noise.noise(Vector((v.co.x * 30, v.co.y * 30, v.co.z * 8))))
            v.co += v.normal * a + Vector((0, 0, -a * 0.6))
        fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for lp in f.loops:
            c = lp[col]
            nc = q.shade(s, lp.vert.co, lp.vert.normal, (c[0], c[1], c[2]))
            lp[col] = (nc[0], nc[1], nc[2], 1.0)
    surf = q.Surface(fused)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    mb = nh.MeshBuilder()
    mb.add(fused)
    q.details(mb, L, surf)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


SPEC = q.Spec(
    name="AnisodonGrande",
    leg_f=0.62, leg_h=0.42, length=0.92, girth=(0.33, 0.42),
    leg_r=(0.11, 0.12), leg_taper=0.6, foot="knuckle", stride=0.13,
    neck_len=0.68, neck_angle=20, neck_r=(0.20, 0.145),
    head_len=0.40, head_r=(0.11, 0.15), snout_r=(0.068, 0.092), head_pitch=30, jaw=1.3,
    eye_t=0.46, eye_u=0.45, eye_r=0.02,
    ears="point", ear_size=0.12, lips=0.0,
    tail_len=0.08, tail_r=0.035, tail_droop=0.9,
    coat=(0.45, 0.36, 0.25), dark=(0.27, 0.21, 0.15), pale=(0.68, 0.61, 0.49), skin=(0.36, 0.29, 0.22),
    mane=0.0, mane_col=(0.32, 0.25, 0.17), shag=0.005, voxel=0.024, max_tris=6800,
    countershade=0.55,
)

if __name__ == "__main__":
    # this script's own trunk, legs and layout (the shared module stays unchanged on disk)
    q.Layout = Layout
    q.torso = torso
    q.leg_front = leg_front
    q.leg_hind = leg_hind
    q.neck_head = neck_head
    q.build = build
    q.main(SPEC)

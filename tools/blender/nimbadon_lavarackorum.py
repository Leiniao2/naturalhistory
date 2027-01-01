"""
Procedural Nimbadon lavarackorum (Middle Miocene of Riversleigh, Australia) for
map colonies: a sheep-sized, tree-climbing diprotodontid, a distant relative of
wombats and koalas.

A heavy, round-bodied marsupial with a big, short-snouted head, small round
ears, strong curved claws for climbing, almost no tail and thick brown fur.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (NimbadonLavarackorumRest.fbx, species.json restModel). This script
bypasses nh_neo_quad.build() with its own nb_build() (for the lofted, sculpted head and a
head-weighted decimate), so it needed its own copy of the rest_spec()/Layout(rs)/leg_*_rest/
tail_rest branch that nh_neo_quad.build() added for the generic case (see ursus_maritimus.py and
diprotodon_optatum.py for that mechanism); everything downstream already reads off L, so it
settles down with the rest of the body once L itself is built from the lowered spec.

Usage:
  blender --background --python tools/blender/nimbadon_lavarackorum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/NimbadonLavarackorum.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

def _coat(co, n, c, s):
    """Schouten 2012 / koala-wombat pattern: rufous-brown coat, darker back and face mask,
    cream chest and belly, dark hands and feet, black nose pad."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    off = (d - L.F * d.dot(L.F)).length
    if -0.1 < t < 1.1 and off < s.head_r[1] * 1.8:                 # darker face, darkest mask over the muzzle
        c = nh.lerp(c, MASK, 0.35 + 0.45 * nh.smoothstep(0.3, 0.65, t))
    if co.z < s.leg_f * 0.30:                                       # dark hands and feet
        c = nh.lerp(c, s.dark, 0.7 * nh.smoothstep(s.leg_f * 0.30, s.leg_f * 0.12, co.z))
    if n.z < -0.15 and co.z > s.leg_f * 0.75 and co.y < L.yh:       # cream chest and belly
        c = nh.lerp(c, CREAM, 0.75 * nh.smoothstep(-0.15, -0.55, n.z))
    if abs(co.x) < s.girth[0] * 0.4 and co.y < L.ys + 0.05 and n.y < -0.3 and L.zf - s.girth[1] * 1.1 < co.z < L.zf + s.girth[1] * 0.2:
        c = nh.lerp(c, CREAM, 0.6 * nh.smoothstep(-0.3, -0.7, n.y))  # pale throat / chest bib
    return c


NOSE = (0.08, 0.07, 0.07)
MASK = (0.17, 0.11, 0.08)   # Schouten: blackish-brown muzzle and cheeks
CREAM = (0.80, 0.72, 0.58)


def _hand_claws(mb, L, surf):
    """Black et al. 2012: very large, recurved, laterally compressed manual claws (unguals ~4 cm,
    plus a keratin sheath): five long hooked claws on each hand, smaller ones on the feet."""
    s = L.s
    gy = s.girth[0]
    r = s.leg_r[0] * s.leg_taper * 1.15 * s.foot_r
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        foot = Vector((x, L.ys + st, 0.0))
        sole = foot + Vector((0, -r * 1.6, 0))
        for a in (-0.7, -0.35, 0.0, 0.35, 0.7):
            root = sole + Vector((math.sin(a) * r * 0.95, -math.cos(a) * r * 0.4 - r * 0.25, r * 0.42))
            mb.add(q.bent_tube(root, (math.sin(a) * 0.15, -1.0, 0.25), r * 0.7, r * 0.22,
                               bend=(0, 0.2, -1.5), tip_r=0.002, flat=1.0), q.CLAW, alpha=nh.HORN_ALPHA)


# ---------------------------------------------------------------- face (species-specific)
# The head is one lofted skull-and-muzzle shape instead of fused balls (the approach of
# diprotodon_optatum.py), sculpted after fusing (nose pad, nostrils, lips, eye sockets, brow, cheek
# and jaw edges) and decimated with its own, finer triangle budget. Built from the AL90 skulls
# (Black & Hand 2010: skull ~21 cm long, zygomatic breadth ~10.5 cm, deep mandible, narrow rostrum
# ending in a bulbous snout, orbit at about mid-length), Schouten's restoration (deep koala-like
# face, dark face mask, big bare black nose pad, eye at mid-side, rounded ears with pale insides at
# the top back corners) and the common wombat's face as the living model. Units: head lengths
# (t along the head axis from the back of the skull (0) to the nose (1), x sideways, u up).

BODY_TRIS = 7800
HEAD_TRIS = 4600
NOSE_PAD = (0.07, 0.06, 0.06)
LIP = (0.36, 0.26, 0.19)
EYE = dict(t=0.52, u=0.12, r=0.015)
NOSTRIL = dict(t=0.985, x=0.07, u=0.035)
MOUTH_U = -0.12
EYE_K = 1.35          # socket / brow scale relative to diprotodon's (smaller head, relatively bigger eye)

# (t, top u, bottom u, half-width over the top, half-width below): a deep cranium with wide cheek
# arches, the rostrum narrowing in front of the eye and swelling again into the bulbous nose
HEAD = (
    (-0.10, 0.29, -0.30, 0.32, 0.32), (0.04, 0.36, -0.37, 0.37, 0.41), (0.22, 0.375, -0.40, 0.38, 0.47),
    (0.40, 0.33, -0.37, 0.32, 0.42), (0.55, 0.265, -0.33, 0.23, 0.29), (0.70, 0.235, -0.285, 0.185, 0.215),
    (0.82, 0.235, -0.26, 0.185, 0.195), (0.91, 0.24, -0.25, 0.195, 0.195), (0.96, 0.23, -0.235, 0.185, 0.185),
    (0.99, 0.205, -0.205, 0.165, 0.165), (1.00, 0.145, -0.15, 0.12, 0.12),
)


def _key(t):
    for (t0, *a), (t1, *b) in zip(HEAD, HEAD[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return [x + (y - x) * k for x, y in zip(a, b)]
    return list(HEAD[-1 if t > 0.5 else 0][1:])


def _hf(L, co):
    """(t, x, u) of a point in the head frame, in head lengths."""
    HL = L.s.head_len
    d = Vector(co) - L.hb
    return d.dot(L.F) / HL, co[0] / HL, d.dot(L.U) / HL


def _at(L, t, x, u):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((x * HL, 0, 0)) + L.U * (u * HL)


def head_loft(L, rings=60, sides=40):
    bm = bmesh.new()
    loops = []
    t0, t1 = HEAD[0][0], HEAD[-1][0]
    for i in range(rings + 1):
        t = t0 + (t1 - t0) * (1 - (1 - i / rings) ** 1.4)   # denser toward the nose
        top, bot, wt, wb = _key(t)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s_ = math.cos(a), math.sin(a)
            e = 2.4 if s_ < 0 else 2.2
            w = wb + (wt - wb) * nh.smoothstep(-0.9, 0.9, s_)
            x = w * math.copysign(abs(c) ** (2 / e), c)
            u = (top if s_ >= 0 else -bot) * math.copysign(abs(s_) ** (2 / e), s_)
            ring.append(bm.verts.new(_at(L, t, x, u)))
        loops.append(ring)
    for a_, c_ in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a_[k], a_[j], c_[j], c_[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def nb_neck_head(b, L):
    """The short thick neck (as the builder's) and the lofted head."""
    s = L.s
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), s.coat)
    b.add(head_loft(L), s.coat)


def _pad_edge(u, x):
    return 0.835 + 0.045 * nh.smoothstep(0.03, 0.17, u) - 0.02 * nh.smoothstep(0.08, 0.16, abs(x))


def _nose_mask(t, x, u):
    """The bare nose pad: the top front of the muzzle, its back edge curving down the sides."""
    edge = _pad_edge(u, x)
    return nh.smoothstep(edge - 0.012, edge + 0.012, t) * nh.smoothstep(-0.07, -0.045, u)


def sculpt_face(bm, L):
    """Displaces the skin; returns {vert: (darkness, nose, lip)}."""
    from mathutils.bvhtree import BVHTree
    HL = L.s.head_len
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    eyes = []
    for sx in (-1, 1):
        loc, nrm, _i, _d = tree.ray_cast(_at(L, EYE["t"], 0, EYE["u"]), Vector((sx, 0, 0)))
        eyes.append((loc, nrm.normalized()))
    nos = []
    for sx in (-1, 1):
        o = _at(L, 0.80, sx * NOSTRIL["x"], NOSTRIL["u"])
        loc, nrm, _i, _d = tree.ray_cast(o, (L.F + Vector((sx * 0.25, 0, 0))).normalized())
        nos.append((loc, nrm.normalized(), sx))
    paint = {}
    moves = []
    up = L.U
    k = EYE_K
    for v in bm.verts:
        t, x, u = _hf(L, v.co)
        if t < -0.12:
            continue
        n = v.normal
        disp, g, lip = 0.0, 0.0, 0.0
        nose = _nose_mask(t, x, u)
        if nose > 0 or t > 0.84:   # the pad's raised back rim where the fur stops
            edge = _pad_edge(u, x)
            disp += 0.007 * HL * math.exp(-((t - edge) / 0.018) ** 2) * nh.smoothstep(-0.075, -0.035, u)
        # eye: a socket under a brow, a soft lower lid
        for (ep, en) in eyes:
            d = v.co - ep
            if d.length > 0.12 * k * HL:
                continue
            fwd, vert = d.dot(L.F) / HL / k, d.dot(up) / HL / k
            r0 = math.hypot(fwd / 1.3, vert)
            disp -= 0.012 * k * HL * math.exp(-(r0 / 0.032) ** 2)
            disp += 0.018 * k * HL * math.exp(-((fwd + 0.005) / 0.07) ** 2 - ((vert - 0.048) / 0.022) ** 2)   # brow
            disp += 0.007 * k * HL * math.exp(-((fwd - 0.006) / 0.045) ** 2 - ((vert + 0.04) / 0.014) ** 2)   # lower lid
            g = max(g, 0.7 * math.exp(-(r0 / 0.03) ** 2))
        # nostrils: comma slits on the front of the pad, curving out and down at the bottom
        for (np_, nn, sx) in nos:
            d = v.co - np_
            if d.length > 0.12 * HL:
                continue
            side = Vector((sx, 0, 0))
            du = d.dot(up) / HL
            dx = d.dot(side) / HL
            dx_c = dx - 0.35 * max(0.0, -du) - 0.6 * du * du / 0.05
            along = math.exp(-((du + 0.005) / 0.04) ** 4)
            slit = along * math.exp(-(dx_c / 0.022) ** 2)
            rim = along * math.exp(-((abs(dx_c) - 0.03) / 0.011) ** 2)
            disp += -0.045 * HL * slit + 0.008 * HL * rim
            g = max(g, 2.5 * slit)
        # the groove down the middle of the pad to the lip
        if t > 0.9 and abs(x) < 0.05 and -0.13 < u < 0.0:
            w = math.exp(-(x / 0.016) ** 2) * nh.smoothstep(0.92, 0.98, t) * nh.smoothstep(0.0, -0.035, u)
            disp -= 0.011 * HL * w
            g = max(g, 0.6 * w)
        # mouth: the lip line round the muzzle; the furred upper lip overhangs it, a firm chin below
        if t > 0.60:
            fade = nh.smoothstep(0.60, 0.70, t)
            mu = MOUTH_U - 0.04 * (1 - nh.smoothstep(0.64, 0.95, t))
            du = u - mu
            groove = math.exp(-(du / 0.013) ** 2)
            ulip = math.exp(-((du - 0.04) / 0.03) ** 2) * nh.smoothstep(0.7, 0.9, t)
            chin = math.exp(-((du + 0.035) / 0.02) ** 2)
            disp += fade * (-0.012 * HL * groove + 0.007 * HL * ulip + 0.005 * HL * chin)
            g = max(g, 1.1 * fade * groove)
            lip = max(lip, fade * ulip * (1 - nose))
        # the wide cheek arch: a ridge below and behind the eye with a hollow under it
        if 0.05 < t < 0.68 and abs(x) > 0.15:
            ct = (t - 0.32) / 0.17
            disp += 0.022 * HL * math.exp(-ct * ct - ((u + 0.03) / 0.06) ** 2)
            disp -= 0.010 * HL * math.exp(-ct * ct - ((u + 0.13) / 0.03) ** 2)
        # the back edge of the deep jaw
        if -0.1 < t < 0.4 and u < 0.05 and abs(x) > 0.1:
            jt = 0.10 + 0.12 * nh.smoothstep(0.0, -0.34, u)
            dj = t - jt
            band = nh.smoothstep(0.05, -0.02, u) * nh.smoothstep(-0.38, -0.28, u)
            wj = math.exp(-(dj / 0.03) ** 2) * band
            disp -= 0.012 * HL * wj
            disp += 0.009 * HL * math.exp(-((dj - 0.05) / 0.04) ** 2) * band
            g = max(g, 0.2 * wj)
        if disp:
            moves.append((v, n * disp))
        if g > 0.03 or nose > 0.01 or lip > 0.03:
            paint[v] = (g, nose, lip)
    for v, mv in moves:
        v.co += mv
    bm.normal_update()
    return paint


def _head_weight(L, co):
    return nh.smoothstep(-0.12, 0.02, _hf(L, co)[0])


def _refine_head(bm, L):
    """Splits the fused head faces once, so the small sculpted features (nostrils, lids) have room."""
    faces = [f for f in bm.faces if all(_hf(L, v.co)[0] > -0.18 for v in f.verts)]
    edges = list({e for f in faces for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])


def _decimate_part(bm, L, head, target):
    """Collapse-decimates only the head (head=True) or only the rest, so each gets its own budget."""
    import bpy
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    vg = obj.vertex_groups.new(name="part")
    inside = [v.index for v in mesh.vertices if (_head_weight(L, v.co) > 0.5) == head]
    vg.add(inside, 1.0, "REPLACE")
    dec = obj.modifiers.new("dec", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.vertex_group = "part"
    n0 = sum(len(p.vertices) - 2 for p in mesh.polygons)
    keep = n0 - 2 * len(inside)
    ratio = (keep + target) / n0
    dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(8):
        dec.ratio = min(1.0, ratio)
        dg.update()
        n = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
        if abs((n - keep) - target) < target * 0.03:
            break
        ratio *= (keep + target) / max(n, 1)
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def set_eye(mb, p, n, L):
    """A small dark-brown eye sunk in its socket, the lids hugging it."""
    n = n.normalized()
    up = L.U - n * L.U.dot(n)
    up.normalize()
    side = up.cross(n).normalized()
    rot = Matrix((side, up, n)).transposed()
    r_ = EYE["r"]
    c = p - n * r_ * 0.2
    mb.add(nh.ellipsoid(tuple(c), (r_ * 1.1, r_ * 0.85, r_ * 0.55), subdivisions=2, rotation=rot), (0.36, 0.22, 0.10))
    look = (n * 0.9 + L.F * 0.3).normalized()
    mb.add(nh.ellipsoid(tuple(c + look * r_ * 0.42 + up * r_ * 0.05), (r_ * 0.5, r_ * 0.47, r_ * 0.2),
                        subdivisions=1, rotation=rot), (0.01, 0.01, 0.01))
    mb.add(nh.ellipsoid(tuple(c + look * r_ * 0.5 + up * r_ * 0.3 + side * r_ * 0.1), (r_ * 0.13,) * 3,
                        subdivisions=1), (0.9, 0.9, 0.86))
    skin = tuple(k * 0.55 for k in L.s.coat)
    for h in (0.85, -0.85):
        mb.add(nh.ellipsoid(tuple(p + up * r_ * h + n * r_ * 0.02), (r_ * 1.3, r_ * 0.26, r_ * 0.3),
                            subdivisions=2, rotation=rot), skin)


def ear(mb, L, sx):
    """A rounded ear, cupped open forward and out, at the top back corner of the skull (Schouten:
    larger and rounder than a wombat's, smaller than a koala's); pale inside."""
    HL = L.s.head_len
    top, _bot, wt, _wb = _key(0.12)
    base = _at(L, 0.07, sx * wt * 0.82, top * 1.0)
    el, er = 0.32 * HL, 0.13 * HL
    d = (Vector((sx * 0.8, 0.3, 0)) + Vector((0, 0, 1))).normalized()
    opening = (Vector((sx * 0.45, 0, 0)) + L.F * 0.9).normalized()
    opening = (opening - d * opening.dot(d)).normalized()
    bx = d.cross(opening).normalized()
    bm = bmesh.new()
    loops = []
    steps, sides = 9, 14
    for i in range(steps + 1):
        s_ = i / steps
        pos = base + d * (el * s_ - er * 0.7)
        rad = er * (0.85 + 0.5 * math.sin(s_ * math.pi * 0.8)) * (1 - s_ ** 2.4) ** 0.5 + 0.0015
        cup = 0.8 * nh.smoothstep(0.15, 0.4, s_) * (1 - nh.smoothstep(0.75, 0.98, s_))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            rr = rad * (1 - cup * max(0.0, ca) ** 2 * 1.5)
            ring.append(bm.verts.new(pos + opening * (ca * rr * 0.7) + bx * (sa * rr * 1.2)))
        loops.append(ring)
    for a_, c_ in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a_[k], a_[j], c_[j], c_[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    coat, pale = L.s.dark, L.s.pale
    mb.add(bm, lambda co, n_: nh.lerp(coat, pale, 0.3 * nh.smoothstep(0.3, 0.9, n_.dot(opening))))
    mid = base + d * el * 0.42
    rot = Matrix((bx, d, opening)).transposed()
    mb.add(nh.ellipsoid(tuple(mid + opening * er * 0.02), (er * 0.7, el * 0.32, er * 0.1), subdivisions=2,
                        rotation=rot), (0.55, 0.42, 0.33))


def nb_build(s):
    """nh_neo_quad.build with the lofted, sculpted head and a head-weighted decimate."""
    s._claws.clear()
    rs = q.rest_spec(s) if s.rest else s   # REST: everything below built from this lowered copy
    L = q.Layout(rs)
    b = nh.MeshBuilder()
    q.torso(b, L)
    gy = rs.girth[0]
    if rs.rest:
        q.leg_front_rest(b, L, -gy * 0.62)
        q.leg_front_rest(b, L, gy * 0.62)
        q.leg_hind_rest(b, L, -gy * 0.62)
        q.leg_hind_rest(b, L, gy * 0.62)
    else:
        q.leg_front(b, L, -gy * 0.62, -s.stride)
        q.leg_front(b, L, gy * 0.62, s.stride * 0.8)
        q.leg_hind(b, L, -gy * 0.62, s.stride * 0.7)
        q.leg_hind(b, L, gy * 0.62, -s.stride)
    nb_neck_head(b, L)
    (q.tail_rest if rs.rest else q.tail)(b, L)
    fused = b.fuse(voxel=rs.voxel * q.DETAIL, smooth=q.SMOOTH, smooth_factor=0.6, max_tris=None)
    _refine_head(fused, L)
    fused.normal_update()
    face = sculpt_face(fused, L)
    if rs.shag > 0:   # the builder's coat roughness, faded out over the face so it stays crisp
        for v in fused.verts:
            if v.co.z < 0.03:
                continue
            a = rs.shag * (0.6 + 0.4 * noise.noise(v.co * 9.0)) * max(0.0, noise.noise(
                Vector((v.co.x * 30, v.co.y * 30, v.co.z * 8))))
            a *= 1 - nh.smoothstep(0.2, 0.55, _hf(L, v.co)[0])
            v.co += v.normal * a + Vector((0, 0, -a * 0.6))
        fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for lp in f.loops:
            c = lp[col]
            nc = q.shade(rs, lp.vert.co, lp.vert.normal, (c[0], c[1], c[2]))
            if lp.vert in face:
                g, nose, lip = face[lp.vert]
                nc = nh.lerp(nc, LIP, 0.25 * lip)
                nc = nh.lerp(nc, NOSE_PAD, nose)
                kk = 1 - 0.75 * min(1.0, g * 0.6)
                nc = (nc[0] * kk, nc[1] * kk, nc[2] * kk)
            lp[col] = (nc[0], nc[1], nc[2], 1.0)
    fused = _decimate_part(fused, L, False, BODY_TRIS)
    fused = _decimate_part(fused, L, True, HEAD_TRIS)
    fused.normal_update()
    for f in fused.faces:
        f.smooth = True
    surf = q.Surface(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        p, n = surf.hit(_at(L, EYE["t"], 0, EYE["u"]), (sx, 0, 0))
        set_eye(mb, p, n, L)
        ear(mb, L, sx)
    for tip, d, r in s._claws:
        mb.add(nh.tube([tuple(tip - d * r * 0.2), tuple(tip + d * r * 0.7)], [r * 0.32, 0.0], sides=6), q.CLAW,
               alpha=nh.HORN_ALPHA)
    if s.extra_details:
        s.extra_details(mb, L, surf)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}, "
          f"tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


SPEC = q.Spec(
    name="NimbadonLavarackorumRest" if REST else "NimbadonLavarackorum",
    rest=REST,
    # long, powerful forelimbs and shortened hindlimbs (FI 59 vs HI 50, IMI 119): the back is
    # highest at the shoulders and slopes down to a low rump
    leg_f=0.36, leg_h=0.23, length=0.60, girth=(0.22, 0.21), belly=1.05,   # b18: steeper shoulder-to-rump slope (skeleton)
    leg_r=(0.085, 0.072), leg_taper=0.72, foot="plantigrade", foot_r=1.1, stride=0.08,
    neck_len=0.08, neck_angle=28, neck_r=(0.19, 0.15),
    # skull ~21 cm long, ~10.5 cm across the zygomatic arches, narrow bulbous rostrum
    head_len=0.27, head_r=(0.12, 0.105), snout_r=(0.06, 0.075), head_pitch=18, cranium=1.05, jaw=1.35,
    eye_t=0.38, eye_u=0.45,
    ears="none", ear_size=0.10,   # ears: see ear() (crisp, cupped)
    tail_len=0.05, tail_r=0.035, tail_droop=0.9,
    coat=(0.47, 0.31, 0.19), dark=(0.27, 0.18, 0.12), pale=(0.70, 0.60, 0.46),
    countershade=0.5, pattern=_coat, extra_details=_hand_claws,
    shag=0.008, voxel=0.016, max_tris=3000,
)

if __name__ == "__main__":
    nh.run(lambda: nb_build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))

"""
Procedural Diprotodon optatum (Pleistocene of Australia) for map colonies: the
largest marsupial that ever lived, about the size of a hippopotamus.

A heavy, wombat-like quadruped with a deep barrel body, stout legs on broad
plantigrade feet turned slightly inward, a large head with a broad, blunt
muzzle and small eyes, small rounded ears and a stub tail. Brown coat with a
paler muzzle. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (DiprotodonOptatumRest.fbx, species.json restModel). This script
bypasses nh_neo_quad.build() with its own dip_build() (for the lofted, sculpted head and a
head-weighted decimate), so it needed its own copy of the rest_spec()/Layout(rs)/leg_*_rest branch
that nh_neo_quad.build() added for the generic case (see ursus_maritimus.py for that mechanism);
everything downstream (torso, head, sculpt, eyes, ears, claws) already reads off L, so it settles
down with the rest of the body once L itself is built from the lowered spec.

Usage:
  blender --background --python tools/blender/diprotodon_optatum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/DiprotodonOptatum.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import bmesh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

def dip_extra(b, L):
    """Fills the saddle between the withers and the back of the skull: the head sits straight on
    the shoulders (Bogdanov's restoration, the mounts: no visible neck)."""
    s = L.s
    hr = s.head_r
    nk = L.neck0.lerp(Vector(L.h(0.12)), 0.6)
    b.add(q.nh.ellipsoid(tuple(nk + Vector((0, 0, hr[1] * 0.05))), (hr[0] * 1.35, s.neck_len + hr[1] * 1.3, hr[1] * 1.15),
                         subdivisions=3), s.coat)


# Trunk profile from the side and above (Bogdanov's restoration, the Stromer and Paris skeletons,
# wombat as the living model): t runs from the base of the neck (0) to the rump (1).
# (t, top z, belly z, half width); the back rises to the mid-thorax, the belly hangs deep and
# the barrel is widest over the ribs, so from above it is an egg, not a sausage.
PROFILE = (
    (0.00, 0.80, 0.52, 0.24), (0.10, 0.92, 0.41, 0.31), (0.25, 0.99, 0.34, 0.37),
    (0.42, 1.00, 0.31, 0.40), (0.58, 0.98, 0.31, 0.395), (0.72, 0.94, 0.33, 0.36),
    (0.84, 0.86, 0.38, 0.31), (0.93, 0.74, 0.44, 0.24), (0.985, 0.62, 0.50, 0.14), (1.0, 0.57, 0.53, 0.06),
)


def _lerp_profile(t):
    for (t0, *a), (t1, *b) in zip(PROFILE, PROFILE[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return [x + (y - x) * k for x, y in zip(a, b)]
    return list(PROFILE[-1][1:])


def dip_torso(b, L):
    """One smooth trunk with egg-shaped cross-sections (fuller below, rounding into the back)."""
    s = L.s
    y0 = L.ys - 0.26
    y1 = L.yh + 0.27
    k = (L.s.leg_f + 2 * s.girth[1]) / 0.93  # profile heights are for leg_f 0.35 + girth 0.29 x 2
    bm = bmesh.new()
    rings, sides, n = [], 24, 26
    for i in range(n + 1):
        t = i / n
        top, bot, w = _lerp_profile(t)
        top, bot = top * k, bot * k
        cz, hz = (top + bot) / 2, (top - bot) / 2
        y = y0 + (y1 - y0) * t
        ring = []
        for j in range(sides):
            a = j / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = ca * w * (1.0 - 0.08 * sa)  # slightly narrower over the back than at the flanks/belly
            ring.append(bm.verts.new((x, y, cz + sa * hz)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            jj = (j + 1) % sides
            bm.faces.new([r0[j], r0[jj], r1[jj], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, s.coat)


# ---------------------------------------------------------------- face (species-specific)
# The head is one lofted skull-and-muzzle shape instead of fused balls, sculpted after fusing
# (nose pad, nostrils, lips, eye sockets, brow, cheek and jaw edges) and decimated with its own,
# finer triangle budget. Built from the skulls (Paris MNHN, Australian Museum: long deep skull,
# deep mandible, wide low zygomatic arches, orbit at mid-length), Bogdanov's restoration and the
# female-with-joey restoration (big bare wombat nose pad with comma nostrils over a broad furred
# upper lip, small eyes at mid-side, small rounded ears at the top back corners), and the common
# wombat's face as the living model. Units below are head lengths (t along the head axis from the
# back of the skull (0) to the nose (1), x sideways, u up from the axis).

BODY_TRIS = 13600
HEAD_TRIS = 5600
NOSE_PAD = (0.16, 0.15, 0.155)
LIP = (0.50, 0.42, 0.33)
EYE = dict(t=0.48, u=0.16, r=0.023)   # b18: 0.019 -> 0.023 (eye read as a pinhole at head-close-up)
NOSTRIL = dict(t=0.985, x=0.105, u=0.055)
MOUTH_U = -0.15

# (t, top u, bottom u, half-width over the top, half-width below): the side profile is long and
# deep with a flattish brow line, the jaw deepest under the cheek; from the front a broad flat-topped
# trapezoid, widest over the low cheek arches, the muzzle broad and squared, the nose pad blunt.
HEAD = (
    (-0.10, 0.29, -0.32, 0.33, 0.33), (0.04, 0.315, -0.38, 0.355, 0.40), (0.22, 0.31, -0.41, 0.355, 0.455),
    (0.40, 0.295, -0.37, 0.31, 0.42), (0.56, 0.28, -0.32, 0.27, 0.34), (0.70, 0.265, -0.29, 0.245, 0.285),
    (0.82, 0.265, -0.285, 0.255, 0.28), (0.91, 0.265, -0.28, 0.265, 0.28), (0.96, 0.255, -0.275, 0.255, 0.27),
    (0.99, 0.235, -0.255, 0.235, 0.25), (1.00, 0.17, -0.19, 0.17, 0.18),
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
            e = 2.6 if s_ < 0 else 2.3          # squarer jaw than brow
            w = wb + (wt - wb) * q.nh.smoothstep(-0.9, 0.9, s_)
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


def dip_neck_head(b, L):
    """The short thick neck (as the builder's) and the lofted head."""
    s = L.s
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(q.nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                    [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                    scale_xy=(0.85, 1.0)), s.coat)
    b.add(head_loft(L), s.coat)


def _nose_mask(t, x, u):
    """The bare nose pad: the top front of the muzzle, its back edge curving down the sides."""
    edge = 0.86 + 0.035 * q.nh.smoothstep(0.05, 0.22, u) - 0.02 * q.nh.smoothstep(0.1, 0.22, abs(x))
    return q.nh.smoothstep(edge - 0.012, edge + 0.012, t) * q.nh.smoothstep(-0.085, -0.06, u)


def sculpt_face(bm, L):
    """Displaces the full-resolution skin; returns {vert: (darkness, nose, lip)}."""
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
    for v in bm.verts:
        t, x, u = _hf(L, v.co)
        if t < -0.12:
            continue
        n = v.normal
        disp, g, lip = 0.0, 0.0, 0.0
        nose = _nose_mask(t, x, u)
        # the pad's raised back edge (a soft rim where the fur stops) and its slightly domed top
        if nose > 0 or t > 0.84:
            edge = 0.86 + 0.035 * q.nh.smoothstep(0.05, 0.22, u) - 0.02 * q.nh.smoothstep(0.1, 0.22, abs(x))
            disp += 0.006 * HL * math.exp(-((t - edge) / 0.018) ** 2) * q.nh.smoothstep(-0.09, -0.04, u)
        # eye: a socket under a heavy brow, a soft lower lid bag
        for (ep, en) in eyes:
            d = v.co - ep
            if d.length > 0.12 * HL:
                continue
            fwd, vert = d.dot(L.F) / HL, d.dot(up) / HL
            r0 = math.hypot(fwd / 1.3, vert)
            disp -= 0.012 * HL * math.exp(-(r0 / 0.032) ** 2)
            disp += 0.022 * HL * math.exp(-((fwd + 0.005) / 0.07) ** 2 - ((vert - 0.048) / 0.022) ** 2)   # brow
            disp += 0.008 * HL * math.exp(-((fwd - 0.006) / 0.045) ** 2 - ((vert + 0.04) / 0.014) ** 2)   # lower lid
            g = max(g, 0.7 * math.exp(-(r0 / 0.03) ** 2))
        # nostrils: big comma slits on the front of the pad, curving out and down at the bottom
        for (np_, nn, sx) in nos:
            d = v.co - np_
            if d.length > 0.12 * HL:
                continue
            side = Vector((sx, 0, 0))
            du = d.dot(up) / HL
            dx = d.dot(side) / HL
            dx_c = dx - 0.35 * max(0.0, -du) - 0.6 * du * du / 0.06   # the comma's tail curls out at the bottom
            along = math.exp(-((du + 0.005) / 0.05) ** 4)
            slit = along * math.exp(-(dx_c / 0.026) ** 2)
            rim = along * math.exp(-((abs(dx_c) - 0.034) / 0.012) ** 2)
            disp += -0.05 * HL * slit + 0.008 * HL * rim
            g = max(g, 2.5 * slit)
        # the groove down the middle of the pad to the lip (the philtrum)
        if t > 0.9 and abs(x) < 0.06 and -0.16 < u < 0.0:
            w = math.exp(-(x / 0.018) ** 2) * q.nh.smoothstep(0.92, 0.98, t) * q.nh.smoothstep(0.0, -0.04, u)
            disp -= 0.012 * HL * w
            g = max(g, 0.6 * w)
        # mouth: the lip line round the muzzle, dropping a little toward the corner; the broad furred
        # upper lip overhangs it, a firm chin below
        if t > 0.62:
            fade = q.nh.smoothstep(0.62, 0.72, t)
            mu = MOUTH_U - 0.035 * (1 - q.nh.smoothstep(0.66, 0.95, t))
            du = u - mu
            groove = math.exp(-(du / 0.014) ** 2)
            ulip = math.exp(-((du - 0.045) / 0.035) ** 2) * q.nh.smoothstep(0.7, 0.9, t)
            chin = math.exp(-((du + 0.04) / 0.022) ** 2)
            disp += fade * (-0.014 * HL * groove + 0.014 * HL * ulip + 0.006 * HL * chin)
            g = max(g, 1.1 * fade * groove)
            lip = max(lip, fade * ulip * (1 - nose))
        # the low cheek arch: a ridge below and in front of the eye with a hollow under it
        if 0.10 < t < 0.72 and abs(x) > 0.15:
            ct = (t - 0.38) / 0.17
            disp += 0.020 * HL * math.exp(-ct * ct - ((u + 0.02) / 0.06) ** 2)
            disp -= 0.010 * HL * math.exp(-ct * ct - ((u + 0.12) / 0.03) ** 2)
        # the back edge of the deep jaw: a crease from below the ear round the jowl
        if -0.1 < t < 0.4 and u < 0.05 and abs(x) > 0.1:
            jt = 0.10 + 0.12 * q.nh.smoothstep(0.0, -0.32, u)
            dj = t - jt
            band = q.nh.smoothstep(0.05, -0.02, u) * q.nh.smoothstep(-0.36, -0.26, u)
            wj = math.exp(-(dj / 0.03) ** 2) * band
            disp -= 0.014 * HL * wj
            disp += 0.010 * HL * math.exp(-((dj - 0.05) / 0.04) ** 2) * band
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
    return q.nh.smoothstep(-0.12, 0.02, _hf(L, co)[0])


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
    """A small dark eye sunk in its socket, the lids hugging it."""
    n = n.normalized()
    up = L.U - n * L.U.dot(n)
    up.normalize()
    side = up.cross(n).normalized()
    rot = Matrix((side, up, n)).transposed()
    r_ = EYE["r"]
    c = p - n * r_ * 0.35
    mb.add(q.nh.ellipsoid(tuple(c), (r_ * 1.15, r_ * 0.8, r_ * 0.55), subdivisions=2, rotation=rot), (0.12, 0.07, 0.04))
    look = (n * 0.9 + L.F * 0.3).normalized()
    mb.add(q.nh.ellipsoid(tuple(c + look * r_ * 0.42 + up * r_ * 0.05), (r_ * 0.45, r_ * 0.42, r_ * 0.2),
                          subdivisions=1, rotation=rot), (0.01, 0.01, 0.01))
    mb.add(q.nh.ellipsoid(tuple(c + look * r_ * 0.5 + up * r_ * 0.3 + side * r_ * 0.1), (r_ * 0.12,) * 3,
                          subdivisions=1), (0.9, 0.9, 0.86))
    skin = tuple(k * 0.62 for k in L.s.coat)
    for h in (0.8, -0.72):   # b18: lids opened (0.62) so the eye shows
        mb.add(q.nh.ellipsoid(tuple(p + up * r_ * h + n * r_ * 0.02), (r_ * 1.35, r_ * 0.34, r_ * 0.36),
                              subdivisions=2, rotation=rot), skin)


def ear(mb, L, sx):
    """A small rounded ear, cupped open forward and out, standing up at the top back corner of the
    skull (Bogdanov; the female-with-joey restoration; wombat ears); darker inside, pale rim."""
    HL = L.s.head_len
    top, _bot, wt, _wb = _key(0.12)
    base = _at(L, 0.10, sx * wt * 0.92, top * 0.97)
    el, er = 0.20 * HL, 0.075 * HL
    d = (Vector((sx * 0.55, 0.15, 0)) + L.U).normalized()
    opening = (Vector((sx * 0.5, 0, 0)) + L.F * 0.9).normalized()
    opening = (opening - d * opening.dot(d)).normalized()
    bx = d.cross(opening).normalized()
    bm = bmesh.new()
    loops = []
    steps, sides = 9, 14
    for i in range(steps + 1):
        s_ = i / steps
        pos = base + d * (el * s_ - er * 0.7)
        rad = er * (0.85 + 0.45 * math.sin(s_ * math.pi * 0.8)) * (1 - s_ ** 2.6) ** 0.5 + 0.002   # rounded tip
        cup = 0.8 * q.nh.smoothstep(0.15, 0.4, s_) * (1 - q.nh.smoothstep(0.75, 0.98, s_))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            rr = rad * (1 - cup * max(0.0, ca) ** 2 * 1.5)
            ring.append(bm.verts.new(pos + opening * (ca * rr * 0.75) + bx * (sa * rr * 1.2)))
        loops.append(ring)
    for a_, c_ in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a_[k], a_[j], c_[j], c_[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    coat, pale = L.s.coat, L.s.pale
    mb.add(bm, lambda co, n_: q.nh.lerp(coat, pale, 0.25 * q.nh.smoothstep(0.3, 0.9, n_.dot(opening))))
    mid = base + d * el * 0.42
    rot = Matrix((bx, d, opening)).transposed()
    mb.add(q.nh.ellipsoid(tuple(mid + opening * er * 0.02), (er * 0.65, el * 0.3, er * 0.1), subdivisions=2,
                          rotation=rot), tuple(k * 0.45 for k in coat))


def dip_build(s):
    """nh_neo_quad.build with the lofted, sculpted head and a head-weighted decimate."""
    s._claws.clear()
    rs = q.rest_spec(s) if s.rest else s   # REST: everything below built from this lowered copy
    L = q.Layout(rs)
    b = q.nh.MeshBuilder()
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
    dip_neck_head(b, L)
    rs.extra(b, L)
    fused = b.fuse(voxel=rs.voxel * q.DETAIL, smooth=q.SMOOTH, smooth_factor=0.6, max_tris=None)
    fused.normal_update()
    face = sculpt_face(fused, L)
    if rs.shag > 0:   # the builder's coat roughness, faded out over the face so it stays crisp
        for v in fused.verts:
            if v.co.z < 0.03:
                continue
            a = rs.shag * (0.6 + 0.4 * noise.noise(v.co * 9.0)) * max(0.0, noise.noise(
                Vector((v.co.x * 30, v.co.y * 30, v.co.z * 8))))
            a *= 1 - q.nh.smoothstep(0.2, 0.55, _hf(L, v.co)[0])
            v.co += v.normal * a + Vector((0, 0, -a * 0.6))
        fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for lp in f.loops:
            c = lp[col]
            nc = q.shade(rs, lp.vert.co, lp.vert.normal, (c[0], c[1], c[2]))
            if lp.vert in face:
                g, nose, lip = face[lp.vert]
                nc = q.nh.lerp(nc, LIP, 0.45 * lip)
                nc = q.nh.lerp(nc, NOSE_PAD, nose)
                k = 1 - 0.75 * min(1.0, g * 0.6)
                nc = (nc[0] * k, nc[1] * k, nc[2] * k)
            lp[col] = (nc[0], nc[1], nc[2], 1.0)
    fused = _decimate_part(fused, L, False, BODY_TRIS)
    fused = _decimate_part(fused, L, True, HEAD_TRIS)
    fused.normal_update()
    for f in fused.faces:
        f.smooth = True
    surf = q.Surface(fused)
    mb = q.nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        p, n = surf.hit(_at(L, EYE["t"], 0, EYE["u"]), (sx, 0, 0))
        set_eye(mb, p, n, L)
        ear(mb, L, sx)
    for tip, d, r in s._claws:
        mb.add(q.nh.tube([tuple(tip - d * r * 0.2), tuple(tip + d * r * 0.7)], [r * 0.32, 0.0], sides=6), q.CLAW,
               alpha=q.nh.HORN_ALPHA)
    obj = mb.to_object(s.name)
    q.nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly, _n = surf.hit((0, 0.0, 0.0), (0, 0, 1))
    print(f"{s.name}: belly at {belly.z:.3f}, height {top:.3f}, "
          f"tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj



SPEC = q.Spec(
    name="DiprotodonOptatumRest" if REST else "DiprotodonOptatum",
    rest=REST,
    leg_f=0.35, leg_h=0.32, length=0.95, girth=(0.33, 0.29), belly=1.15,
    leg_r=(0.10, 0.105), leg_taper=0.8, foot="plantigrade", foot_r=1.1, stride=0.10,
    neck_len=0.05, neck_angle=-8, neck_r=(0.26, 0.24),
    head_len=0.59, head_r=(0.205, 0.25), snout_r=(0.16, 0.18), head_pitch=5, jaw=1.2, cranium=0.9, eye_t=0.40,
    ears="none", ear_size=0.10,
    tail_len=0.0,
    coat=(0.44, 0.34, 0.24), dark=(0.28, 0.21, 0.15), pale=(0.66, 0.57, 0.46),
    shag=0.008, voxel=0.02, max_tris=7500, extra=dip_extra,
)

# species-specific trunk (this process only; the shared builder is unchanged)
q.torso = dip_torso

if __name__ == "__main__":
    q.nh.run(lambda: dip_build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))

"""
Procedural Teleoceras major (Miocene of North America) for map colonies.

A hippo-like rhinoceros: a long, barrel-shaped body slung low on very short,
stout legs, a big head carried low with a single small conical horn on the tip
of the nose, and a short tail. Grey-brown, sparsely haired skin. Built with
nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/teleoceras_major.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TeleocerasMajor.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged


def _rings(x, yf, yh, zf, zh):
    """Creases round the wrists and hocks."""
    out = []
    for sx in (-1, 1):
        for y, z in ((yf, zf), (yh, zh)):
            for dz in (0.0, 0.05):
                out.append(dict(kind="ring", c=(sx * x, y, 0), r=0.18, z=z + dz, w=0.018, depth=0.01))
    return out


RHINO = r.Rhino(
    name="TeleocerasMajorRest" if REST else "TeleocerasMajor",
    rest=REST,
    # (y, belly z, back z, half-width): a deep, wide barrel slung very low on short legs, an almost
    # level back. Mounts (LA, Harvard) and restorations give snout-rump length : height 2.2-2.35.
    # From above an egg-shaped barrel: widest at mid-belly, narrower shoulders and hips, the
    # rump rounded off rather than cut square.
    body=[(0.88, 0.44, 0.60, 0.05), (0.84, 0.33, 0.75, 0.22), (0.76, 0.26, 0.86, 0.33), (0.62, 0.22, 0.93, 0.40),
          (0.36, 0.19, 0.96, 0.46), (0.02, 0.17, 0.97, 0.49), (-0.28, 0.19, 1.00, 0.46), (-0.48, 0.24, 1.02, 0.39),
          (-0.63, 0.29, 0.95, 0.32), (-0.75, 0.35, 0.86, 0.27), (-0.84, 0.42, 0.79, 0.23)],
    low_full=0.40,
    head0=(0, -0.80, 0.71), head_pitch=17, head_len=0.64,
    # big, deep head (skull ~ 0.24 of snout-rump length), (t, half-width, top, bottom). From the
    # T. major skulls and white rhino faces: the occiput raised behind the ears, a deep lower jaw
    # with a rounded angle (the jowl) under wide cheeks, the face narrowing in front of the eyes,
    # a slight dish on the forehead, the nasal boss under the small horn on the nose tip, and a
    # broad, flat-fronted grazer's lip.
    head=[(-0.05, 0.18, 0.17, 0.15), (0.04, 0.20, 0.22, 0.19), (0.16, 0.215, 0.205, 0.285),
          (0.30, 0.225, 0.185, 0.275), (0.45, 0.195, 0.16, 0.22), (0.60, 0.162, 0.13, 0.165),
          (0.74, 0.146, 0.12, 0.13), (0.86, 0.145, 0.122, 0.118), (0.95, 0.140, 0.092, 0.105),
          (1.0, 0.112, 0.06, 0.072)],   # muzzle no wider than the face in front of the eyes (was a flared 'bill')
    lip="square", ears=(0.15, 0.055, 0.07), eye_t=0.53, eye_u=0.03, eye_r=0.019,
    leg_y=(-0.50, 0.62), leg_x=0.30, leg_r=(0.15, 0.105, 0.115), wrist_z=0.25, stride=0.06,
    horns=[dict(t=0.92, u=0.12, len=0.12, base=0.05, width=0.045, dir=(-0.3, 1.0), bend=(1.2, 0.0),
                color=(0.36, 0.32, 0.28), tip_color=(0.16, 0.14, 0.12))],
    # folds on the flanks only (they fade out below the spine, so no hoops round the barrel)
    folds=[dict(a=(-0.33, 0.22), b=(-0.40, 0.84), w=0.06, depth=0.022, lip=0.7),    # behind the shoulder
           dict(a=(0.42, 0.21), b=(0.50, 0.80), w=0.06, depth=0.02, lip=0.7),       # in front of the thigh
           dict(a=(-0.68, 0.32), b=(-0.66, 0.84), w=0.045, depth=0.02, lip=0.7)],   # neck
    # (no wrist / hock rings: on these short pillars they read as socks)
    tail_len=0.24,
    coat=(0.44, 0.41, 0.37), dark=(0.31, 0.29, 0.26), pale=(0.56, 0.53, 0.48), countershade=0.45,
    muzzle=(0.40, 0.37, 0.34),
    max_tris=13000, voxel=0.008,
)

# ---------------------------------------------------------------- the face
# nh_rhino's shared build gives every rhino a bead eye with a floating lid, bead nostrils and a
# dashed tube for the mouth, on a head decimated as coarsely as the barrel. Teleoceras builds the
# same body here, but fuses at full resolution, sculpts the face into that surface (eye socket
# under a brow, lower lid bags, nostril slits, the lip line), and only then decimates, keeping
# more of the triangles on the head.

import math as _m

import bmesh as _bmesh
import bpy as _bpy
from mathutils import Matrix as _Matrix, Vector as _V

import nh_model as _nh
import nh_neo_quad as _q

BODY_TRIS = 9600          # the fused skin after decimating: body, legs, tail...
HEAD_TRIS = 4700           # ... and the head, kept finer
EYE = dict(t=0.53, u=0.03, r=0.019)
NOSTRIL = dict(t=0.935, u=0.025)
MOUTH_U = -0.040


def _hf(H, co):
    """(t, x, u) of a point in the head frame (t along the head, u up, model units)."""
    d = _V(co) - H.hb
    return d.dot(H.F) / RHINO.head_len, co[0], d.dot(H.U)


def _eye_point(H, surf, sx):
    o = H.at(EYE["t"], 0, EYE["u"])
    p, n = surf.hit(o, (sx, 0, 0))
    return p, n


# the head's half-width above and below the axis, (t, top half-width, bottom half-width): from the
# front a rhino face is a trapezoid, narrow over the forehead, widest over the cheeks and jowls
HEAD_W = [(-0.05, 0.17, 0.18), (0.04, 0.17, 0.205), (0.16, 0.16, 0.23), (0.30, 0.15, 0.24),
          (0.45, 0.14, 0.205), (0.60, 0.115, 0.16), (0.74, 0.10, 0.145), (0.86, 0.10, 0.148),
          (0.95, 0.10, 0.152), (1.0, 0.085, 0.125)]


def head_loft(R, H, rings=64, sides=40):
    keys = sorted(R.head, key=lambda k: k[0])
    wk = sorted(HEAD_W, key=lambda k: k[0])
    bm = _bmesh.new()
    loops = []
    t0, t1 = keys[0][0], keys[-1][0]
    for i in range(rings + 1):
        t = t0 + (t1 - t0) * i / rings
        top, bot = r._catmull(keys, t, 2), r._catmull(keys, t, 3)
        wt, wb = r._catmull(wk, t, 1), r._catmull(wk, t, 2)
        ring = []
        for k in range(sides):
            a = k / sides * _m.tau
            c, s_ = _m.cos(a), _m.sin(a)
            e = 2.5 if s_ < 0 else 2.2
            if t > 0.8:                      # the square grazer's lip: flatter sides and front
                e += (t - 0.8) * 6.0
            w = wb + (wt - wb) * _nh.smoothstep(-0.9, 0.9, s_)
            x = w * _m.copysign(abs(c) ** (2 / e), c)
            u = (top if s_ >= 0 else bot) * _m.copysign(abs(s_) ** (2 / e), s_)
            ring.append(bm.verts.new(H.at(t, x, u)))
        loops.append(ring)
    r._skin_rings(bm, loops)
    return bm


def sculpt_face(bm, R, H):
    """Displaces the full-resolution skin; returns {vert: darkness} for the grooves."""
    from mathutils.bvhtree import BVHTree
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    eyes = []
    for sx in (-1, 1):
        o = H.at(EYE["t"], 0, EYE["u"])
        loc, nrm, _i, _d = tree.ray_cast(o, _V((sx, 0, 0)))
        eyes.append((loc, nrm.normalized()))
    nos = []
    for sx in (-1, 1):
        o = H.at(NOSTRIL["t"], 0, NOSTRIL["u"])
        loc, nrm, _i, _d = tree.ray_cast(o, (_V((sx * 1.0, 0, 0)) + H.F * 0.28 + H.U * 0.05).normalized())
        nos.append((loc, nrm.normalized()))
    dark = {}
    moves = []
    up = H.U
    for v in bm.verts:
        co = v.co
        t, x, u = _hf(H, co)
        if t < -0.1:
            continue
        n = v.normal
        disp, g = 0.0, 0.0
        # eye: a socket with the brow ridge over it, a soft bag and two wrinkles under it
        for (ep, en) in eyes:
            d = co - ep
            if d.length > 0.09:
                continue
            fwd = d.dot(H.F)
            vert = d.dot(up)
            r0 = _m.hypot(fwd / 1.25, vert)
            disp -= 0.013 * _m.exp(-(r0 / 0.024) ** 2)                              # socket
            disp += 0.014 * _m.exp(-((fwd + 0.006) / 0.045) ** 2 - ((vert - 0.034) / 0.014) ** 2)   # brow
            disp += 0.006 * _m.exp(-((fwd - 0.004) / 0.030) ** 2 - ((vert + 0.027) / 0.010) ** 2)   # lower lid bag
            for k, (dv, dep) in enumerate(((-0.045, 0.004), (-0.060, 0.003))):     # wrinkles under the eye
                w = _m.exp(-((vert - dv - 0.25 * (fwd / 0.05) ** 2 * 0.02) / 0.004) ** 2) * _m.exp(-(fwd / 0.045) ** 2)
                disp -= dep * w
                g = max(g, 0.5 * w)
            g = max(g, 0.8 * _m.exp(-(r0 / 0.024) ** 2))
        # nostrils: comma slits on the front corners of the muzzle, the upper end tipped inward,
        # with a raised rim (the alar flap) round them
        for (np_, nn) in nos:
            d = co - np_
            if d.length > 0.08:
                continue
            side = nn.cross(up).normalized()
            a_ = d.dot(up) * 0.85 + d.dot(side) * 0.35 * (1 if np_.x > 0 else -1)   # along the slit
            b_ = d.dot(side) * 0.85 - d.dot(up) * 0.35 * (1 if np_.x > 0 else -1)   # across
            along = _m.exp(-(a_ / 0.034) ** 4)
            slit = along * _m.exp(-(b_ / 0.0085) ** 2)
            rim = along * _m.exp(-((abs(b_) - 0.017) / 0.007) ** 2)
            disp += -0.022 * slit + 0.006 * rim
            g = max(g, 1.6 * slit)
        # mouth: the lip line round the muzzle, the upper lip overhanging it
        if t > 0.70:
            fade = _nh.smoothstep(0.70, 0.80, t)
            du = u - MOUTH_U - 0.010 * (1 - _nh.smoothstep(0.80, 1.0, t))          # corners a little higher
            groove = _m.exp(-(du / 0.012) ** 2)
            lip = _m.exp(-((du - 0.020) / 0.012) ** 2)
            chin = _m.exp(-((du + 0.020) / 0.011) ** 2)
            disp += fade * (-0.008 * groove + 0.005 * lip + 0.003 * chin)
            g = max(g, 1.3 * fade * groove)
        # transverse wrinkles over the nose, between the horn boss and the nostrils
        if 0.76 < t < 0.93 and u > -0.02:
            for tw in (0.80, 0.845):
                ww = _m.exp(-(((t - tw) * RHINO.head_len) / 0.0045) ** 2) * _nh.smoothstep(-0.02, 0.03, u)
                disp -= 0.0025 * ww
                g = max(g, 0.2 * ww)
        # the cheek bulge over the deep jaw, a soft fold down the side of the neck/jowl
        if 0.08 < t < 0.40 and u < 0.02:
            disp += 0.006 * _m.exp(-((t - 0.25) / 0.08) ** 2 - ((u + 0.07) / 0.06) ** 2)
        # the back edge of the jaw: a crease from under the ear round the jowl to the throat
        if -0.1 < t < 0.3 and u < 0.06:
            jt = 0.17 + 0.16 * _nh.smoothstep(0.0, -0.27, u)              # curves forward under the jowl
            dj = (t - jt) * RHINO.head_len
            wj = _m.exp(-(dj / 0.013) ** 2) * _nh.smoothstep(0.06, -0.02, u) * _nh.smoothstep(-0.32, -0.22, u)
            disp -= 0.016 * wj
            disp += 0.010 * _m.exp(-((dj + 0.022) / 0.016) ** 2) * _nh.smoothstep(0.06, -0.02, u) * _nh.smoothstep(-0.32, -0.22, u)
            g = max(g, 0.9 * wj)
        if disp:
            moves.append((v, n * disp))
        if g > 0.03:
            dark[v] = g
    for v, m in moves:
        v.co += m
    bm.normal_update()
    return dark


def _face_weight(H, co):
    t = _hf(H, co)[0]
    return _nh.smoothstep(-0.12, 0.05, t)


def _decimate_part(bm, H, head, target):
    """Collapse-decimates only the head (head=True) or only the rest; the collapse decimate
    leaves vertices of vertex-group weight 0 untouched, so the two parts get their own budgets."""
    mesh = _bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = _bpy.data.objects.new("_dec", mesh)
    _bpy.context.scene.collection.objects.link(obj)
    vg = obj.vertex_groups.new(name="part")
    inside = [v.index for v in mesh.vertices if (_face_weight(H, v.co) > 0.5) == head]
    vg.add(inside, 1.0, "REPLACE")
    dec = obj.modifiers.new("dec", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.vertex_group = "part"
    n0 = sum(len(p.vertices) - 2 for p in mesh.polygons)
    part0 = 2 * len(inside)                     # about two triangles per vertex
    keep = n0 - part0
    ratio = (keep + target) / n0
    dg = _bpy.context.evaluated_depsgraph_get()
    for _ in range(8):
        dec.ratio = min(1.0, ratio)
        dg.update()
        n = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
        if abs((n - keep) - target) < target * 0.03:
            break
        ratio *= (keep + target) / max(n, 1)
    out = _bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    _bpy.data.objects.remove(obj)
    _bpy.data.meshes.remove(mesh)
    return out


def weighted_decimate(bm, H, body_tris, head_tris):
    n0 = len(bm.faces)
    bm = _decimate_part(bm, H, False, body_tris)
    bm = _decimate_part(bm, H, True, head_tris)
    n_tris = sum(len(f.verts) - 2 for f in bm.faces)
    head = sum(len(f.verts) - 2 for f in bm.faces if _face_weight(H, f.calc_center_median()) > 0.5)
    print(f"decimate: {n0} faces -> {n_tris} tris, head {head}")
    return bm


def set_eye(mb, p, n, R, H):
    """A small almond eye sunk in the socket: dark brown eyeball, a thin lid rim all round."""
    n = n.normalized()
    up = H.U - n * H.U.dot(n)
    up.normalize()
    side = up.cross(n).normalized()
    rot = _Matrix((side, up, n)).transposed()
    r_ = EYE["r"]
    c = p - n * r_ * 0.35
    mb.add(_nh.ellipsoid(tuple(c), (r_ * 1.15, r_ * 0.72, r_ * 0.55), subdivisions=2, rotation=rot), (0.22, 0.13, 0.07))
    look = (n * 0.9 + H.F * 0.3).normalized()
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.42 + up * r_ * 0.08), (r_ * 0.38, r_ * 0.36, r_ * 0.2),
                         subdivisions=1, rotation=rot), (0.01, 0.01, 0.01))
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.5 + up * r_ * 0.32 + side * r_ * 0.1), (r_ * 0.12,) * 3,
                         subdivisions=1), (0.9, 0.9, 0.86))
    skin = tuple(k * 0.7 for k in R.coat)
    for s_, h in ((1, 0.66), (-1, -0.64)):    # upper and lower lid: rolls hugging the eyeball
        mb.add(_nh.ellipsoid(tuple(p + up * r_ * h + n * r_ * 0.02), (r_ * 1.35, r_ * 0.34, r_ * 0.36),
                             subdivisions=2, rotation=rot), skin)


def ear(mb, R, H, sx, col):
    """A rhino ear: a tall, pointed funnel, cupped open toward the front and side, standing up
    and a little out from behind the eyes; the inside dark."""
    el, er, et = R.ears
    w, top, _b = r._profile(R, et)
    base = H.at(et, sx * w * 0.62, top * 0.72)
    d = (_V((sx * 0.6, 0.10, 0)) + H.U * 1.0).normalized()        # up, out, a little back
    opening = (_V((sx * 0.55, 0, 0)) + H.F * 0.85).normalized()   # the cup faces forward and out
    opening = (opening - d * opening.dot(d)).normalized()
    bx = d.cross(opening).normalized()
    bm = _bmesh.new()
    loops = []
    steps, sides = 10, 16
    inner = {}
    for i in range(steps + 1):
        s_ = i / steps
        pos = base + d * (el * s_ - er * 0.8)
        rad = er * (1.0 + 0.3 * _m.sin(s_ * _m.pi)) * (1 - s_ ** 2.2) ** 0.6 + 0.002
        cup = 0.85 * _nh.smoothstep(0.15, 0.4, s_) * (1 - _nh.smoothstep(0.7, 0.95, s_))
        ring = []
        for k in range(sides):
            a = k / sides * _m.tau
            ca, sa = _m.cos(a), _m.sin(a)          # ca = toward the opening
            rr = rad * (1 - cup * max(0.0, ca) ** 2 * 1.6)
            vtx = bm.verts.new(pos + opening * (ca * rr * 0.8) + bx * (sa * rr))
            if ca > 0.3 and s_ > 0.15:
                inner[vtx] = True
            ring.append(vtx)
        loops.append(ring)
    r._skin_rings(bm, loops)
    inside = tuple(k * 0.62 for k in col)
    mb.add(bm, lambda co, _n: col)
    # a dark inner lining: a thin ellipsoid sunk inside the cup
    mid = base + d * el * 0.40
    rot = _Matrix((bx, d, opening)).transposed()
    mb.add(_nh.ellipsoid(tuple(mid + opening * er * 0.05), (er * 0.6, el * 0.3, er * 0.1), subdivisions=2,
                         rotation=rot), inside)


def build(R):
    """--rest (R.rest): this script bypasses nh_rhino.build() entirely with its own sculpted-face
    build (the full-resolution face sculpt + weighted decimate), so it needed its own copy of the
    rest_spec(R)/legs_rest()/tail(rest=True) branch nh_rhino.py added for the generic case (the
    same situation diprotodon_optatum.py was in for nh_neo_quad.build()). cut_folds() is skipped
    for REST: its fold lines are tuned to absolute z heights of the standing pose and would land
    on the wrong part of the lowered body; the face sculpt, eyes, ears, horn and nails are all
    built from H (the REST head frame) so they settle with the rest of the lowered body."""
    R._feet = []
    s = r.spec_of(R)
    RB = r.rest_spec(R) if R.rest else R
    RB._feet = R._feet   # dataclasses.replace() only copies declared fields, not this ad-hoc list
    H = r.Frame(RB, s)
    b = _nh.MeshBuilder()
    col = R.coat
    skin = R.muzzle or R.coat
    b.add(r.body_loft(RB), col)
    if R.rest:
        r.legs_rest(b, RB, col, _nh.lerp(R.coat, R.dark, 0.4))
    else:
        r.legs(b, RB, col, _nh.lerp(R.coat, R.dark, 0.4))
    b.add(head_loft(RB, H), lambda co, n: r._muzzle_col(RB, H, co, col, skin))
    r.tail(b, RB, col, rest=R.rest)
    fused = b.fuse(voxel=R.voxel, smooth=6, smooth_factor=0.5, max_tris=None)
    fused.normal_update()
    grooves = {} if R.rest else r.cut_folds(fused, RB, H)
    face = sculpt_face(fused, RB, H)
    cl = fused.loops.layers.color.get("Col")
    for v, gw in list(grooves.items()) + list(face.items()):
        k = min(1.0, gw * (R.fold_dark if v in grooves else 0.6))
        for lp in v.link_loops:
            c = lp[cl]
            f_ = 1 - (0.55 if v in grooves else 0.8) * k
            lp[cl] = (c[0] * f_, c[1] * f_, c[2] * f_, 1.0)
    fused = weighted_decimate(fused, H, BODY_TRIS, HEAD_TRIS)
    fused.normal_update()
    cl = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        f.smooth = True
        for lp in f.loops:
            c = lp[cl]
            nc = _q.shade(s, lp.vert.co, lp.vert.normal, (c[0], c[1], c[2]))
            lp[cl] = (nc[0], nc[1], nc[2], 1.0)
    surf = _q.Surface(fused)
    mb = _nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        p, n = _eye_point(H, surf, sx)
        set_eye(mb, p, n, R, H)
        ear(mb, R, H, sx, col)
    for hn in R.horns:
        r.horn(mb, R, H, surf, hn)
    r.nails(mb, R)
    obj = mb.to_object(R.name)
    _nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{R.name}: height {top:.3f}, length {obj.dimensions.y:.3f}, "
          f"tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


if __name__ == "__main__":
    _nh.run(lambda: build(RHINO), RHINO.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))

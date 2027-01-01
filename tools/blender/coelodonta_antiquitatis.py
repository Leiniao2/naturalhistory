"""
Procedural woolly rhinoceros (Coelodonta antiquitatis, Pleistocene of northern
Eurasia) for map colonies.

A stocky, short-legged rhino with a shoulder hump, the head carried low (it
grazed the mammoth steppe), a very long, flattened front horn sweeping forward
and up from the nose and a smaller second horn between the eyes; small ears
and a short tail. A long shaggy coat, reddish-brown with a darker hump and
legs. Built with nh_rhino.py's body and legs (one lofted body with skin folds cut in) and its own
sculpted face (below). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/coelodonta_antiquitatis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CoelodontaAntiquitatis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_rhino as r  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

RHINO = r.Rhino(
    name="CoelodontaAntiquitatisRest" if REST else "CoelodontaAntiquitatis",
    rest=REST,
    # (y, belly z, back z, half-width): rounded rump, deep slung belly, the tall withers hump,
    # a short thick neck dropping to the low-carried head
    body=[(0.886, 0.73, 0.79, 0.057), (0.821, 0.58, 0.95, 0.249), (0.648, 0.51, 1.01, 0.351), (0.378, 0.48, 0.99, 0.397), (0.054, 0.46, 1.04, 0.408), (-0.238, 0.49, 1.15, 0.385), (-0.432, 0.53, 1.26, 0.351), (-0.605, 0.56, 1.21, 0.306), (-0.756, 0.58, 1.08, 0.272), (-0.886, 0.55, 0.96, 0.238), (-0.994, 0.53, 0.89, 0.215)],
    head0=(0, -0.93, 0.82), head_pitch=34, head_len=0.66,
    # (t, half-width, top, bottom): long skull with a raised occiput, deep jaw, broad square lip
    head=[(-0.05, 0.14, 0.14, 0.12), (0.05, 0.17, 0.17, 0.16), (0.25, 0.18, 0.14, 0.19), (0.45, 0.15, 0.115, 0.15),
          (0.65, 0.12, 0.11, 0.115), (0.82, 0.115, 0.115, 0.10), (0.95, 0.12, 0.08, 0.085), (1.0, 0.10, 0.05, 0.055)],
    lip="square", ears=(0.12, 0.045, 0.06), eye_t=0.50, eye_u=-0.01, eye_r=0.015,
    leg_y=(-0.43, 0.56), leg_x=0.21, leg_r=(0.13, 0.095, 0.10), stride=0.08,
    horns=[dict(t=0.86, u=0.115, len=0.76, base=0.12, width=0.045, dir=(-0.8, 0.6), bend=(0.75, 0.35),
                color=(0.42, 0.35, 0.27), tip_color=(0.30, 0.26, 0.21)),
           # frontal horn: up to ~half the nasal horn on skulls (Crane skull, Langlois ~1/3): 0.22 -> 0.31
           dict(t=0.52, u=0.115, len=0.31, base=0.08, width=0.048, dir=(-0.2, 1.0), bend=(0.45, 0.0),
                color=(0.42, 0.35, 0.27), tip_color=(0.30, 0.26, 0.21))],
    folds=[dict(a=(-0.26, 0.43), b=(-0.35, 1.05), w=0.05, depth=0.02),     # behind the shoulder
           dict(a=(0.35, 0.42), b=(0.45, 0.90), w=0.05, depth=0.02),       # in front of the thigh
           dict(a=(-0.80, 0.52), b=(-0.76, 1.0), w=0.04, depth=0.018),     # neck
           dict(a=(-0.92, 0.52), b=(-0.90, 0.90), w=0.035, depth=0.015)],
    tail_len=0.25, shag=0.02, fringe=0.11, hump_hair=0.05,   # shag 0.03 dripped like melted wax
    coat=(0.42, 0.30, 0.19), dark=(0.26, 0.18, 0.11), pale=(0.55, 0.44, 0.32), countershade=0.5,
    muzzle=(0.30, 0.25, 0.21), horn_col=(0.26, 0.20, 0.15),
    max_tris=13000,
)

# ---------------------------------------------------------------- the face
# nh_rhino's shared build gives the head bead eyes, bead nostrils, a dashed tube for the mouth and
# stub ears, all decimated as coarsely as the body. Here the same body is built, but the skin is
# fused at full resolution, the face is sculpted into it (the nasal boss under the great front horn,
# the frontal boss under the second horn, eye sockets under a brow, lid bags, comma nostrils, the
# broad grazer's lip line, the jaw crease), and only then decimated, with more of the triangles
# kept on the head. (Adapted from teleoceras_major.py / elasmotherium_sibiricum.py.)

import math as _m

import bmesh as _bmesh
import bpy as _bpy
from mathutils import Matrix as _Matrix, Vector as _V

import nh_model as _nh
import nh_neo_quad as _q

BODY_TRIS = 10600          # the fused skin after decimating: body, legs, tail...
HEAD_TRIS = 5000           # ... and the head, kept finer
K = 1.0                    # face feature scale relative to teleoceras (a similar-sized head)
EYE = dict(t=0.50, u=0.01, r=0.021)
NOSTRIL = dict(t=0.93, u=0.035)
MOUTH_U = -0.045
# skin rims round the horn roots (horn index, rim radius, height): the horns grow out of bosses
HORN_RIMS = ((0, 0.09, 0.018), (1, 0.07, 0.014))

# the head's half-width above and below the axis, (t, top, bottom): from the front a trapezoid,
# narrow over the forehead, widest over the cheeks and jowls, the long muzzle narrow, the lip broad
HEAD_W = [(-0.05, 0.13, 0.15), (0.05, 0.145, 0.175), (0.22, 0.155, 0.215), (0.40, 0.14, 0.19),
          (0.55, 0.118, 0.155), (0.68, 0.105, 0.138), (0.80, 0.10, 0.135), (0.90, 0.108, 0.142),
          (0.96, 0.112, 0.145), (1.0, 0.10, 0.13)]

def _hf(H, co):
    """(t, x, u) of a point in the head frame (t along the head, u up, model units)."""
    d = _V(co) - H.hb
    return d.dot(H.F) / RHINO.head_len, co[0], d.dot(H.U)


def head_loft(R, H, rings=72, sides=44):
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
            if t > 0.8:                      # the broad grazer's lip: flatter sides and front, rounded corners
                e += (t - 0.8) * 7.0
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
        loc, nrm, _i, _d = tree.ray_cast(o, (_V((sx * 1.0, 0, 0)) + H.F * 0.22 + H.U * 0.05).normalized())
        nos.append((loc, nrm.normalized()))
    rims = []
    for i, rr, rh in HORN_RIMS:
        hn = R.horns[i]
        rims.append((H.at(hn["t"], 0, hn["u"]), _V((0, hn["dir"][0], hn["dir"][1])).normalized(), rr, rh))
    dark = {}
    moves = []
    up = H.U
    L = RHINO.head_len
    for v in bm.verts:
        co = v.co
        t, x, u = _hf(H, co)
        if t < -0.15:
            continue
        n = v.normal
        disp, g = 0.0, 0.0
        # raised skin round each horn root (the nasal and frontal bosses), so the horns grow out of it
        for hroot, hdir, rr, rh in rims:
            hd = co - hroot
            ax = hd.dot(hdir)
            if -0.10 < ax < 0.12:
                rad = (hd - hdir * ax).length
                disp += rh * _m.exp(-((rad - rr) / (rr * 0.45)) ** 2) * _m.exp(-(ax / 0.05) ** 2)
        # eye: a socket under the brow ridge, a soft bag and two wrinkles under it
        for (ep, en) in eyes:
            d = co - ep
            if d.length > 0.09 * K:
                continue
            fwd = d.dot(H.F)
            vert = d.dot(up)
            r0 = _m.hypot(fwd / 1.25, vert)
            disp -= 0.009 * K * _m.exp(-(r0 / (0.024 * K)) ** 2)
            disp += 0.020 * K * _m.exp(-((fwd + 0.006 * K) / (0.05 * K)) ** 2 - ((vert - 0.034 * K) / (0.015 * K)) ** 2)
            disp += 0.007 * K * _m.exp(-((fwd - 0.004 * K) / (0.03 * K)) ** 2 - ((vert + 0.027 * K) / (0.010 * K)) ** 2)
            for dv, dep in ((-0.045, 0.004), (-0.060, 0.003)):
                w = _m.exp(-((vert - dv * K - 0.25 * (fwd / (0.05 * K)) ** 2 * 0.02 * K) / (0.004 * K)) ** 2) \
                    * _m.exp(-(fwd / (0.045 * K)) ** 2)
                disp -= dep * K * w
                g = max(g, 0.2 * w)
            g = max(g, 0.8 * _m.exp(-(r0 / (0.024 * K)) ** 2))
        # nostrils: comma slits on the front corners of the muzzle with a raised rim
        for (np_, nn) in nos:
            d = co - np_
            if d.length > 0.08 * K:
                continue
            side = nn.cross(up).normalized()
            sg = 1 if np_.x > 0 else -1
            a_ = d.dot(up) * 0.85 + d.dot(side) * 0.35 * sg
            b_ = d.dot(side) * 0.85 - d.dot(up) * 0.35 * sg
            along = _m.exp(-(a_ / (0.042 * K)) ** 4)
            slit = along * _m.exp(-(b_ / (0.020 * K)) ** 2)
            rim = along * _m.exp(-((abs(b_) - 0.025 * K) / (0.009 * K)) ** 2)
            disp += -0.045 * K * slit + 0.009 * K * rim
            g = max(g, 3.0 * slit)
        # mouth: the lip line round the muzzle, the upper lip overhanging it
        if t > 0.72:
            fade = _nh.smoothstep(0.72, 0.82, t)
            du = u - MOUTH_U - 0.012 * (1 - _nh.smoothstep(0.80, 1.0, t))
            groove = _m.exp(-(du / (0.013 * K)) ** 2)
            lip = _m.exp(-((du - 0.022 * K) / (0.013 * K)) ** 2)
            chin = _m.exp(-((du + 0.022 * K) / (0.012 * K)) ** 2)
            disp += fade * (-0.009 * K * groove + 0.006 * K * lip + 0.004 * K * chin)
            g = max(g, 1.1 * fade * groove)
        # transverse wrinkles over the nose, behind the nostrils
        if 0.78 < t < 0.93 and u > -0.02:
            for tw in (0.81, 0.85, 0.89):
                ww = _m.exp(-(((t - tw) * L) / 0.005) ** 2) * _nh.smoothstep(-0.02, 0.04, u)
                disp -= 0.003 * ww
                g = max(g, 0.2 * ww)
        # the cheek bulge over the deep jaw
        if 0.05 < t < 0.50 and u < 0.03:
            disp += 0.014 * _m.exp(-((t - 0.30) / 0.12) ** 2 - ((u + 0.11) / 0.08) ** 2)
        # the back edge of the jaw: a crease from under the ear round the jowl to the throat
        if -0.1 < t < 0.35 and u < 0.06:
            jt = 0.16 + 0.15 * _nh.smoothstep(0.0, -0.27, u)
            dj = (t - jt) * L
            band = _nh.smoothstep(0.06, -0.02, u) * _nh.smoothstep(-0.30, -0.20, u)
            wj = _m.exp(-(dj / 0.016) ** 2) * band
            disp -= 0.018 * wj
            disp += 0.012 * _m.exp(-((dj + 0.028) / 0.02) ** 2) * band
            g = max(g, 0.9 * wj)
        if disp:
            moves.append((v, n * disp))
        if g > 0.03:
            dark[v] = g
    for v, mv in moves:
        v.co += mv
    bm.normal_update()
    return dark


def _face_weight(H, co):
    return _nh.smoothstep(-0.12, 0.05, _hf(H, co)[0])


def _decimate_part(bm, H, head, target):
    """Collapse-decimates only the head (head=True) or only the rest (the decimate leaves
    vertices outside its vertex group alone), so the two parts get their own budgets."""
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
    keep = n0 - 2 * len(inside)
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
    mb.add(_nh.ellipsoid(tuple(c), (r_ * 1.15, r_ * 0.72, r_ * 0.55), subdivisions=2, rotation=rot), (0.20, 0.12, 0.06))
    look = (n * 0.9 + H.F * 0.3).normalized()
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.42 + up * r_ * 0.08), (r_ * 0.38, r_ * 0.36, r_ * 0.2),
                         subdivisions=1, rotation=rot), (0.01, 0.01, 0.01))
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.5 + up * r_ * 0.32 + side * r_ * 0.1), (r_ * 0.12,) * 3,
                         subdivisions=1), (0.9, 0.9, 0.86))
    skin = tuple(k * 0.7 for k in R.coat)
    for h in (0.66, -0.64):    # upper and lower lid: rolls hugging the eyeball
        mb.add(_nh.ellipsoid(tuple(p + up * r_ * h + n * r_ * 0.02), (r_ * 1.35, r_ * 0.34, r_ * 0.36),
                             subdivisions=2, rotation=rot), skin)


def ear(mb, R, H, sx, col):
    """A tall, pointed funnel ear, cupped open toward the front and side, standing up and a
    little out at the back of the skull; the inside dark."""
    el, er, et = R.ears
    w, top, _b = r._profile(R, et)
    base = H.at(et, sx * w * 0.72, top * 0.70)
    d = (_V((sx * 0.75, 0.10, 0)) + H.U * 1.0).normalized()
    opening = (_V((sx * 0.45, 0, 0)) + H.F * 0.9).normalized()
    opening = (opening - d * opening.dot(d)).normalized()
    bx = d.cross(opening).normalized()
    bm = _bmesh.new()
    loops = []
    steps, sides = 10, 16
    for i in range(steps + 1):
        s_ = i / steps
        pos = base + d * (el * s_ - er * 0.8)
        rad = er * (1.0 + 0.3 * _m.sin(s_ * _m.pi)) * (1 - s_ ** 1.5) ** 0.85 + 0.002   # tapering to a point
        cup = 0.85 * _nh.smoothstep(0.15, 0.4, s_) * (1 - _nh.smoothstep(0.7, 0.95, s_))
        ring = []
        for k in range(sides):
            a = k / sides * _m.tau
            ca, sa = _m.cos(a), _m.sin(a)
            rr = rad * (1 - cup * max(0.0, ca) ** 2 * 1.6)
            ring.append(bm.verts.new(pos + opening * (ca * rr * 0.8) + bx * (sa * rr * 1.25)))
        loops.append(ring)
    r._skin_rings(bm, loops)
    mb.add(bm, lambda co, _n: col)
    mid = base + d * el * 0.40
    rot = _Matrix((bx, d, opening)).transposed()
    mb.add(_nh.ellipsoid(tuple(mid + opening * er * 0.05), (er * 0.6, el * 0.3, er * 0.1), subdivisions=2,
                         rotation=rot), tuple(k * 0.55 for k in col))


def nails(mb, R):
    """nh_rhino.nails with lighter ellipsoids (the triangles go to the face instead)."""
    for foot, rf in R._feet:
        for a in (-0.75, 0.0, 0.75):
            d = _V((_m.sin(a), -_m.cos(a), 0))
            c = foot + d * rf * 0.9 + _V((0, -rf * 0.15, rf * 0.22))
            mb.add(_nh.ellipsoid(tuple(c), (rf * (0.42 if a == 0 else 0.36), rf * 0.3, rf * 0.26), subdivisions=2),
                   r.NAIL, alpha=_nh.HORN_ALPHA)


def cheek_hair(bm, H):
    """Shaggy locks on the cheeks and jowls hanging down and out behind the eyes (museum
    reconstructions, Gornicki's restoration); the muzzle, eyes and forehead stay crisp."""
    from mathutils import noise as _noise
    for v in bm.verts:
        t, x, u = _hf(H, v.co)
        if not (-0.05 < t < 0.48) or u > 0.10:
            continue
        # full on the jowls, less up the cheek behind the eye, none on the muzzle
        w = _nh.smoothstep(-0.05, 0.08, t) * (1 - _nh.smoothstep(0.30, 0.46, t)) \
            * (0.35 + 0.65 * _nh.smoothstep(0.0, -0.08, u)) * _nh.smoothstep(0.10, 0.04, u)
        n = v.normal
        side = abs(n.x)
        if w <= 0 or side < 0.2:
            continue
        lock = max(0.0, _noise.noise(_V((v.co.x * 30, v.co.y * 30, v.co.z * 9))))
        a = 0.045 * w * (0.3 + 0.7 * lock) * side
        v.co += n * a + _V((0, 0, -a * 0.9))
    bm.normal_update()


def build(R):
    """--rest (R.rest): this script bypasses nh_rhino.build() entirely with its own sculpted-face
    build, so it needed its own copy of the rest_spec(R)/legs_rest()/tail(rest=True) branch
    nh_rhino.py added for the generic case (see teleoceras_major.py, which went first for the rhino
    kit). cut_folds() is skipped for REST (its fold lines are tuned to absolute z heights of the
    standing pose); the shaggy coat is kept (it is the species' main identity), but with a lower
    z_min - rest_spec() drops the whole body onto short folded legs, and the standing z_min=0.12
    would otherwise shave the now-low torso bald."""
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
    # bare, paler-grey muzzle skin, blending softly into the coat
    b.add(head_loft(RB, H), lambda co, n: _nh.lerp(col, skin, _nh.smoothstep(0.66, 1.0, _hf(H, co)[0])))
    r.tail(b, RB, col, rest=R.rest)
    fused = b.fuse(voxel=R.voxel, smooth=6, smooth_factor=0.5, max_tris=None)
    fused.normal_update()
    grooves = {} if R.rest else r.cut_folds(fused, RB, H)
    face = sculpt_face(fused, RB, H)
    # the shaggy coat everywhere but the face (fading out over the head so the face stays crisp)
    keep = {v: (v.co.copy(), _nh.smoothstep(0.15, 0.62, _hf(H, v.co)[0])) for v in fused.verts
            if _hf(H, v.co)[0] > 0.0}
    r.coat(fused, RB, z_min=(0.02 if R.rest else 0.12))
    for v, (co0, w) in keep.items():
        v.co = v.co.lerp(co0, w)
    fused.normal_update()
    cheek_hair(fused, H)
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
        o = H.at(EYE["t"], 0, EYE["u"])
        p, n = surf.hit(o, (sx, 0, 0))
        set_eye(mb, p, n, R, H)
        ear(mb, R, H, sx, col)
    for hn in R.horns:
        r.horn(mb, R, H, surf, hn)
    nails(mb, R)
    obj = mb.to_object(R.name)
    _nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{R.name}: height {top:.3f}, length {obj.dimensions.y:.3f}, "
          f"tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


if __name__ == "__main__":
    _nh.run(lambda: build(RHINO), RHINO.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))

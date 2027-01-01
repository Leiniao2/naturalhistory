"""
Procedural Ceratotherium simum (white rhinoceros; living, African savanna) for map colonies.

The largest living rhino (bulls ~1.7-1.85 m at the shoulder, 3.7-4 m head and body, ~2.3 t): a
massive barrel body on short, thick legs (belly ~0.3 of the shoulder height), the prominent
nuchal hump over the neck in front of the withers, a very long head carried low (a grazer, the
muzzle often near the ground), the broad, square, flat grazing lip, two horns (a long front horn,
a much shorter rear one), tall tubular pointed ears with a hair fringe, small eyes far back on the
side of the head, and a short tail. Hairless grey skin with a few deep folds.

Built on nh_rhino.py's lofted body, legs, folds and horns, with its own head loft and sculpted
face (adapted from coelodonta_antiquitatis.py: the face is sculpted at full resolution - eye
sockets under a brow with lid bags, comma nostrils, the lip line, jaw crease, horn-root bosses -
then decimated with more triangles kept on the head). build_rhino(R, F) is shared with
dicerorhinus_sumatrensis.py, rhinoceros_unicornis.py and metamynodon_planifrons.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ceratotherium_simum.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/CeratotheriumSimum.fbx
"""

import math as _m
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh as _bmesh  # noqa: E402
import bpy as _bpy  # noqa: E402
from mathutils import Matrix as _Matrix, Vector as _V, noise as _noise  # noqa: E402

import nh_model as _nh  # noqa: E402
import nh_neo_quad as _q  # noqa: E402
import nh_rhino as r  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

RHINO = r.Rhino(
    name="CeratotheriumSimumRest" if REST else "CeratotheriumSimum",
    rest=REST,
    # (y, belly z, back z, half-width): the nuchal hump over the neck (y -0.62) in front of the
    # withers, a long straight back, a deep barrel slung on short legs (belly ~0.3 of the height)
    body=[(0.95, 0.72, 0.82, 0.06), (0.88, 0.54, 1.04, 0.27), (0.70, 0.46, 1.12, 0.37),
          (0.40, 0.415, 1.105, 0.43), (0.05, 0.405, 1.12, 0.45), (-0.25, 0.43, 1.17, 0.43),
          (-0.45, 0.48, 1.21, 0.38), (-0.62, 0.53, 1.36, 0.32), (-0.78, 0.55, 1.22, 0.27),
          (-0.92, 0.53, 1.04, 0.23), (-1.02, 0.52, 0.94, 0.20)],
    low_full=0.42,
    head0=(0, -1.0, 0.92), head_pitch=46, head_len=0.72,
    # (t, half-width, top, bottom): long skull, raised occiput, deep jaw, very broad square lip
    head=[(-0.05, 0.15, 0.15, 0.13), (0.05, 0.175, 0.18, 0.17), (0.25, 0.18, 0.14, 0.20), (0.45, 0.155, 0.115, 0.155),
          (0.65, 0.13, 0.105, 0.12), (0.82, 0.13, 0.11, 0.105), (0.95, 0.14, 0.08, 0.09), (1.0, 0.125, 0.05, 0.06)],
    lip="square", ears=(0.15, 0.05, 0.04), eye_t=0.50, eye_u=-0.01, eye_r=0.015,
    leg_y=(-0.45, 0.63), leg_x=0.25, leg_r=(0.155, 0.105, 0.12), stride=0.08,
    horns=[dict(t=0.88, u=0.10, len=0.56, base=0.115, width=0.075, dir=(-0.78, 0.63), bend=(2.2, 0.9), taper=1.25,
                color=(0.40, 0.36, 0.30), tip_color=(0.25, 0.22, 0.19)),
           dict(t=0.58, u=0.11, len=0.17, base=0.065, width=0.05, dir=(-0.25, 0.97), bend=(0.4, 0.0),
                color=(0.40, 0.36, 0.30), tip_color=(0.25, 0.22, 0.19))],
    folds=[dict(a=(-0.30, 0.46), b=(-0.40, 1.14), w=0.05, depth=0.016),     # behind the shoulder
           dict(a=(0.42, 0.46), b=(0.52, 1.01), w=0.05, depth=0.016),       # in front of the thigh
           dict(a=(-0.84, 0.56), b=(-0.80, 1.12), w=0.04, depth=0.016),     # neck
           dict(a=(-0.95, 0.54), b=(-0.93, 0.98), w=0.035, depth=0.014)],
    tail_len=0.28,
    coat=(0.50, 0.47, 0.43), dark=(0.33, 0.31, 0.28), pale=(0.60, 0.57, 0.52), countershade=0.35,
    muzzle=(0.42, 0.39, 0.36), fold_dark=0.30,
    voxel=0.009, max_tris=24000,
)

# face/finish settings: see build_rhino()
FACE = dict(
    BODY_TRIS=8600, HEAD_TRIS=4400, K=1.0,
    EYE=dict(t=0.50, u=0.005, r=0.019),
    NOSTRIL=dict(t=0.93, u=0.02),
    MOUTH_U=-0.05,
    HORN_RIMS=((0, 0.10, 0.018), (1, 0.07, 0.012)),
    # (t, half-width above, below the axis): trapezoid face, wide jowls, very broad square lip
    HEAD_W=[(-0.05, 0.13, 0.15), (0.05, 0.15, 0.18), (0.22, 0.155, 0.215), (0.40, 0.14, 0.19),
            (0.55, 0.12, 0.16), (0.68, 0.112, 0.148), (0.80, 0.118, 0.155), (0.90, 0.135, 0.17),
            (0.96, 0.14, 0.172), (1.0, 0.125, 0.15)],
    square=7.0,          # how flat/square the lip gets toward the front (0 = round)
    point_lip=0.0,       # browser's pointed, prehensile upper lip (forward pull of the lip centre)
    ear_shape=(0.75, 1.0),  # sideways lean, upward lean of the ear axis
    ear_fringe=0.0,      # hair fringe on the ear rims (Sumatran)
    tubercles=0.0,       # Indian rhino: raised round skin bosses on shoulder, flank and haunch
    tubercle_zone=None,  # (y0, y1, zmin)
    coat_hair=False,     # run nh_rhino.coat (R.shag/fringe) - Sumatran's sparse hair
)


def _hf(R, H, co):
    """(t, x, u) of a point in the head frame (t along the head, u up, model units)."""
    d = _V(co) - H.hb
    return d.dot(H.F) / R.head_len, co[0], d.dot(H.U)


def head_loft(R, F, H, rings=72, sides=44):
    keys = sorted(R.head, key=lambda k: k[0])
    wk = sorted(F["HEAD_W"], key=lambda k: k[0])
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
            if t > 0.8:
                e += (t - 0.8) * F["square"]
            w = wb + (wt - wb) * _nh.smoothstep(-0.9, 0.9, s_)
            x = w * _m.copysign(abs(c) ** (2 / e), c)
            u = (top if s_ >= 0 else bot) * _m.copysign(abs(s_) ** (2 / e), s_)
            ring.append(bm.verts.new(H.at(t, x, u)))
        loops.append(ring)
    r._skin_rings(bm, loops)
    return bm


def sculpt_face(bm, R, F, H):
    """Displaces the full-resolution skin; returns {vert: darkness} for the grooves."""
    from mathutils.bvhtree import BVHTree
    K, EYE, NOSTRIL, MOUTH_U = F["K"], F["EYE"], F["NOSTRIL"], F["MOUTH_U"]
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
    for i, rr, rh in F["HORN_RIMS"]:
        if i < len(R.horns):
            hn = R.horns[i]
            rims.append((H.at(hn["t"], 0, hn["u"]), _V((0, hn["dir"][0], hn["dir"][1])).normalized(), rr, rh))
    dark = {}
    moves = []
    up = H.U
    L = R.head_len
    for v in bm.verts:
        co = v.co
        t, x, u = _hf(R, H, co)
        if t < -0.15:
            continue
        n = v.normal
        disp, g = 0.0, 0.0
        for hroot, hdir, rr, rh in rims:
            hd = co - hroot
            ax = hd.dot(hdir)
            if -0.10 < ax < 0.12:
                rad = (hd - hdir * ax).length
                disp += rh * _m.exp(-((rad - rr) / (rr * 0.45)) ** 2) * _m.exp(-(ax / 0.05) ** 2)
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
        if t > 0.72:
            fade = _nh.smoothstep(0.72, 0.82, t)
            du = u - MOUTH_U - 0.012 * (1 - _nh.smoothstep(0.80, 1.0, t))
            groove = _m.exp(-(du / (0.013 * K)) ** 2)
            lip = _m.exp(-((du - 0.022 * K) / (0.013 * K)) ** 2)
            chin = _m.exp(-((du + 0.022 * K) / (0.012 * K)) ** 2)
            disp += fade * (-0.009 * K * groove + 0.006 * K * lip + 0.004 * K * chin)
            g = max(g, 1.1 * fade * groove)
        if 0.78 < t < 0.93 and u > -0.02:
            for tw in (0.81, 0.85, 0.89):
                ww = _m.exp(-(((t - tw) * L) / 0.005) ** 2) * _nh.smoothstep(-0.02, 0.04, u)
                disp -= 0.003 * ww
                g = max(g, 0.2 * ww)
        if 0.05 < t < 0.50 and u < 0.03:
            disp += 0.014 * _m.exp(-((t - 0.30) / 0.12) ** 2 - ((u + 0.11) / 0.08) ** 2)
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
    # browser's pointed upper lip: pull the middle of the upper lip forward and down into a hook
    if F["point_lip"] > 0:
        for v in bm.verts:
            t, x, u = _hf(R, H, v.co)
            if t < 0.86:
                continue
            w = _nh.smoothstep(0.86, 1.0, t) * _m.exp(-(x / 0.05) ** 2) * _nh.smoothstep(MOUTH_U - 0.01, MOUTH_U + 0.03, u)
            v.co += (H.F * 1.0 - H.U * 0.45) * (F["point_lip"] * w)
    bm.normal_update()
    return dark


def tubercles(bm, F):
    """Raised round skin bosses ("rivets") on the shoulder shield, flanks and haunches."""
    if F["tubercles"] <= 0:
        return
    y0, y1, zmin = F["tubercle_zone"]
    for v in bm.verts:
        co = v.co
        if not (y0 < co.y < y1) or co.z < zmin or abs(v.normal.x) < 0.25:
            continue
        d = _noise.voronoi(co * F.get("tubercle_freq", 24.0))[0][0]   # distance to the nearest cell centre
        bump = _nh.smoothstep(0.42, 0.08, d)                          # a round dome per cell
        v.co += v.normal * F["tubercles"] * bump * _nh.smoothstep(zmin, zmin + 0.08, co.z)
    bm.normal_update()


def _face_weight(R, H, co):
    return _nh.smoothstep(-0.12, 0.05, _hf(R, H, co)[0])


def _decimate_part(bm, R, H, head, target):
    mesh = _bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = _bpy.data.objects.new("_dec", mesh)
    _bpy.context.scene.collection.objects.link(obj)
    vg = obj.vertex_groups.new(name="part")
    inside = [v.index for v in mesh.vertices if (_face_weight(R, H, v.co) > 0.5) == head]
    vg.add(inside, 1.0, "REPLACE")
    dec = obj.modifiers.new("dec", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.vertex_group = "part"
    dec.use_symmetry = True
    dec.symmetry_axis = "X"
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


def weighted_decimate(bm, R, H, body_tris, head_tris):
    bm = _decimate_part(bm, R, H, False, body_tris)
    bm = _decimate_part(bm, R, H, True, head_tris)
    return bm


def set_eye(mb, p, n, R, F, H):
    """A small almond eye sunk in the socket: dark brown eyeball, a thin lid rim all round."""
    n = n.normalized()
    up = H.U - n * H.U.dot(n)
    up.normalize()
    side = up.cross(n).normalized()
    rot = _Matrix((side, up, n)).transposed()
    r_ = F["EYE"]["r"]
    c = p - n * r_ * 0.35
    mb.add(_nh.ellipsoid(tuple(c), (r_ * 1.15, r_ * 0.72, r_ * 0.55), subdivisions=2, rotation=rot), (0.20, 0.12, 0.06))
    look = (n * 0.9 + H.F * 0.3).normalized()
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.42 + up * r_ * 0.08), (r_ * 0.38, r_ * 0.36, r_ * 0.2),
                         subdivisions=1, rotation=rot), (0.01, 0.01, 0.01))
    mb.add(_nh.ellipsoid(tuple(c + look * r_ * 0.5 + up * r_ * 0.32 + side * r_ * 0.1), (r_ * 0.12,) * 3,
                         subdivisions=1), (0.9, 0.9, 0.86))
    skin = tuple(k * 0.7 for k in R.coat)
    for h in (0.66, -0.64):
        mb.add(_nh.ellipsoid(tuple(p + up * r_ * h + n * r_ * 0.02), (r_ * 1.35, r_ * 0.34, r_ * 0.36),
                             subdivisions=2, rotation=rot), skin)


def ear(mb, R, F, H, sx, col):
    """A tall, pointed funnel ear, cupped open toward the front and side, at the back of the skull."""
    el, er, et = R.ears
    w, top, _b = r._profile(R, et)
    base = H.at(et, sx * w * 0.72, top * 0.70)
    lean, upw = F["ear_shape"]
    d = (_V((sx * lean, 0.10, 0)) + H.U * upw).normalized()
    opening = (_V((sx * 0.45, 0, 0)) + H.F * 0.9).normalized()
    opening = (opening - d * opening.dot(d)).normalized()
    bx = d.cross(opening).normalized()
    bm = _bmesh.new()
    loops = []
    steps, sides = 10, 16
    for i in range(steps + 1):
        s_ = i / steps
        pos = base + d * (el * s_ - er * 0.8)
        rad = er * (1.0 + 0.3 * _m.sin(s_ * _m.pi)) * (1 - s_ ** 1.5) ** 0.85 + 0.002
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
    if F["ear_fringe"] > 0:   # a fringe of long hair along the rim and tip
        hair = tuple(k * 0.6 for k in R.dark)
        for k in range(9):
            s_ = 0.35 + 0.65 * k / 8
            for side in (-1, 1):
                p0 = base + d * (el * s_ - er * 0.8) + bx * side * er * (1.0 - 0.7 * s_)
                tip = p0 + (bx * side * 0.6 + d * 0.8).normalized() * F["ear_fringe"]
                mb.add(_nh.tube([tuple(p0), tuple(tip)], [er * 0.12, 0.0], sides=4), hair)


def nails(mb, R):
    for foot, rf in R._feet:
        for a in (-0.75, 0.0, 0.75):
            d = _V((_m.sin(a), -_m.cos(a), 0))
            c = foot + d * rf * 0.9 + _V((0, -rf * 0.15, rf * 0.22))
            mb.add(_nh.ellipsoid(tuple(c), (rf * (0.42 if a == 0 else 0.36), rf * 0.3, rf * 0.26), subdivisions=2),
                   r.NAIL, alpha=_nh.HORN_ALPHA)


def build_rhino(R, F, extra=None):
    """nh_rhino body + legs + this file's head loft and sculpted face. F: a FACE-like dict.
    extra(fused, R, F, H) runs on the full-resolution skin after the face (species sculpting).

    --rest (R.rest): this build is shared by ceratotherium_simum.py, dicerorhinus_sumatrensis.py,
    rhinoceros_unicornis.py and metamynodon_planifrons.py (each with their own RHINO/FACE), and
    all of them bypass nh_rhino.build() with this sculpted-face build, so it needed its own copy
    of the rest_spec(R)/legs_rest()/tail(rest=True) branch nh_rhino.py added for the generic case
    (see teleoceras_major.py, which went first for the rhino kit) - extending it here in one place
    gives all four species the REST pose. cut_folds() is skipped for REST (its fold lines are
    tuned to absolute z heights of the standing pose); the coat_hair species (Sumatran rhino) keep
    nh_rhino.coat() but with a lower z_min, for the same reason."""
    F = dict(FACE, **F)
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
    b.add(head_loft(RB, F, H), lambda co, n: _nh.lerp(col, skin, _nh.smoothstep(0.66, 1.0, _hf(RB, H, co)[0])))
    r.tail(b, RB, col, rest=R.rest)
    fused = b.fuse(voxel=R.voxel, smooth=6, smooth_factor=0.5, max_tris=None)
    fused.normal_update()
    grooves = {} if R.rest else r.cut_folds(fused, RB, H)
    face = sculpt_face(fused, RB, F, H)
    tubercles(fused, F)
    if extra:
        extra(fused, RB, F, H)
    if F["coat_hair"]:
        keep = {v: (v.co.copy(), _nh.smoothstep(0.15, 0.62, _hf(RB, H, v.co)[0])) for v in fused.verts
                if _hf(RB, H, v.co)[0] > 0.0}
        r.coat(fused, RB, z_min=(0.02 if R.rest else 0.12))
        for v, (co0, w) in keep.items():
            v.co = v.co.lerp(co0, w)
        fused.normal_update()
    cl = fused.loops.layers.color.get("Col")
    for v, gw in list(grooves.items()) + list(face.items()):
        k = min(1.0, gw * (R.fold_dark if v in grooves else 0.6))
        for lp in v.link_loops:
            c = lp[cl]
            f_ = 1 - (0.55 if v in grooves else 0.8) * k
            lp[cl] = (c[0] * f_, c[1] * f_, c[2] * f_, 1.0)
    fused = weighted_decimate(fused, R, H, F["BODY_TRIS"], F["HEAD_TRIS"])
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
        o = H.at(F["EYE"]["t"], 0, F["EYE"]["u"])
        p, n = surf.hit(o, (sx, 0, 0))
        set_eye(mb, p, n, R, F, H)
        ear(mb, R, F, H, sx, col)
    for hn in R.horns:
        r.horn(mb, R, H, surf, hn)
    nails(mb, R)
    obj = mb.to_object(R.name)
    _nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{R.name}: height {top:.3f}, length {obj.dimensions.y:.3f}, "
          f"tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


def build():
    return build_rhino(RHINO, FACE)


if __name__ == "__main__":
    _nh.run(build, RHINO.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))

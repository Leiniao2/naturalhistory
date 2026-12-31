"""
Procedural grey wolf (Canis lupus, Pleistocene to today across the northern
hemisphere) for map colonies.

The largest wild dog, about 1.0-1.5 m long plus the tail: long legs, a deep,
narrow chest, a long muzzle, tall pointed ears and a bushy, hanging tail.
Grizzled grey coat, darker along the back with a dark saddle, paler buff legs
and a cream throat and belly. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

--rest: the resting pose (CanisLupusRest.fbx, species.json restModel) - a sprawled lie: the
canid kit's own trunk/neck/head (kit_trunk/kit_neck_head, fixed absolute coordinates, not
Layout-relative, so nh_neo_quad's generic rest_spec() does nothing for them) are instead lowered
by DROP via the kit's _v() helper, so every kit part built through it - trunk, neck, head, tail -
stays self-consistent automatically; new kit_front_leg_rest/kit_hind_leg_rest fold the legs
forward along the ground and kit_tail_rest trails the tail flat behind instead of hanging down
from the (now low) root. This is opt-in (REST, default off): aenocyon_dirus.py / epicyon_haydeni.py
reuse this same kit for their own species but never request rest=True, so they are unaffected.

Usage:
  blender --background --python tools/blender/canis_lupus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/CanisLupus.fbx (--rest: CanisLupusRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402


def nose(mb, L, surf):
    """Black nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (0.022, 0.016, 0.016), subdivisions=2), (0.05, 0.04, 0.04))

def wolf_marks(saddle, cream, tan, amount=1.0):
    """Grey wolf face and coat marks (face photos: Commons "Front view of a resting Canis lupus ssp",
    "Eurasian wolf 2"): a dark grizzled saddle over the shoulders and back; cream-white cheeks below
    the eyes, lips, chin and throat; a pale spot above each eye; a tawny muzzle with a slightly
    darker bridge line; grey forehead."""
    def f(co, n, c, s):
        L = q.Layout(s)
        co = Vector(co)
        HL = s.head_len
        if L.ys - 0.12 < co.y < L.yh + 0.08 and n.z > 0.25:
            k = nh.smoothstep(0.45, 0.85, n.z) * (0.75 + 0.25 * noise.noise(co * 18.0))
            c = nh.lerp(c, saddle, 0.6 * k * amount)
        d = co - L.hb
        t = d.dot(L.F) / HL
        up = d.dot(L.U) / HL
        x = abs(co.x) / HL
        if -0.15 < t < 1.2 and abs(up) < 0.4 and x < 0.4:
            if t > 0.45:                                                  # muzzle
                c = nh.lerp(c, tan, 0.55 * amount)
                if up > 0.06 and x < 0.035:
                    c = nh.lerp(c, saddle, 0.35 * amount)                 # bridge line
            if (0.12 < t < 0.62 and x > 0.10 and up < 0.07 - 0.1 * t) or (t > 0.5 and up < -0.06):
                c = nh.lerp(c, cream, 0.85 * amount)                      # cheeks, lips, chin
            e = ((t - 0.43) / 0.07) ** 2 + ((up - 0.17) / 0.04) ** 2 + ((x - 0.12) / 0.06) ** 2
            if e < 1.0:
                c = nh.lerp(c, cream, 0.7 * (1.0 - e) * amount)           # pale spot above the eye
        dn = co - L.neck0
        if dn.dot(L.neck_dir) > -0.02 and n.z < -0.2 and co.y < L.ys + 0.02 and co.z > s.leg_f * 0.8:
            c = nh.lerp(c, cream, 0.75 * nh.smoothstep(-0.2, -0.6, n.z) * amount)   # throat and fore-chest
        return c
    return f


# ================================================================== canid kit (2026-12-28)
# A lofted wolf-type body that replaces nh_neo_quad's generic torso / legs / neck / head / tail in
# this process only (install(P)); aenocyon_dirus.py and epicyon_haydeni.py use it with their own P.
# Units: metres for a grey wolf standing 0.81 m at the withers (Mech 1974; skeleton Commons
# "Canis lupus italicus skeleton", Mexican wolf side photo, Eurasian wolf photos), nose toward -Y.
# Every coordinate is multiplied by P["scale"].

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


def _sgnpow(x, e):
    return math.copysign(abs(x) ** e, x)


def _ring_faces(bm, rings, cap=True):
    sides = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def head_loft(L, rows, sides=28, steps=4):
    """Superellipse sections along the head axis: (t, top, bottom, half width, n, narrowing at the
    top, narrowing at the bottom), all in head lengths (as epicyon_haydeni's SKULL rows)."""
    bm = bmesh.new()
    rings = []
    for t, top, bot, w, n, kt, kb in _catmull(rows, steps):
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            zz = _sgnpow(math.sin(a), 2.0 / n)
            cc = _sgnpow(math.cos(a), 2.0 / n)
            ww = w * (1.0 - kt * max(0.0, zz) ** 2 - kb * max(0.0, -zz) ** 2)
            u = top * zz if zz > 0 else -bot * zz
            ring.append(bm.verts.new(Vector(L.h(t, cc * ww, u))))
        rings.append(ring)
    return _ring_faces(bm, rings)


def ear_shell(base, up, front, H, W, D, T, col_out, col_in):
    """A cupped, pointed-triangular ear: the hollow faces `front`, a thin rim, cream fur inside."""
    up = Vector(up).normalized()
    front = (Vector(front) - up * Vector(front).dot(up)).normalized()
    side = up.cross(front).normalized()
    nu, nv = 9, 10
    bm = bmesh.new()

    def wid(u):
        return W * max(0.0, 1.0 - u) ** 0.85 * (1.0 + 0.15 * math.sin(u * math.pi))

    fr, bk = [], []
    for i in range(nu + 1):
        u = i / nu
        rf, rb = [], []
        for j in range(nv + 1):
            v = -1.0 + 2.0 * j / nv
            cup = D * (1.0 - v * v) * (1.0 - u ** 1.4)
            p = Vector(base) + up * (u * H) + side * (v * max(wid(u), W * 0.03)) - front * cup
            th = T * (0.35 + 0.65 * (1.0 - v * v)) * (1.0 - 0.6 * u)
            rf.append(bm.verts.new(p))
            rb.append(bm.verts.new(p - front * th))
        fr.append(rf)
        bk.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([fr[i][j], fr[i][j + 1], fr[i + 1][j + 1], fr[i + 1][j]])
            bm.faces.new([bk[i][j], bk[i + 1][j], bk[i + 1][j + 1], bk[i][j + 1]])
    for i in range(nu):
        for j in (0, nv):
            bm.faces.new([fr[i][j], fr[i + 1][j], bk[i + 1][j], bk[i][j]])
    for j in range(nv):
        bm.faces.new([fr[nu][j], fr[nu][j + 1], bk[nu][j + 1], bk[nu][j]])
        bm.faces.new([fr[0][j], bk[0][j], bk[0][j + 1], fr[0][j + 1]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = Vector(co) - Vector(base)
        u = max(0.0, d.dot(up) / H)
        v = abs(d.dot(side)) / max(wid(min(u, 0.99)), 1e-4)
        if n.dot(front) > 0.25:
            return nh.lerp(col_out, col_in, nh.smoothstep(0.95, 0.55, v) * nh.smoothstep(0.9, 0.6, u))
        return col_out
    return bm, col


WOLF = dict(
    scale=1.0,
    # trunk stations (y, top, bottom, half width, bottom narrowing): deep, narrow, keeled chest
    # (floor at 0.51 of the withers height), strong tuck-up at the waist, level back, sloping croup
    trunk=[(-0.43, 0.66, 0.5, 0.07, 0.3), (-0.387, 0.76, 0.44, 0.12, 0.35), (-0.31, 0.81, 0.41, 0.145, 0.4), (-0.189, 0.805, 0.41, 0.15, 0.4), (-0.052, 0.79, 0.45, 0.145, 0.35), (0.086, 0.775, 0.53, 0.125, 0.2), (0.189, 0.77, 0.575, 0.115, 0.1), (0.292, 0.775, 0.56, 0.125, 0.1), (0.378, 0.77, 0.53, 0.125, 0.15), (0.447, 0.735, 0.53, 0.105, 0.2), (0.49, 0.67, 0.56, 0.07, 0.2), (0.507, 0.62, 0.595, 0.03, 0.0)],
    # forelimb joints (y, z), x out from the midline: point of shoulder, elbow, carpus, pastern, paw
    front=dict(x=0.085, shoulder=(-0.38, 0.58), elbow=(-0.28, 0.40), carpus=(-0.30, 0.14), fet=(-0.315, 0.05),
               paw=(-0.35, 0.0), r=[0.062, 0.046, 0.040, 0.026, 0.028, 0.024], paw_r=0.034),
    hind=dict(x=0.08, hip=(0.33, 0.68), stifle=(0.21, 0.47), hock=(0.42, 0.205), fet=(0.39, 0.05), paw=(0.36, 0.0),
              r=[0.075, 0.05, 0.045, 0.026, 0.024, 0.023], paw_r=0.032, thigh=(0.075, 0.16, 0.20)),
    # neck: root (y, z), end under the skull; half depth / half width at root and head; the ruff
    neck=dict(root=(-0.36, 0.66), head=(-0.55, 0.88), r0=(0.15, 0.115), r1=(0.11, 0.09), ruff=0.022),
    head_pitch=12, head_len=0.28,
    skull=[(-0.06, 0.14, -0.14, 0.17, 2.0, 0.2, 0.2),
           (0.05, 0.24, -0.22, 0.26, 2.0, 0.30, 0.20),
           (0.18, 0.285, -0.25, 0.30, 2.0, 0.36, 0.20),
           (0.32, 0.27, -0.23, 0.29, 2.1, 0.40, 0.25),
           (0.44, 0.20, -0.17, 0.21, 2.2, 0.36, 0.15),
           (0.53, 0.155, -0.15, 0.15, 2.4, 0.22, 0.05),
           (0.63, 0.14, -0.145, 0.135, 2.6, 0.18, 0.0),
           (0.75, 0.13, -0.135, 0.13, 2.8, 0.18, 0.0),
           (0.86, 0.12, -0.12, 0.125, 2.9, 0.16, 0.0),
           (0.93, 0.10, -0.095, 0.112, 2.8, 0.14, 0.0),
           (0.965, 0.07, -0.06, 0.082, 2.5, 0.10, 0.0),
           (0.985, 0.03, -0.025, 0.035, 2.0, 0.0, 0.0)],
    jaw=[(0.22, -0.05, -0.27, 0.20, 2.0, 0.2, 0.35),
         (0.40, -0.09, -0.245, 0.135, 2.2, 0.1, 0.35),
         (0.56, -0.11, -0.21, 0.105, 2.3, 0.05, 0.3),
         (0.71, -0.11, -0.185, 0.09, 2.3, 0.0, 0.3),
         (0.82, -0.10, -0.165, 0.075, 2.2, 0.0, 0.3),
         (0.88, -0.10, -0.145, 0.05, 2.0, 0.0, 0.3)],
    cheek=(0.26, 0.25, -0.10, (0.07, 0.13, 0.12)),     # cheek ruff tuft: t, side, u, radii (head lengths)
    brow=(0.43, 0.115, 0.15),                          # supraorbital tuft: t, side, u
    gape=[(0.93, -0.09), (0.84, -0.105), (0.73, -0.115), (0.62, -0.115), (0.55, -0.095)],
    ears=dict(t=0.17, side=0.20, u=0.20, H=0.36, W=0.165, D=0.05, T=0.02, tilt=(0.45, 0.12, 1.0)),
    nose=(0.068, 0.042, 0.048),                         # nose pad half sizes (head lengths)
    tail=dict(root=(0.48, 0.70), pts=[(0.52, 0.64), (0.56, 0.53), (0.585, 0.42), (0.60, 0.31), (0.60, 0.24)],
              r=[0.045, 0.058, 0.068, 0.068, 0.055, 0.025]),
    iris=(0.62, 0.42, 0.10), ear_col=(0.42, 0.33, 0.24), ear_in=(0.80, 0.76, 0.68), lip=(0.06, 0.05, 0.045),
)


def _P():
    return _KIT["P"]


_KIT = {"P": None}

REST = "--rest" in sys.argv       # sprawled lying pose (…Rest.fbx), opt-in: default behaviour unchanged
DROP = 0.35                        # how far the trunk/neck/head are lowered for REST (kit units, pre-scale)


def _v(y, z, x=0.0):
    k = _P()["scale"]
    if REST:
        z = z - DROP
    return Vector((x * k, y * k, z * k))


class KitLayout(q.Layout):
    """nh_neo_quad's Layout with the neck and head placed from the kit's numbers."""
    def __init__(self, s):
        super().__init__(s)
        P = _P()
        if P is None:
            return
        nk = P["neck"]
        self.neck0 = _v(*nk["root"])
        self.head0 = _v(*nk["head"])
        self.neck_dir = (self.head0 - self.neck0).normalized()
        p = math.radians(P["head_pitch"])
        self.F = Vector((0, -math.cos(p), -math.sin(p)))
        self.U = Vector((0, -math.sin(p), math.cos(p)))
        self.hb = self.head0 - self.F * s.head_len * 0.12


def kit_trunk(b, L):
    P = _P()
    k = P["scale"]
    drop = DROP if REST else 0.0   # kit_trunk builds raw (x,y,z) triples, not through _v(), so it
    c = q.colour_of(L.s, q.COAT)   # needs its own copy of the REST lowering to stay level with it
    bm = bmesh.new()
    rings = []
    for y, zt, zb, hw, kb in _catmull(P["trunk"], 3):
        zc, hh = (zt + zb) / 2 - drop, (zt - zb) / 2
        ring = []
        for m in range(28):
            a = m / 28 * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.14 * max(0.0, sa) ** 2 - kb * max(0.0, -sa) ** 2)
            ring.append(bm.verts.new((ca * w * k, y * k, (zc + sa * hh) * k)))
        rings.append(ring)
    b.add(_ring_faces(bm, rings), c)


def _paw(b, L, at, r, front):
    """Oval paw: a pad mass with four toes in front and their claws."""
    s = L.s
    col = q.colour_of(s, q.COAT)
    b.add(nh.ellipsoid(tuple(at + Vector((0, -r * 0.2, r * 0.55))), (r * 0.95, r * 1.35, r * 0.62)), col)
    for i, (dx, dy) in enumerate(((-0.62, -0.95), (-0.22, -1.35), (0.22, -1.35), (0.62, -0.95))):
        t = at + Vector((dx * r, dy * r, r * 0.42))
        b.add(nh.ellipsoid(tuple(t), (r * 0.36, r * 0.48, r * 0.40)), col)
        s._claws.append((t + Vector((0, -r * 0.38, -r * 0.18)), Vector((0, -1, -0.7)).normalized(), r * 0.5))


def kit_front_leg(b, L, x, stride):
    P = _P()
    f = P["front"]
    k = P["scale"]
    sx = 1 if x > 0 else -1
    X = f["x"] * sx
    col = q.colour_of(L.s, q.COAT)
    sh = _v(*f["shoulder"], x=X * 1.05)
    el = _v(f["elbow"][0], f["elbow"][1], x=X * 1.1)
    ca = _v(f["carpus"][0] + stride * 0.6 / k, f["carpus"][1], x=X)
    fe = _v(f["fet"][0] + stride / k, f["fet"][1], x=X)
    pw = _v(f["paw"][0] + stride / k, f["paw"][1], x=X)
    r = [v * k for v in f["r"]]
    # shoulder blade + triceps: a flat mass from the withers to the elbow
    top = _v(f["shoulder"][0] + 0.10, 0.76, x=X * 0.95)
    b.add(nh.tube([tuple(top), tuple(sh), tuple(el)], [r[0] * 0.8, r[0] * 1.0, r[1]], sides=14), col)
    b.add(nh.ellipsoid(tuple(el.lerp(sh, 0.45) + Vector((0, 0.03 * k, 0))), (r[0] * 0.6, r[0] * 1.2, r[0] * 1.6)), col)
    b.add(nh.tube([tuple(el), tuple(el.lerp(ca, 0.3)), tuple(ca), tuple(fe), tuple(pw + Vector((0, -0.01 * k, r[5])))],
                  [r[1], r[2], r[3], r[4], r[5]], sides=14, scale_xy=(1.15, 0.9)), col)
    b.add(nh.ellipsoid(tuple(el + Vector((0, 0.02 * k, 0.01 * k))), (r[1] * 0.8, r[1] * 0.9, r[1])), col)   # olecranon
    _paw(b, L, pw, f["paw_r"] * k, True)


def kit_hind_leg(b, L, x, stride):
    P = _P()
    h = P["hind"]
    k = P["scale"]
    sx = 1 if x > 0 else -1
    X = h["x"] * sx
    col = q.colour_of(L.s, q.COAT)
    hp = _v(*h["hip"], x=X * 1.2)
    st = _v(h["stifle"][0] + stride * 0.3 / k, h["stifle"][1], x=X * 1.2)
    ho = _v(h["hock"][0] + stride * 0.7 / k, h["hock"][1], x=X)
    fe = _v(h["fet"][0] + stride / k, h["fet"][1], x=X)
    pw = _v(h["paw"][0] + stride / k, h["paw"][1], x=X)
    r = [v * k for v in h["r"]]
    # thigh: the big muscle mass from the croup down to the stifle, wide fore-aft (the "ham")
    tw, tl, th = [v * k for v in h["thigh"]]
    b.add(nh.ellipsoid(tuple(hp.lerp(st, 0.45) + Vector((0, 0.035 * k, 0))), (tw, tl * 0.75, th),
                       rotation=nh.Matrix.Rotation(math.radians(-25), 3, "X")), col)
    b.add(nh.tube([tuple(hp), tuple(st), tuple(st.lerp(ho, 0.35)), tuple(ho), tuple(fe), tuple(pw + Vector((0, -0.01 * k, r[5])))],
                  [r[0], r[1], r[2], r[3], r[4], r[5]], sides=14, scale_xy=(1.2, 0.85)), col)
    b.add(nh.ellipsoid(tuple(st.lerp(ho, 0.3) + Vector((0, 0.012 * k, 0))), (r[2] * 0.85, r[2] * 1.2, r[2] * 2.0)), col)  # gaskin
    b.add(nh.ellipsoid(tuple(ho + Vector((0, 0.022 * k, 0.01 * k))), (r[3] * 0.7, r[3] * 0.9, r[3] * 1.1)), col)       # point of hock
    _paw(b, L, pw, h["paw_r"] * k, False)


# ------------------------------------------------------------ REST (sprawled lie): the trunk and
# head are already lowered by DROP (every part reached through _v(), see _v() above), so these
# just need to fold the legs forward along the ground and lay the tail flat behind.

def kit_front_leg_rest(b, L, x):
    P = _P()
    f = P["front"]
    k = P["scale"]
    sx = 1 if x > 0 else -1
    X = f["x"] * sx
    col = q.colour_of(L.s, q.COAT)
    r = [v * k for v in f["r"]]
    sh = _v(f["shoulder"][0] + 0.05, f["shoulder"][1] - 0.03, x=X * 1.05)   # shoulder, against the lowered chest
    el = Vector((X * 1.08 * k, sh.y - 0.09 * k, max(r[1] * 0.8, sh.z - 0.15 * k)))
    pw = Vector((X * k, sh.y - 0.34 * k, 0.0))                              # paw flat on the ground, well forward
    b.add(nh.ellipsoid(tuple(sh), (r[0] * 0.95, r[0] * 1.15, r[0] * 1.35)), col)             # shoulder mass
    b.add(nh.tube([tuple(sh), tuple(el)], [r[0] * 0.95, r[1] * 1.05], sides=14, scale_xy=(0.7, 1.0)), col)  # upper arm, folded down
    b.add(nh.ellipsoid(tuple(el), (r[1] * 0.9, r[1] * 1.0, r[1] * 1.1)), col)                # elbow
    b.add(nh.tube([tuple(el), tuple(el.lerp(pw, 0.5)), tuple(pw)], [r[2] * 0.9, r[3] * 0.95, r[4] * 0.9],
                  sides=14, scale_xy=(1.1, 0.9)), col)                                        # forearm, forward along the ground
    _paw(b, L, pw, f["paw_r"] * k, True)


def kit_hind_leg_rest(b, L, x):
    P = _P()
    h = P["hind"]
    k = P["scale"]
    sx = 1 if x > 0 else -1
    X = h["x"] * sx
    col = q.colour_of(L.s, q.COAT)
    r = [v * k for v in h["r"]]
    tw, tl_, th = [v * k for v in h["thigh"]]
    hp = _v(h["hip"][0], h["hip"][1] - 0.08, x=X * 1.2)                   # haunch, against the lowered rump
    st = Vector((X * 1.18 * k, hp.y - 0.12 * k, max(r[1] * 0.75, hp.z - 0.12 * k)))
    pw = Vector((X * k, hp.y - 0.34 * k, 0.0))                             # paw tucked forward under the belly
    b.add(nh.ellipsoid(tuple(hp), (tw * 1.0, tl_ * 0.9, th * 0.75),
                       rotation=nh.Matrix.Rotation(math.radians(-8), 3, "X")), col)           # haunch, settled low
    b.add(nh.tube([tuple(hp), tuple(st)], [r[0] * 0.95, r[1] * 1.0], sides=14), col)          # thigh
    b.add(nh.ellipsoid(tuple(st), (r[1] * 0.9, r[1] * 1.0, r[1] * 1.1)), col)                 # stifle
    b.add(nh.tube([tuple(st), tuple(st.lerp(pw, 0.5)), tuple(pw)], [r[2] * 0.9, r[3] * 0.95, r[4] * 0.9],
                  sides=14, scale_xy=(1.1, 0.9)), col)                                        # gaskin, tucked forward
    _paw(b, L, pw, h["paw_r"] * k, False)


def kit_tail_rest(b, L):
    """Trailing back along the ground behind the (lowered) rump, instead of hanging down from it:
    the same root and y-progression as kit_tail() (unaffected by DROP) but flattened in z, tapering
    from the (already-lowered) root height down to just above the ground at the tip."""
    P = _P()
    tl = P["tail"]
    k = P["scale"]
    col = q.colour_of(L.s, q.COAT)
    root = _v(*tl["root"])
    pts = [root]
    n = len(tl["pts"])
    for i, (y, _z) in enumerate(tl["pts"]):
        t = (i + 1) / n
        pz = max(0.012 * k, root.z * (1.0 - 0.8 * t))
        pts.append(Vector((0.0, y * k, pz)))
    b.add(nh.tube([tuple(p) for p in pts], [r * k for r in tl["r"]], sides=14, scale_xy=(0.9, 0.6)), col)


def kit_neck_head(b, L):
    P = _P()
    s = L.s
    k = P["scale"]
    c = q.colour_of(s, q.COAT)
    nk = P["neck"]
    n0, n1 = L.neck0 - L.neck_dir * 0.06 * k, L.head0 + L.F * 0.02 * k
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    rings = []
    for i in range(9):
        t = i / 8
        cc = n0.lerp(n1, t) + Vector((0, 0, 0.02 * k * math.sin(t * math.pi)))
        tan = (n1 - n0).normalized()
        fwd = X.cross(tan).normalized()
        if fwd.y > 0:
            fwd = -fwd
        e = t * t * (3 - 2 * t)
        hd = (nk["r0"][0] * (1 - e) + nk["r1"][0] * e) * k
        hw = (nk["r0"][1] * (1 - e) + nk["r1"][1] * e) * k
        ring = []
        for m in range(20):
            a = m / 20 * math.tau
            sa, ca = math.sin(a), math.cos(a)
            ring.append(bm.verts.new(cc + X * (ca * hw * (1 - 0.1 * max(0, sa) ** 2)) + fwd * (sa * hd)))
        rings.append(ring)
    b.add(_ring_faces(bm, rings), c)
    # ruff: thick fur on the throat and the sides of the neck behind the cheeks
    if nk["ruff"] > 0:
        rf = nk["ruff"] * k
        for t, side, up in ((0.35, 0, -1), (0.55, 0, -1), (0.6, 1, 0), (0.6, -1, 0), (0.3, 1, 0), (0.3, -1, 0)):
            cc = n0.lerp(n1, t)
            fwd = X.cross((n1 - n0).normalized()).normalized()
            if fwd.y > 0:
                fwd = -fwd
            o = cc + X * side * (nk["r0"][1] * k * 0.75) + fwd * (nk["r0"][0] * k * 0.55 if up else 0)
            b.add(nh.ellipsoid(tuple(o), (rf * 1.4, rf * 2.2, rf * 2.4)), c)
    HL = s.head_len
    b.add(head_loft(L, P["skull"]), c)
    b.add(head_loft(L, P["jaw"], sides=20), c)
    t, sd, u, rr = P["cheek"]
    bt, bs, bu = P["brow"]
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(t, sx * sd, u), tuple(v * HL for v in rr)), c)              # cheek ruff
        b.add(nh.ellipsoid(L.h(bt, sx * bs, bu), (0.06 * HL, 0.09 * HL, 0.045 * HL)), c)  # brow tuft
        b.add(nh.ellipsoid(L.h(0.82, sx * 0.075, -0.075), (0.05 * HL, 0.12 * HL, 0.05 * HL)), c)   # upper lip flews


def kit_tail(b, L):
    P = _P()
    tl = P["tail"]
    k = P["scale"]
    pts = [_v(*tl["root"])] + [_v(*p) for p in tl["pts"]]
    b.add(nh.tube([tuple(p) for p in pts], [r * k for r in tl["r"]], sides=14, scale_xy=(0.9, 1.0)),
          q.colour_of(L.s, q.COAT))


def kit_details(mb, L, surf):
    """Nose pad with nostrils, gape line, cupped pointed ears; then the species' own extras."""
    P = _P()
    s = L.s
    HL = s.head_len
    F, U, X = L.F, L.U, Vector((1, 0, 0))
    rot = nh.Matrix((X, F, U)).transposed()
    p, _n = surf.hit(L.h(0.85, 0, 0.05), F)
    nw, nl, nhh = [v * HL for v in P["nose"]]
    pad = p - F * nl * 0.25
    mb.add(nh.ellipsoid(tuple(pad), (nw, nl, nhh), subdivisions=3, rotation=rot,
                        deform=lambda v: 1.0 - 0.18 * max(0.0, v.z) ** 2), (0.04, 0.035, 0.035))
    for sx in (-1, 1):
        o = pad + F * nl * 0.75 + X * (sx * nw * 0.45) - U * nhh * 0.1
        r2 = nh.Matrix.Rotation(sx * 0.5, 3, F) @ rot
        mb.add(nh.ellipsoid(tuple(o), (nw * 0.3, nl * 0.35, nhh * 0.28), subdivisions=2, rotation=r2), (0.005, 0.004, 0.004))
        pts = []
        for t, u in P["gape"]:
            o2 = Vector(L.h(t, 0, u))
            hit, _n2 = surf.hit(o2, tuple(X * sx))
            pts.append(hit + (hit - o2).normalized() * 0.0006)
        mb.add(nh.tube([tuple(q_) for q_ in pts], [0.0026 * HL / 0.26] * len(pts), sides=6), P["lip"])
        e = P["ears"]
        o = Vector(L.h(e["t"], sx * e["side"], e["u"]))
        q0, qn = surf.near(o)
        base = q0 - qn * e["T"] * HL
        tx, ty, tz = e["tilt"]
        bm, col = ear_shell(base, (sx * tx, ty, tz), (sx * 0.45, -1.0, 0.1), e["H"] * HL, e["W"] * HL, e["D"] * HL,
                            e["T"] * HL, P["ear_col"], P["ear_in"])
        mb.add(bm, col)
    if _KIT.get("extra_details"):
        _KIT["extra_details"](mb, L, surf)


def install(P, extra_details=None):
    """Swap the kit's parts into nh_neo_quad for this process (call from the species' __main__)."""
    _KIT["P"] = P
    _KIT["extra_details"] = extra_details
    q.Layout = KitLayout
    q.torso, q.leg_front, q.leg_hind, q.neck_head, q.tail = kit_trunk, kit_front_leg, kit_hind_leg, kit_neck_head, kit_tail
    q.leg_front_rest, q.leg_hind_rest, q.tail_rest = kit_front_leg_rest, kit_hind_leg_rest, kit_tail_rest
    orig = _KIT.setdefault("set_eye", q.set_eye)
    q.set_eye = lambda mb, at, out, r, skin, forward, iris=None: orig(mb, at, out, r, skin, forward, iris=P["iris"])


def tail_tip(color, z1=0.34, amount=0.85):
    """Dark tip of the hanging tail."""
    def f(co, n, c, s):
        P = _P()
        k = P["scale"] if P else 1.0
        if co[1] > P["tail"]["root"][0] * k + 0.04 * k and co[2] < z1 * k:
            return nh.lerp(c, color, amount * nh.smoothstep(z1 * k, (z1 - 0.07) * k, co[2]))
        return c
    return f


HEAD_LEN = 0.28
SPEC = q.Spec(
    name="CanisLupusRest" if REST else "CanisLupus",
    rest=REST,
    leg_f=0.52, leg_h=0.54, length=0.70, girth=(0.14, 0.20), belly=0.85,
    leg_r=(0.045, 0.05), foot="paw", stride=0.11,
    neck_len=0.25, neck_angle=40, neck_r=(0.15, 0.11),
    head_len=HEAD_LEN, head_r=(0.12, 0.11), snout_r=(0.042, 0.048), head_pitch=12, eye_t=0.465,
    eye_u=0.105 * HEAD_LEN / 0.11, eye_r=0.013,
    ears="none", tail_len=0.0,
    coat=(0.47, 0.41, 0.32), dark=(0.30, 0.27, 0.22), pale=(0.74, 0.67, 0.55),   # linear: grizzled tawny-grey
    mane_col=(0.10, 0.09, 0.08), countershade=0.6,
    pattern=q.combine(q.lower_legs((0.55, 0.45, 0.33), z1=0.45, amount=0.7),
                      wolf_marks((0.10, 0.09, 0.08), (0.80, 0.76, 0.68), (0.50, 0.36, 0.22)),
                      tail_tip((0.06, 0.05, 0.05))),
    extra_details=kit_details,
    shag=0.004, voxel=0.012, max_tris=3300,
)

if __name__ == "__main__":
    install(WOLF)
    q.main(SPEC)

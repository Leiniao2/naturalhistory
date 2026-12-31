"""
Procedural marsupial lion (Thylacoleo carnifex, Pleistocene of Australia) for
map colonies.

A leopard-sized but very heavily built predator, pound for pound one of the
strongest-biting mammals known: a short, deep, cat-like head with blade-like
cheek teeth, extremely powerful forelimbs (with a huge thumb claw), a long,
thick tail and plantigrade-ish hind feet. Tawny coat; the dark stripes across
the back follow an Aboriginal rock painting thought to show it.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (ThylacoleoCarnifexRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).

Usage:
  blender --background --python tools/blender/thylacoleo_carnifex.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ThylacoleoCarnifex.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

# ---------------------------------------------------------------- head (b18 face rework)
# Lofted head measured on the skull photos (Thylacoleo_skull, Owen 1859 fig. 18), the Naracoorte mount and the
# Wroe-lab skeletal (Thylacoleo_skeleton_diagram B): a short, very deep, very broad, cat-like head - zygomatic
# width ~0.85 of the head length, the face widest under and behind the eye, a domed forehead with a short
# stop, a short blunt muzzle (~0.4 of the head) ending in a broad nose, a deep lower jaw, the eyes set
# forward-out; round ears. Rows: (t along the head axis in head lengths, top, bottom, half-width).
HEAD = [
    (-0.06, 0.15, -0.15, 0.17),
    (0.06, 0.32, -0.30, 0.34),
    (0.20, 0.38, -0.38, 0.42),
    (0.34, 0.37, -0.41, 0.45),
    (0.48, 0.31, -0.38, 0.37),
    (0.62, 0.255, -0.33, 0.27),
    (0.76, 0.225, -0.29, 0.225),
    (0.88, 0.205, -0.255, 0.20),
    (0.96, 0.175, -0.215, 0.175),
    (1.01, 0.125, -0.155, 0.125),
    (1.03, 0.05, -0.07, 0.06),
]
EYE_T, EYE_U = 0.47, 0.13
HEAD_LEN = 0.29


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    side = abs(x)
    d = 0.03 * _g(t, 0.45, 0.06) * _g(z, 0.6, 0.2) * side               # brow
    d += 0.06 * _g(t, 0.34, 0.12) * _g(z, -0.2, 0.35) * side             # zygomatic arch
    d += 0.04 * _g(t, 0.18, 0.1) * _g(z, -0.55, 0.3) * side              # masseter
    lipz = nh.smoothstep(0.55, 0.7, t) * (1 - nh.smoothstep(0.95, 1.03, t))
    d += 0.025 * lipz * _g(z, -0.35, 0.2) * side                         # upper lip pads
    d -= 0.018 * lipz * _g(z, -0.78, 0.15) * side                        # chin
    d -= 0.016 * _g(t, 0.50, 0.04) * _g(z, 0.38, 0.15) * side            # orbit
    return d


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


def _H(L, t, x=0.0, u=0.0):
    """Head-local point (HEAD_LEN units) on the builder's head axis."""
    return tuple(L.hb + L.F * (t * HEAD_LEN) + Vector((x * HEAD_LEN, 0, 0)) + L.U * (u * HEAD_LEN))


def head_extra(b, L):
    s = L.s
    sides = 32
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 5):
        mid, hh = (top + bot) * 0.5, (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, z = math.cos(a), math.sin(a)
            if z > 0:
                e = 2.0 / 2.5
                cx, z = math.copysign(abs(cx) ** e, cx), abs(z) ** e
            ww = w * (1.0 - 0.2 * max(0.0, -z) * nh.smoothstep(0.4, 0.7, t))
            px, pz = cx * ww, mid + z * hh
            r = math.hypot(cx, z) or 1.0
            off = _head_offset(t, cx / r, z / r)
            ring.append(bm.verts.new(Vector(_H(L, t, px + cx / r * off, pz + z / r * off))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, s.coat)


def _rot(out, up=(0, 0, 1)):
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """Small rounded ear (restorations; wombat/koala relatives), a thin cupped shell set wide on the crown."""
    o = Vector(_H(L, 0.16, sx * 0.25, 0.18))
    base, n = surf.hit(o, (sx * 0.7, 0, 1.0))
    base = base - n * 0.008
    up = Vector((sx * 0.55, 0.15, 1.0)).normalized()
    face = Vector((sx * 0.45, -1.0, 0.0)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.06, 0.034
    rows, cols = 7, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        k = max(0.0, (u - 0.3) / 0.7)
        w = W * (0.9 + 0.1 * min(1.0, u / 0.3)) * max(0.0, 1.0 - k * k) ** 0.5
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.012 * (1 - v * v) * (1 - u * 0.6)
            th = 0.003 + 0.006 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rf.append(bm.verts.new(p - face * cup + face * th * 0.2))
            rb.append(bm.verts.new(p - face * cup - face * th))
        front.append(rf)
        back.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]])
            bm.faces.new([back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]])
    for i in range(rows):
        for j in (0, cols):
            q4 = [front[i][j], back[i][j], back[i + 1][j], front[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([front[rows][j], front[rows][j + 1], back[rows][j + 1], back[rows][j]])
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    inner = (0.62, 0.48, 0.38)
    mb.add(bm, lambda co, nrm: inner if Vector(nrm).dot(face) > 0.3 else coat)


_builder_set_eye = q.set_eye
q.set_eye = lambda *a, **k: None   # this process only: the builder's side-cast eye is replaced in head_details


def head_details(mb, L, surf):
    """Forward-out eyes under the brow, the broad dark nose pad with nostrils, the mouth line, ears."""
    s = L.s
    for sx in (-1, 1):
        ear(mb, L, surf, sx, s.coat)
        o = Vector(_H(L, EYE_T, 0, EYE_U))
        d = (Vector((sx * 1.0, 0, 0)) + L.F * 0.75 + L.U * 0.1).normalized()
        p, n = surf.hit(o, d)
        _builder_set_eye(mb, p, n, 0.017, s.coat, L.F, iris=(0.45, 0.32, 0.12))
    p, _n = surf.hit(_H(L, 0.8, 0, 0.06), L.F)
    c = p - L.F * 0.012
    mb.add(nh.ellipsoid(tuple(c), (0.026, 0.017, 0.018), subdivisions=3, rotation=_rot(L.F, L.U)), (0.12, 0.09, 0.08))
    for sx in (-1, 1):
        nos = c + L.F * 0.013 + Vector((sx * 0.01, 0, 0)) - L.U * 0.002
        mb.add(nh.ellipsoid(tuple(nos), (0.005, 0.0035, 0.006), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.02, 0.015, 0.012))
        pts = []
        for t, u in ((0.55, -0.20), (0.68, -0.22), (0.82, -0.215), (0.94, -0.19), (1.0, -0.15)):
            o = Vector(_H(L, t, 0, u))
            q_, _nn = surf.hit(o, Vector((sx, 0, 0)) - L.U * 0.1)
            pts.append(tuple(q_ + (q_ - o).normalized() * 0.0008))
        mb.add(nh.tube(pts, [0.0, 0.003, 0.0035, 0.003, 0.002], sides=5), (0.08, 0.06, 0.04))


def face_paint(co, n, c, s):
    """Paler muzzle and cheeks, a darker crown and eye surround (restorations, inferred)."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t, u = d.dot(L.F) / HEAD_LEN, d.dot(L.U) / HEAD_LEN
    if t < -0.1 or t > 1.15 or abs(u) > 0.5:
        return c
    pale = (0.80, 0.70, 0.54)
    c = nh.lerp(c, pale, 0.6 * nh.smoothstep(0.0, -0.12, u) * nh.smoothstep(0.45, 0.65, t))
    e = math.hypot((t - EYE_T) / 0.1, (u - EYE_U) / 0.08)
    return nh.lerp(c, s.dark, 0.5 * max(0.0, 1.0 - e))

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="ThylacoleoCarnifexRest" if REST else "ThylacoleoCarnifex",
    rest=REST,
    # front higher than the hips (back slopes down to a low rump), massive forelimbs
    leg_f=0.46, leg_h=0.36, length=0.70, girth=(0.20, 0.23),
    leg_r=(0.088, 0.072), leg_taper=0.78, foot="paw", foot_r=1.3, stride=0.12,
    neck_len=0.16, neck_angle=18, neck_r=(0.15, 0.105),   # b18: neck narrower than the broad head
    # b18: the builder's head is shrunk inside the lofted cat-like head (head_extra, HEAD_LEN 0.25)
    head_len=0.20, head_r=(0.07, 0.08), snout_r=(0.035, 0.035), head_pitch=18, jaw=0.0, cranium=1.0,
    ears="none",
    tail_len=0.62, tail_r=0.07, tail_droop=0.45,
    coat=(0.50, 0.36, 0.20), dark=(0.30, 0.21, 0.12), pale=(0.74, 0.64, 0.48),
    pattern=q.combine(q.back_stripes((0.14, 0.10, 0.07), freq=9.0, amount=0.85, y0=0.0, y1=1.0), face_paint),
    extra=head_extra, extra_details=head_details,
    shag=0.004, voxel=0.015, max_tris=4600,   # b18: was the default 11000 (29.9k tris)
)

if __name__ == "__main__":
    q.main(SPEC)

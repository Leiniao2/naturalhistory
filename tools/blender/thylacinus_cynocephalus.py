"""
Procedural thylacine or Tasmanian tiger (Thylacinus cynocephalus, Pleistocene
to 1936; Australia, New Guinea and Tasmania) for map colonies.

The largest recent marsupial predator, about 1-1.3 m long plus a 50 cm tail: a
dog-like head that could gape very wide, rounded upright ears, a long body on
fairly short legs and a stiff, thick-based tail tapering like a kangaroo's.
Short sandy-brown fur with 13-21 dark stripes across the back and rump.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (ThylacinusCynocephalusRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).

Usage:
  blender --background --python tools/blender/thylacinus_cynocephalus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ThylacinusCynocephalus.fbx (--rest: …Rest.fbx)
"""

import math  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def nose(mb, L, surf, size=0.022, col=(0.05, 0.04, 0.04)):
    """Dark nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (size, size * 0.72, size * 0.72), subdivisions=2), col)


def stripes(color, n_bands=11):
    """Thylacine bands: 11 dark-brown stripes (real animals 13-19; fewer and wider so the
    voxel mesh (0.014) can hold them without aliasing into blotches) from mid-back over the rump to the tail
    base, each running from the spine down to mid-flank, the front ones shorter and fainter."""
    def f(co, nrm, c, s):
        L = q.Layout(s)
        y0 = L.ys + (L.yh - L.ys) * 0.35
        y1 = L.yh + s.girth[0] * 1.6
        if not (y0 <= co.y <= y1) or nrm.z < -0.3:
            return c
        u = (co.y - y0) / (y1 - y0)                     # 0 front .. 1 tail base
        ph = (u * n_bands) % 1.0
        band = 1.0 - nh.smoothstep(0.16, 0.26, abs(ph - 0.5))
        top = max(co.z, L.axis_z(co.y) + s.girth[1] * 0.2)
        reach = s.girth[1] * (0.7 + 0.7 * u)            # how far down the flank the band runs
        down = 1.0 - nh.smoothstep(reach * 0.75, reach, top - co.z)
        fade = 0.55 + 0.45 * nh.smoothstep(0.0, 0.3, u)
        return nh.lerp(c, color, band * down * fade)
    return f


# ---------------------------------------------------------------- head (b18 face rework)
# Lofted dog-like head, measured on the Hobart/Washington/Beaumaris zoo photos (side and three-quarter),
# Gould's plate and the skull (Thylacine_and_Coyote_skulls, Beutelwolfskelett): a broad, flat crown over
# wide zygomatic arches (skull width ~0.55 of its length), a shallow stop, a long, fairly deep muzzle
# (~0.5 of head length) tapering to a small black nose, a long gape running back under the eye, and
# rounded, erect ears set wide on the crown. Rows: (t along the head axis in head lengths, top,
# bottom (head units above / below the axis), half-width).
HEAD = [
    (-0.06, 0.13, -0.13, 0.14),
    (0.05, 0.25, -0.22, 0.25),
    (0.18, 0.29, -0.27, 0.30),
    (0.31, 0.27, -0.28, 0.30),
    (0.43, 0.215, -0.25, 0.23),
    (0.55, 0.17, -0.215, 0.165),
    (0.68, 0.145, -0.19, 0.135),
    (0.81, 0.13, -0.17, 0.118),
    (0.92, 0.12, -0.155, 0.105),
    (0.99, 0.105, -0.13, 0.09),
    (1.03, 0.07, -0.09, 0.065),
    (1.05, 0.03, -0.045, 0.035),
]
EYE_T = 0.44


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def _head_offset(t, x, z):
    """Radial push (head units): brow over the eye, zygomatic cheek, masseter, lip line, eye socket."""
    side = abs(x)
    d = 0.022 * _g(t, 0.42, 0.05) * _g(z, 0.62, 0.2) * side              # brow
    d += 0.05 * _g(t, 0.32, 0.1) * _g(z, -0.15, 0.35) * side             # cheek arch
    d += 0.03 * _g(t, 0.18, 0.08) * _g(z, -0.55, 0.3) * side             # masseter
    lipz = nh.smoothstep(0.5, 0.65, t) * (1 - nh.smoothstep(0.95, 1.04, t))
    d += 0.016 * lipz * _g(z, -0.35, 0.18) * side                        # upper lip roll
    d -= 0.012 * lipz * _g(z, -0.75, 0.15) * side                        # chin under the lip
    d -= 0.012 * _g(t, 0.47, 0.035) * _g(z, 0.45, 0.14) * side           # orbit in front of the brow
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


def head_extra(b, L):
    """The lofted head (the builder's own head is shrunk inside it)."""
    import bmesh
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
            if z > 0:   # flatter crown and muzzle bridge
                e = 2.0 / 2.6
                cx, z = math.copysign(abs(cx) ** e, cx), abs(z) ** e
            ww = w * (1.0 - 0.22 * max(0.0, -z) * nh.smoothstep(0.3, 0.6, t))   # jaw narrower than the cheeks
            px, pz = cx * ww, mid + z * hh
            r = math.hypot(cx, z) or 1.0
            off = _head_offset(t, cx / r, z / r)
            ring.append(bm.verts.new(Vector(L.h(t, px + cx / r * off, pz + z / r * off))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, s.coat)
    # nape: blend the broad occiput into the neck
    b.add(nh.ellipsoid(L.h(0.02, 0, -0.02), (0.22 * s.head_len, 0.16 * s.head_len, 0.22 * s.head_len)), s.coat)


def _rot(out, up=(0, 0, 1)):
    from mathutils import Matrix
    out = Vector(out).normalized()
    up = Vector(up)
    y = (up - out * up.dot(out)).normalized()
    return Matrix((y.cross(out).normalized(), y, out)).transposed()


def ear(mb, L, surf, sx, coat):
    """Short, erect, round-topped ear (zoo photos): a thin cupped shell, opening forward-out."""
    import bmesh
    o = Vector(L.h(0.14, sx * 0.17, 0.12))
    base, n = surf.hit(o, (sx * 0.55, 0, 1.0))
    base = base - n * 0.008
    up = Vector((sx * 0.35, 0.12, 1.0)).normalized()
    face = Vector((sx * 0.35, -1.0, 0.0)).normalized()
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized()
    H, W = 0.072, 0.03
    rows, cols = 8, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        k = max(0.0, (u - 0.4) / 0.6)
        w = W * (0.85 + 0.15 * min(1.0, u / 0.4)) * max(0.0, 1.0 - k * k) ** 0.5
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.011 * (1 - v * v) * (1 - u * 0.6)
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
    inner = (0.78, 0.66, 0.52)

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            return inner
        return coat
    mb.add(bm, col)


def head_details(mb, L, surf):
    """Ears, the black nose pad with nostrils, and the dark mouth line along the long gape."""
    s = L.s
    for sx in (-1, 1):
        ear(mb, L, surf, sx, s.coat)
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    c = p - L.F * 0.008
    mb.add(nh.ellipsoid(tuple(c), (0.019, 0.015, 0.014), subdivisions=3, rotation=_rot(L.F, L.U)), (0.04, 0.035, 0.035))
    for sx in (-1, 1):
        nos = c + L.F * 0.011 + Vector((sx * 0.007, 0, 0)) - L.U * 0.001
        mb.add(nh.ellipsoid(tuple(nos), (0.004, 0.003, 0.005), subdivisions=2,
                            rotation=_rot(L.F + Vector((sx * 0.5, 0, 0)), L.U)), (0.01, 0.008, 0.008))
        pts = []
        for t, u in ((0.40, -0.13), (0.55, -0.15), (0.72, -0.155), (0.88, -0.145), (0.99, -0.12)):
            o = Vector(L.h(t, 0, u))
            q_, _nn = surf.hit(o, Vector((sx, 0, 0)) - L.U * 0.15)
            pts.append(tuple(q_ + (q_ - o).normalized() * 0.0008))
        mb.add(nh.tube(pts, [0.0, 0.0025, 0.003, 0.003, 0.002], sides=5), (0.05, 0.035, 0.025))


def face_paint(co, n, c, s):
    """Pale ring round the eye, pale cheeks and lips below the dark-topped muzzle (zoo photos, Gould)."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    HL = s.head_len
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    if t < -0.1 or t > 1.2 or abs(u) > 0.4:
        return c
    pale = (0.80, 0.72, 0.58)
    e = math.hypot((t - EYE_T) / 0.12, (u - 0.06) / 0.09)
    c = nh.lerp(c, pale, 0.85 * max(0.0, 1.0 - e) * nh.smoothstep(0.1, 0.16, abs(d.x) / HL))
    lips = nh.smoothstep(-0.02, -0.09, u) * nh.smoothstep(0.3, 0.5, t)
    c = nh.lerp(c, pale, 0.7 * lips)
    bridge = nh.smoothstep(0.08, 0.14, u) * nh.smoothstep(0.5, 0.7, t)
    return nh.lerp(c, s.dark, 0.5 * bridge)


def all_details(mb, L, surf):
    head_details(mb, L, surf)


REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="ThylacinusCynocephalusRest" if REST else "ThylacinusCynocephalus",
    rest=REST,
    leg_f=0.38, leg_h=0.40, length=0.78, girth=(0.13, 0.17), belly=0.85,
    leg_r=(0.045, 0.055), leg_taper=0.6, foot="paw", stride=0.13,
    neck_len=0.20, neck_angle=22, neck_r=(0.12, 0.11),
    # b18: the builder's head shrunk inside the lofted head (head_extra); the eye ray from inside lands on
    # the loft at EYE_T, ~0.07 head units above the axis
    head_len=0.28, head_r=(0.06, 0.06), snout_r=(0.02, 0.02), head_pitch=10, cranium=1.0, jaw=0.0,
    eye_t=EYE_T, eye_u=0.07 * 0.28 / 0.06, eye_r=0.012,
    ears="none",
    tail_len=0.55, tail_r=0.065, tail_droop=0.3,   # stiff, thick-based, held straight back and down (b18: 0.5 hooked)
    # sandy grey-brown (linear values), creamy belly
    coat=(0.54, 0.42, 0.26), dark=(0.40, 0.30, 0.18), pale=(0.74, 0.66, 0.50),
    # 15-20 narrow dark-brown bands from mid-back over the rump onto the tail base
    pattern=q.combine(stripes((0.06, 0.04, 0.022), n_bands=14), face_paint),
    extra=head_extra, extra_details=all_details,
    shag=0.004, voxel=0.014, max_tris=4300,   # b18: was the default 11000 (30k tris fused)
)

if __name__ == "__main__":
    q.main(SPEC)

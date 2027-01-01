"""
Procedural Deinogalerix koenigswaldi (Late Miocene of the Gargano island,
Italy) for map colonies: a giant island gymnure, or "moonrat", a hairy
relative of hedgehogs that grew to about the size of a cat.

A low, long-bodied insectivore with a long, conical snout, a big head, short
legs and a long, naked, rat-like tail; coarse fur (no spines). Dark brown fur
with a paler face, pinkish tail. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

--rest: the lying-down pose (DeinogalerixKoenigswaldiRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own trunk/head (extra=_head) is placed through nh_neo_quad's own Layout, so it
settles down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/deinogalerix_koenigswaldi.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/DeinogalerixKoenigswaldi.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

import math  # noqa: E402

import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

# Proportions (dossier tools/dossiers/animals/deinogalerix_koenigswaldi.md): head-and-body ~60 cm with a
# 21 cm skull (head ~1/3 of head-body), deep wedge-shaped skull tapering to a conical snout (not a tube),
# short neck, compact trunk, fairly long semi-erect limbs (Naturalis mount), plantigrade feet, a long
# tapering naked tail ~0.55 head-body. Pale grizzled face, darker brown body, pink nose, ears and tail.

FACE = (0.70, 0.62, 0.50)
NOSE = (0.78, 0.52, 0.50)
MASK = (0.24, 0.19, 0.15)    # darker eye band (moonrat-like; inferred)
EAR = (0.42, 0.33, 0.30)     # naked dusky ear skin
LIP = (0.30, 0.22, 0.19)

# Head profile in head-axis units (fraction of head_len): t along the axis (0 = behind the occiput,
# 1 = nose tip), with the dorsal and ventral line (u) and the half-width (s) at each t. Measured on the
# Wikimedia moonrat mount (side) and iNat front photos, scaled to the Deinogalerix skull (deep, robust
# braincase, long straight-topped rostrum, no stop; lower jaw ends ~0.12 behind the overhanging nose).
HEAD_ROWS = (
    # t     top    bottom  half-width
    (0.00, 0.17, -0.18, 0.17),
    (0.08, 0.235, -0.235, 0.225),
    (0.22, 0.255, -0.245, 0.240),
    (0.36, 0.215, -0.200, 0.228),
    (0.43, 0.193, -0.165, 0.212),
    (0.50, 0.170, -0.128, 0.185),
    (0.57, 0.150, -0.110, 0.145),
    (0.64, 0.130, -0.094, 0.112),
    (0.78, 0.094, -0.068, 0.078),
    (0.88, 0.070, -0.052, 0.058),
    (0.96, 0.050, -0.040, 0.044),
    (1.01, 0.030, -0.026, 0.030),
)
# the slender lower jaw, below the mouth line, ending at the chin well behind the overhanging nose
JAW_ROWS = (
    (0.34, -0.120, -0.180, 0.120),
    (0.44, -0.108, -0.180, 0.118),
    (0.56, -0.090, -0.155, 0.092),
    (0.70, -0.072, -0.126, 0.064),
    (0.82, -0.058, -0.100, 0.044),
    (0.89, -0.052, -0.084, 0.030),
)


def _mouth_u(t):
    """The mouth line (u) along the side of the snout: from the corner of the mouth under the eye to just
    behind the nose, where the upper lip overhangs the short lower jaw."""
    k = nh.smoothstep(0.40, 0.97, t)
    return -0.115 * (1 - k) - 0.030 * k


# the dark band runs from just in front of the eye back towards the ear (t, u in head units)
EYE_BAND = ((0.56, 0.095), (0.16, 0.135))


def _seg_dist(p, seg):
    (ax, ay), (bx, by) = seg
    dx, dy = bx - ax, by - ay
    k = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - k * dx, p[1] - ay - k * dy)


def _face(co, n, c, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    HL = s.head_len
    t = d.dot(L.F) / HL
    u = d.dot(L.U) / HL
    sd = d.x / HL
    off = (d - L.F * d.dot(L.F)).length
    if t > -0.05 and off < s.head_r[1] * 1.9:
        c = nh.lerp(c, FACE, 0.75 * nh.smoothstep(-0.05, 0.35, t))
        # dark band through the eye towards the ear, like the moonrat's mask (pattern inferred)
        if abs(sd) > 0.08 and 0.10 < t < 0.62:
            c = nh.lerp(c, MASK, 0.8 * (1 - nh.smoothstep(0.035, 0.075, _seg_dist((t, u), EYE_BAND))))
        # lips: a dark line along the mouth
        if 0.38 < t < 0.98:
            m = abs(u - _mouth_u(t))
            c = nh.lerp(c, LIP, 0.6 * (1 - nh.smoothstep(0.015, 0.035, m)) * nh.smoothstep(0.38, 0.46, t))
        # naked pink rhinarium with dark nostrils at the front
        c = nh.lerp(c, NOSE, 0.95 * nh.smoothstep(0.93, 0.975, t))
        if t > 0.99 and abs(abs(sd) - 0.014) < 0.010 and abs(u + 0.002) < 0.014:
            c = nh.lerp(c, (0.18, 0.10, 0.10), 0.9)
    return c


def _loft(L, rows, sides=22, pinch=0.30):
    """A closed head shell through (t, top, bottom, half-width) rows: egg-shaped sections, full above,
    narrowing below to the lower jaw (pinch), so the head reads as a deep cone, not a tube."""
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in rows:
        mid, hh = (top + bot) * 0.5, (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            x = ca * w * (1 - pinch * max(0.0, -sa) ** 1.5)
            ring.append(bm.verts.new(Vector(L.h(t, x, mid + sa * hh))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _body_loft(rows, sides=26):
    """Closed tube along y through elliptical rings (y, centre z, half width, half depth)."""
    bm = bmesh.new()
    loops = []
    for y, z, w, d in rows:
        loops.append([bm.verts.new((math.cos(k / sides * math.tau) * w, y, z + math.sin(k / sides * math.tau) * d))
                      for k in range(sides)])
    for a, c in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _trunk(b, L):
    """One rounded, slightly arched trunk (oval in section, deepest at the belly, the rump rounded) over
    the builder's torso parts, which read as a slab with a pinched waist from above."""
    s = L.s
    gy, gz = s.girth
    prof = [(-0.25, 0.80, 0.85, 0.02), (0.0, 1.02, 1.02, 0.0), (0.3, 1.14, 1.10, -0.05), (0.6, 1.16, 1.10, -0.04),
            (0.9, 1.12, 1.04, 0.02), (1.15, 0.90, 0.88, 0.04)]
    pts = [Vector(r) for r in prof]
    rows = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(4):
            t = k / 4
            r = 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            y = L.ys + (L.yh - L.ys) * r[0]
            rows.append((y, L.axis_z(y) + gz * r[3], gy * r[1], gz * r[2]))
    y1 = L.yh + (L.yh - L.ys) * 0.15
    rows.append((y1, L.axis_z(y1) + gz * 0.04, gy * 0.9, gz * 0.88))
    (ya, za, wa, da), (yb, zb, wb, db) = rows[0], rows[-1]
    rows = [(ya - wa * 0.45, za, wa * 0.4, da * 0.4), (ya - wa * 0.25, za, wa * 0.8, da * 0.8)] + rows + \
           [(yb + wb * 0.3, zb, wb * 0.8, db * 0.8), (yb + wb * 0.55, zb, wb * 0.4, db * 0.4)]
    b.add(_body_loft(rows), s.coat)


def _head(b, L):
    """The whole head as one lofted shell over the builder's cranium/snout, plus the overhanging upper lip,
    a rounded nose pad and small, low-set, rounded naked ears at the back of the cheeks."""
    s = L.s
    HL = s.head_len
    _trunk(b, L)
    b.add(_loft(L, HEAD_ROWS, pinch=0.18), s.coat)
    # lower jaw: its own narrower shell, so a crease (the mouth line) runs under the overhanging upper lip
    b.add(_loft(L, JAW_ROWS, sides=18, pinch=0.15), s.coat)
    # nose pad: slightly bulbous, tipped down over the lower jaw
    b.add(nh.ellipsoid(L.h(0.995, 0, 0.002), (HL * 0.042, HL * 0.040, HL * 0.040), subdivisions=3), NOSE)
    # ears: small rounded naked discs, set low on the side of the head behind the eye, facing forward-out
    e = s.ear_size
    for sx in (-1, 1):
        base = Vector(L.h(0.12, sx * 0.20, 0.110))
        out = Vector((sx * 0.55, -0.72, 0.22)).normalized()
        up = Vector((sx * 0.25, 0.25, 1.0))
        up = (up - out * up.dot(out)).normalized()
        side = up.cross(out).normalized()
        rot = Matrix((side, up, out)).transposed()
        b.add(nh.ellipsoid(tuple(base + Vector((sx * e * 0.30, e * 0.12, e * 0.38))), (e * 0.46, e * 0.52, e * 0.13),
                           subdivisions=3, rotation=rot), EAR)
    # one smooth taper from chest through the short neck into the head (no step at the withers)
    gy, gz = s.girth
    mid = L.neck0.lerp(L.head0, 0.3)
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.02, -gz * 0.15))), (gy * 0.85, s.neck_len + gy * 0.6, gz * 0.78),
                       subdivisions=3), s.coat)
    # throat: fills the step between the neck and the back of the lower jaw
    b.add(nh.ellipsoid(L.h(0.12, 0, -0.10), (HL * 0.20, HL * 0.22, HL * 0.17), subdivisions=3), s.coat)


def _eyes(mb, L, surf):
    """Moonrat eyes are small and black: cover the builder's brown iris with a black glossy cap and a
    catchlight (same placement as nh_neo_quad.details)."""
    s = L.s
    HL = s.head_len
    for sx in (-1, 1):
        o = Vector(L.h(s.eye_t, 0, s.head_r[1] / HL * s.eye_u))
        p, n = surf.hit(o, (sx, 0, 0.0))
        r = s.eye_r
        mb.add(nh.ellipsoid(tuple(p - n * r * 0.30), (r * 0.80,) * 3, subdivisions=3), (0.02, 0.015, 0.012))
        up = Vector((0, 0, 1))
        mb.add(nh.ellipsoid(tuple(p + n * r * 0.42 + up * r * 0.30 - L.F * r * 0.15), (r * 0.16,) * 3,
                            subdivisions=1), (0.92, 0.92, 0.90))


def _shag_mask(co, s):
    """Shag only on the furred body: none on the snout and nose, the naked tail or the feet."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    snout = nh.smoothstep(0.30, 0.55, t)
    tail = nh.smoothstep(L.yh + s.girth[0] * 0.6, L.yh + s.girth[0] * 1.2, co[1])
    feet = 1.0 - nh.smoothstep(0.02, 0.06, co[2])
    return max(0.0, (1.0 - snout) * (1.0 - tail) * (1.0 - feet))


def _whiskers(mb, L):
    """Long, fine pale whiskers fanning back from the sides of the snout (a gymnure's mark)."""
    HL = L.s.head_len
    for sx in (-1, 1):
        for i, (t, u, ang, ln) in enumerate(((0.86, -0.01, 0.25, 0.55), (0.82, -0.03, 0.05, 0.62),
                                             (0.80, 0.01, 0.45, 0.50), (0.77, -0.05, -0.15, 0.48),
                                             (0.74, 0.00, 0.30, 0.42))):
            root = Vector(L.h(t, sx * 0.06, u))
            d = (Vector((sx * 0.9, 0, 0)) + L.F * -0.55 + L.U * ang).normalized()
            pts = [root, root + d * HL * ln * 0.5 + L.U * HL * 0.01, root + d * HL * ln - L.U * HL * 0.04 * ln]
            mb.add(nh.tube([tuple(p) for p in pts], [0.0016, 0.0011, 0.0004], sides=4), (0.80, 0.78, 0.72))


def _details(mb, L, surf):
    _eyes(mb, L, surf)
    _whiskers(mb, L)


PATTERN = q.combine(q.pink_tail((0.70, 0.55, 0.50)), _face)

SPEC = q.Spec(
    name="DeinogalerixKoenigswaldiRest" if REST else "DeinogalerixKoenigswaldi",
    rest=REST,
    leg_f=0.165, leg_h=0.22, length=0.40, girth=(0.12, 0.14), belly=1.0,
    leg_r=(0.040, 0.046), leg_taper=0.66, foot="plantigrade", stride=0.07,
    neck_len=0.07, neck_angle=4, neck_r=(0.105, 0.095),
    head_len=0.40, head_r=(0.085, 0.095), snout_r=(0.016, 0.017), head_pitch=10,
    cranium=1.0, jaw=0.0, eye_t=0.44, eye_u=0.45, eye_r=0.012,
    ears="none", ear_size=0.052,
    tail_len=0.62, tail_r=0.034, tail_droop=0.35,
    coat=(0.34, 0.27, 0.20), dark=(0.20, 0.15, 0.11), pale=(0.62, 0.54, 0.43),
    pattern=PATTERN,
    # coarse, shaggy moonrat coat (iNat Echinosorex photos), smooth on the snout, feet and naked tail
    shag=0.011, shag_mask=_shag_mask,
    extra=_head, extra_details=_details, voxel=0.007, max_tris=6200,
)

if __name__ == "__main__":
    q.main(SPEC)

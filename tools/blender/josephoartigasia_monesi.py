"""
Procedural Josephoartigasia monesi (Pliocene to earliest Pleistocene of Uruguay)
for map colonies: the largest rodent ever found, about 3 m long and perhaps
480-1,000 kg, a giant relative of the living pacarana.

A bull-sized rodent built like a giant pacarana / capybara (dossier:
tools/dossiers/animals/josephoartigasia_monesi.md): an egg-shaped barrel whose
back arches up to its highest over the loins, plantigrade clawed feet, a short
thick neck carrying the head low, a long, deep, blunt head (deepest at the
masseter, nostrils high on a rounded muzzle, small eyes high on the side, small
round ears), only the tips of the orange chisel incisors showing below the lip,
and a medium furry tail. Dark brown coat with pacarana-like rows of pale dashes
(inferred). Built with nh_neo_quad.py plus rodent_extra() for the head and loins.
Faces -Y, pivot on the ground.

--rest: the lying-down pose (JosephoartigasiaMonesiRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own head/loins (extra=rodent_extra, q.neck_head=rodent_neck_head) are placed through
nh_neo_quad's own Layout, so they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/josephoartigasia_monesi.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/JosephoartigasiaMonesi.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

PALE = (0.80, 0.74, 0.62)


def pacarana_spots(co, n, c, s):
    """Pacarana-style rows of small pale spots and short dashes along the back and upper flanks
    (inferred from the living relative Dinomys branickii and the Tamura restoration): four rows a
    side, fading toward the belly, the shoulders and the head."""
    L = q.Layout(s)
    if co.y < L.ys - 0.08 or co.y > L.yh + 0.25:
        return c
    zc = L.axis_z(co.y)
    phi = math.atan2(co.z - zc, abs(co.x) + 1e-4)   # 0 = mid-flank, pi/2 = spine
    gz = s.girth[1]
    k = 0.0
    for row, a0 in enumerate((1.30, 0.92, 0.55, 0.18)):
        step = 0.10 + 0.01 * row
        off = 0.5 * step * (row % 2) + (0.02 if co.x > 0 else 0.0)
        cell = round((co.y - off) / step)
        jit = 0.25 * step * math.sin(cell * 12.9898 + row * 4.1)
        dy = (co.y - off - cell * step - jit) / (0.036 + 0.018 * (cell % 2))   # round spots, a few short dashes
        dv = (phi - a0) * gz * 1.4 / 0.032
        k = max(k, 1.0 - nh.smoothstep(0.35, 1.0, math.sqrt(dy * dy + dv * dv)))
    fade = nh.smoothstep(L.ys - 0.08, L.ys + 0.12, co.y) * (1 - nh.smoothstep(L.yh + 0.10, L.yh + 0.25, co.y))
    return nh.lerp(c, PALE, 0.7 * k * fade)


# ---------------------------------------------------------------- head (face rework)
# Side profile of the head along its axis (t = 0 occiput .. 1 nose tip), in head lengths: top and bottom of the
# outline above / below the axis and the half-width. From Lecuona's head restoration (Blanco et al. 2015) and the
# pacarana: a nearly straight, gently falling dorsal line; deepest at the jaw angle / masseter (t ~0.3), the lower
# jaw line rising forward to a short chin set back under an overhanging, blunt, rounded nose; widest at the cheeks,
# the muzzle a rounded box about 0.6 of the cheek width.
HEAD_ROWS = (   # t, top, bottom, half-width
    (-0.04, 0.20, -0.18, 0.24),
    (0.04, 0.27, -0.25, 0.31),
    (0.15, 0.30, -0.33, 0.35),
    (0.30, 0.295, -0.39, 0.37),
    (0.44, 0.28, -0.35, 0.34),
    (0.58, 0.262, -0.28, 0.29),
    (0.72, 0.240, -0.22, 0.245),
    (0.84, 0.225, -0.195, 0.205),
    (0.92, 0.210, -0.165, 0.182),
    (0.965, 0.190, -0.130, 0.160),
    (0.993, 0.145, -0.085, 0.120),
    (1.010, 0.070, -0.015, 0.060),
)
EYE_T = 0.50


def _head_frame(L):
    return L.hb, L.F, L.U, Vector((1, 0, 0))


def head_loft(L, sides=28, power=2.3):
    """The head as one lofted shell of superellipse rings (rounded, not boxy: power 2.6)."""
    import bmesh
    HL = L.s.head_len
    o, F, U, X = _head_frame(L)
    bm = bmesh.new()
    rings = []
    e = 2.0 / power
    for t, top, bot, w in HEAD_ROWS:
        c = o + F * (t * HL)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(ca) ** e, ca)
            u = (top if sa > 0 else -bot) * math.copysign(abs(sa) ** e, sa)
            ring.append(bm.verts.new(c + X * (x * HL) + U * (u * HL)))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def head_local(L, co):
    """(t, x, u) of a point in head lengths along the head axis."""
    o, F, U, X = _head_frame(L)
    HL = L.s.head_len
    r = Vector(co) - o
    return r.dot(F) / HL, r.x / HL, r.dot(U) / HL


def rodent_neck_head(b, L):
    """Replaces nh_neo_quad.neck_head for this species only: the builder's neck, then a lofted giant-
    pacarana head with a brow over the eye, a soft masseter bulge, a short chin and cupped round ears."""
    s = L.s
    c = s.coat
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    b.add(head_loft(L), c)
    o, F, U, X = _head_frame(L)
    rot = Matrix((X, F, U)).transposed()   # local x: side, y: along the head, z: up the head
    for sx in (-1, 1):
        # masseter: a broad soft swelling low on the cheek behind the mouth, below and behind the eye
        b.add(nh.ellipsoid(L.h(0.34, sx * 0.24, -0.16), (0.12 * HL, 0.22 * HL, 0.16 * HL), rotation=rot), c)
        # brow: a low ridge over and just in front of the eye (the orbit rim of the skull)
        b.add(nh.ellipsoid(L.h(EYE_T + 0.01, sx * 0.215, 0.185), (0.055 * HL, 0.09 * HL, 0.035 * HL), rotation=rot), c)
        # ears: small, round, cupped, set high at the back of the head, opening forward and out
        e = s.ear_size
        base = Vector(L.h(0.10, sx * 0.25, 0.27))
        er = Matrix.Rotation(math.radians(-sx * 35), 3, "Z") @ Matrix.Rotation(math.radians(-15), 3, "X")
        b.add(nh.ellipsoid(tuple(base + Vector((sx * e * 0.25, e * 0.1, e * 0.55))), (e * 0.62, e * 0.34, e * 0.72),
                           rotation=er), c)


def rodent_extra(b, L):
    """Rodent neck and loins: a thick low neck, withers filled, and a rounded rump so the back rises to its
    highest over the hips (the head itself is rodent_neck_head)."""
    s = L.s
    c = s.coat
    gy, gz = s.girth
    # a thick neck that does not rise above the back: the bulk sits low, as throat and dewlap
    m = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid((0, m.y, m.z - 0.03), (gy * 0.80, s.neck_len * 0.9, gz * 0.68)), c)
    # withers: fill the dip between the shoulders and the neck so the back line runs smoothly down into the head
    b.add(nh.ellipsoid((0, L.ys - gy * 0.05, L.zf + gz * 0.22), (gy * 0.88, s.length * 0.30, gz * 0.72)), c)
    # loins and rump: one long arch peaking just in front of the hips, sloping down to the tail
    b.add(nh.ellipsoid((0, L.yh - s.length * 0.30, L.zh + gz * 0.34), (gy * 0.94, s.length * 0.62, gz * 0.86)), c)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.25, L.zh + gz * 0.05), (gy * 0.88, gy * 0.75, gz * 0.95)), c)  # rounded haunch
    b.add(nh.ellipsoid((0, 0.05, L.axis_z(0.05) - gz * 0.10), (gy * 1.08, s.length * 0.42, gz * 0.95)), c)  # barrel


NOSE = (0.13, 0.10, 0.09)


def coat_and_face(co, n, c, s):
    """Pacarana spots on the body; on the head a bare dark nose pad with a cleft down to the mouth, a dark
    mouth line, a slightly darker inner ear and a paler, greyer muzzle and cheek (pacarana photos)."""
    c = pacarana_spots(co, n, c, s)
    L = q.Layout(s)
    t, x, u = head_local(L, co)
    if t < -0.1:
        return c
    ax = abs(x)
    # paler, greyer muzzle and lower cheeks
    c = nh.lerp(c, (0.47, 0.40, 0.33), 0.45 * nh.smoothstep(0.55, 0.85, t) * (1 - nh.smoothstep(0.10, 0.22, u)))
    # nose pad: the front of the nose, round the nostrils
    pad = nh.smoothstep(0.975, 0.995, t) * (1 - nh.smoothstep(0.05, 0.075, ax)) * nh.smoothstep(-0.03, 0.0, u) \
        * (1 - nh.smoothstep(0.08, 0.11, u))
    c = nh.lerp(c, NOSE, 0.6 * pad)
    # cleft of the upper lip, from the pad down to the mouth
    cleft = nh.smoothstep(0.94, 0.97, t) * (1 - nh.smoothstep(0.008, 0.02, ax)) * (1 - nh.smoothstep(-0.03, -0.01, u)) \
        * nh.smoothstep(-0.12, -0.10, u)
    c = nh.lerp(c, NOSE, 0.85 * cleft)
    # mouth line: under the overhanging upper lip, running back to the mouth corner at t ~0.80
    if 0.78 < t < 1.0:
        k = (t - 0.80) / 0.17
        u_line = -0.135 + 0.04 * max(0.0, min(1.0, k)) ** 2 - 0.02 * (1 - max(0.0, min(1.0, k)))
        d = abs(u - u_line)
        line = (1 - nh.smoothstep(0.014, 0.03, d)) * nh.smoothstep(0.79, 0.83, t) * nh.smoothstep(0.03, 0.06, ax + 0.06 * (t > 0.95))
        c = nh.lerp(c, NOSE, 0.8 * line)
    return c


def nostrils(mb, L, surf):
    """Comma-shaped nostrils high on the front of the nose, slanting down and inward to the cleft."""
    HL = L.s.head_len
    o, F, U, X = _head_frame(L)
    for sx in (-1, 1):
        p, n = surf.hit(L.h(0.80, sx * 0.045, 0.055), L.F)
        side = X * sx
        d = (U * 1.0 - side * 0.6).normalized()        # long axis: up and out
        w = n.cross(d).normalized()
        rot = Matrix((w, d, n)).transposed()
        mb.add(nh.ellipsoid(tuple(p - n * 0.003), (0.007, 0.016, 0.005), rotation=rot), (0.03, 0.025, 0.02))


SPEC = q.Spec(
    name="JosephoartigasiaMonesiRest" if REST else "JosephoartigasiaMonesi",
    rest=REST,
    leg_f=0.29, leg_h=0.37, length=0.90, girth=(0.34, 0.34), belly=1.05,
    hump=0.0, hump_y=0.22,
    leg_r=(0.068, 0.082), leg_taper=0.72, foot="plantigrade", foot_r=1.1, stride=0.09,
    neck_len=0.20, neck_angle=-36, neck_r=(0.19, 0.18),
    head_len=0.52, head_r=(0.175, 0.18), snout_r=(0.135, 0.14), head_pitch=14, jaw=1.25, cranium=1.0,
    eye_t=EYE_T, eye_u=0.44, eye_r=0.019,
    ears="round", ear_size=0.065,
    tail_len=0.42, tail_r=0.062, tail_droop=0.45,
    tusks=[dict(t=0.945, s=sx * 0.030, u=-0.105, dir=(0, -0.22, -1), len=0.036, r=0.016, tip=0.013, bend=(0, 0.15, 0),
                flat=0.55, color=(0.82, 0.42, 0.12), tip_color=(0.90, 0.58, 0.24)) for sx in (-1, 1)],
    coat=(0.36, 0.27, 0.19), dark=(0.20, 0.15, 0.11), pale=(0.58, 0.49, 0.38), skin=(0.17, 0.13, 0.10),
    countershade=0.5, pattern=coat_and_face, shag=0.0015, voxel=0.02, max_tris=7200,
    extra=rodent_extra, extra_details=nostrils,
)

q.neck_head = rodent_neck_head   # this species' own head (only while this script runs)

if __name__ == "__main__":
    q.main(SPEC)

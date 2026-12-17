"""
Procedural Desmostylus hesperus (Early to Late Miocene of the North Pacific
coasts) for map colonies: a desmostylian, an extinct order of amphibious
marine mammals.

A hippo-sized, barrel-bodied quadruped (Keton adult ~2.75 m long, ~1.05 m
high, ~1.3 t) with short, massive limbs held semi-sprawled (elbows and knees
turned out), broad four-toed hands and feet, a short neck, a long, deep head
ending in a broad, fleshy, squared muzzle with procumbent tusks in both jaws
(upper canines/incisors and lower incisors), and a short tail. Its columnar
"bundle-of-pillars" molars give the genus its name. Dark grey-brown skin.

Built with nh_neo_quad.py; the semi-sprawled legs and the broad muzzle are
species-specific parts defined here (the builder's own legs are straight
pillars under the body). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/desmostylus_hesperus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DesmostylusHesperus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def _leg_front(b, L, x, stride):
    """Semi-sprawled foreleg: heavy upper arm angled out to an elbow beside the ribs, stout
    forearm down to a broad, flat, four-toed hand set a little outside the shoulder."""
    s = L.s
    sx = 1 if x > 0 else -1
    gy, gz = s.girth
    r = s.leg_r[0]
    col = q.colour_of(s, q.COAT)
    ys, zt = L.ys, s.leg_f
    sh = Vector((sx * gy * 0.62, ys + 0.02, zt + gz * 0.45))
    elbow = Vector((sx * gy * 0.98, ys + r * 0.9, zt * 0.8))
    wrist = Vector((sx * gy * 0.9, ys + stride * 0.6 - r * 0.2, r * 0.75))
    b.add(nh.ellipsoid(tuple(sh.lerp(elbow, 0.45)), (r * 1.45, r * 1.7, (sh - elbow).length * 0.65)), col)
    b.add(nh.tube([tuple(sh), tuple(elbow), tuple(wrist)], [r * 1.35, r * 1.1, r * 0.82], sides=14), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(wrist, 0.35)), (r * 1.05, r * 1.1, (elbow - wrist).length * 0.45)), col)
    _hand(b, s, wrist, r * 0.85, sx, front=True)


def _leg_hind(b, L, x, stride):
    """Hind leg: big thigh, knee turned out, short shank to a broad plantigrade foot."""
    s = L.s
    sx = 1 if x > 0 else -1
    gy, gz = s.girth
    r = s.leg_r[1]
    col = q.colour_of(s, q.COAT)
    yh, zt = L.yh, s.leg_h
    hip = Vector((sx * gy * 0.6, yh - 0.02, zt + gz * 0.4))
    knee = Vector((sx * gy * 0.92, yh - r * 1.2, zt * 0.62))
    ankle = Vector((sx * gy * 0.82, yh + stride * 0.6 + r * 0.3, r * 0.8))
    b.add(nh.ellipsoid(tuple(hip.lerp(knee, 0.4) + Vector((0, r * 0.3, 0))), (r * 1.5, r * 1.9, (hip - knee).length * 0.75)),
          col)
    b.add(nh.tube([tuple(hip), tuple(knee), tuple(ankle)], [r * 1.35, r * 1.05, r * 0.8], sides=14), col)
    b.add(nh.ellipsoid(tuple(knee.lerp(ankle, 0.35)), (r * 1.0, r * 1.1, (knee - ankle).length * 0.45)), col)
    _hand(b, s, ankle, r * 0.85, sx, front=False)


def _hand(b, s, wrist, r, sx, front):
    """Broad, flat hand/foot pointing forward and a little out, four short toes with blunt nails."""
    col = q.colour_of(s, q.LEG)
    fr = r * s.foot_r
    c = wrist + Vector((sx * fr * 0.15, -fr * 0.75, -wrist.z + fr * 0.38))
    b.add(nh.tube([tuple(wrist), tuple(c + Vector((0, 0, fr * 0.1)))], [r, fr * 0.8], sides=12), col)
    b.add(nh.ellipsoid(tuple(c), (fr * 1.05, fr * 1.15, fr * 0.42)), col)
    for a in (-0.55, -0.18, 0.18, 0.55):
        ax = a + sx * 0.12
        toe = c + Vector((ax * fr * 1.6, -fr * 1.0, -fr * 0.12))
        b.add(nh.ellipsoid(tuple(toe), (fr * 0.3, fr * 0.42, fr * 0.24)), col)
        tip = toe + Vector((ax * fr * 0.15, -fr * 0.35, -fr * 0.05))
        s._claws.append((tip, Vector((ax * 0.4, -1, -0.35)).normalized(), fr * 0.32))


def _loft(L, rows, sides=20):
    """A closed tube along the head axis through rows of (t, u, half-width, top, bottom) in metres
    (t along the head, u up from the axis): an egg-shaped cross-section per row (flatter top or
    deeper bottom), so the skull is not a round tube."""
    HL = L.s.head_len
    bm = bmesh.new()
    rings = []
    for t, u, w, ht, hb in rows:
        c = Vector(L.h(t, 0, u / HL))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa = math.sin(a)
            hgt = ht if sa > 0 else hb
            # superellipse-ish: a little fuller than an ellipse at the shoulders of the section
            ca = math.cos(a)
            x = math.copysign(abs(ca) ** 0.85, ca) * w
            z = math.copysign(abs(sa) ** 0.9, sa) * hgt
            ring.append(bm.verts.new(c + Vector((x, 0, 0)) + L.U * z))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _neck_head(b, L):
    """Neck and the long, deep desmostylian head (skull: Desmostylus mounts in NMNS Tokyo and
    the ROM; flesh after N. Tamura 2021): a low, flat-topped cranium with very wide, deep
    zygomatic arches; small eyes set high under a brow ridge; a long rostrum, narrowest at
    two-thirds of its length and flaring again into a broad, blunt, fleshy muzzle with the
    nostrils on top near the tip; heavy upper-lip pads hanging over a deep, spoon-shaped lower
    jaw; a long mouth line rising slightly to the back; tusks in both jaws."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    sk = q.colour_of(s, q.SKIN)
    HL = s.head_len

    def P(t, x=0.0, u=0.0):
        return L.h(t, x / HL, u / HL)

    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=16,
                  scale_xy=(0.85, 1.0)), c)
    # whole head, jaws closed, as one loft (t, u, half-width, top, bottom): cranium, rostrum and
    # muzzle above, the deep mandible below; the mouth line is painted (_gape)
    b.add(_loft(L, [
        (-0.02, 0.01, 0.12, 0.12, 0.13),
        (0.10, 0.02, 0.15, 0.145, 0.19),
        (0.24, 0.015, 0.155, 0.14, 0.205),
        (0.38, 0.0, 0.13, 0.12, 0.19),
        (0.54, -0.012, 0.108, 0.10, 0.172),
        (0.68, -0.022, 0.10, 0.092, 0.162),
        (0.80, -0.026, 0.112, 0.098, 0.157),
        (0.90, -0.03, 0.118, 0.095, 0.14),
        (0.98, -0.036, 0.10, 0.078, 0.115),
        (1.03, -0.04, 0.055, 0.04, 0.06),
    ], sides=24), c)
    # zygomatic arches: the skull is widest here, behind and below the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(0.25, sx * 0.128, -0.05), (0.05, HL * 0.19, 0.08)), c)
        # brow ridge over the small eye
        b.add(nh.ellipsoid(P(0.33, sx * 0.095, 0.095), (0.045, HL * 0.09, 0.028)), c)
        # heavy upper-lip pads hanging over the jaw at the muzzle
        b.add(nh.ellipsoid(P(0.86, sx * 0.068, -0.07), (0.06, HL * 0.15, 0.052)), sk)
        # cheek / masseter over the back of the jaw
        b.add(nh.ellipsoid(P(0.19, sx * 0.105, -0.085), (0.055, HL * 0.14, 0.072)), c)
        # small rounded ears high behind the eyes
        e = s.ear_size
        base = Vector(P(0.05, sx * 0.105, 0.115))
        b.add(nh.ellipsoid(tuple(base + Vector((sx * e * 0.25, e * 0.15, e * 0.35))), (e * 0.42, e * 0.22, e * 0.5)), c)
    # upper-lip edge: a soft rounded ridge along the mouth line that overhangs the lower jaw and
    # curves down round the muzzle (casts the shadow line of the closed mouth)
    for sx in (-1, 1):
        pts, rr = [], []
        for t, x, r in ((0.30, 0.125, 0.008), (0.42, 0.122, 0.016), (0.56, 0.108, 0.02), (0.70, 0.102, 0.022),
                        (0.82, 0.112, 0.024), (0.92, 0.105, 0.022), (0.99, 0.068, 0.018)):
            gu = -0.087 - 0.012 * t - 0.03 * nh.smoothstep(0.7, 0.95, t) + 0.012
            pts.append(P(t, sx * x, gu))
            rr.append(r)
        b.add(nh.tube(pts, rr, sides=10), sk)
    # throat: fills between the back of the jaw and the neck
    b.add(nh.ellipsoid(P(0.02, 0, -0.13), (0.11, HL * 0.14, 0.085)), c)
    # nostril pad on top of the muzzle tip
    b.add(nh.ellipsoid(P(0.93, 0, 0.035), (0.075, HL * 0.07, 0.04)), sk)


def _barrel(b, L):
    """Barrel: the trunk is widest at mid-belly and narrows to the chest and rump (egg-shaped
    from above)."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, s.length * 0.05, L.axis_z(0) - gz * 0.05), (0.40, s.length * 0.40, gz * 1.02),
                       subdivisions=3), c)


def _face_details(mb, L, surf):
    """Nostril slits on top of the muzzle tip."""
    s = L.s
    HL = s.head_len
    dark = tuple(x * 0.35 for x in q.colour_of(s, q.SKIN))
    for sx in (-1, 1):
        o = Vector(L.h(0.92, sx * 0.04 / HL, 0.0))
        p, n = surf.hit(o, tuple(L.U))
        mb.add(nh.ellipsoid(tuple(p - n * 0.006), (0.011, 0.022, 0.009), subdivisions=2), dark)
    # mouth line: a thin dark crease laid on the skin along the gape, under the lip edge
    for sx in (-1, 1):
        pts = []
        for i in range(15):
            t = 0.28 + 0.70 * i / 14
            gu = -0.087 - 0.012 * t - 0.03 * nh.smoothstep(0.7, 0.95, t) - 0.012
            w = 0.25 if t < 0.95 else 0.12
            p, n = surf.near(Vector(L.h(t, sx * w / HL, gu / HL)))
            pts.append(tuple(p - n * 0.002))
        mb.add(nh.tube(pts, [0.003] + [0.0055] * 13 + [0.004], sides=6), dark)


def _gape(co, n, c, s):
    """Darkens the skin along the mouth line (the gape between the upper-lip pads and the lower
    jaw), and pales the muzzle a little."""
    L = _LAYOUT[0]
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    if t < 0.05 or t > 1.08:
        return c
    u = d.dot(L.U)
    x = abs(co[0])
    gu = -0.087 - 0.012 * t - 0.03 * nh.smoothstep(0.7, 0.95, t)
    k = nh.smoothstep(0.026, 0.006, abs(u - gu)) * nh.smoothstep(0.03, 0.07, x if t < 0.95 else 0.08)
    k *= nh.smoothstep(0.30, 0.45, t) * 0.8
    c = nh.lerp(c, tuple(v * 0.35 for v in c), k)
    m = nh.smoothstep(0.72, 0.95, t) * 0.4
    return nh.lerp(c, s.skin, m)


def _muzzle(b, L):
    _barrel(b, L)


q.neck_head = _neck_head
_LAYOUT = []
q.leg_front = _leg_front
q.leg_hind = _leg_hind

SPEC = q.Spec(
    name="DesmostylusHesperus",
    leg_f=0.27, leg_h=0.29, length=1.18, girth=(0.30, 0.31), belly=1.3,
    leg_r=(0.095, 0.10), leg_taper=0.8, foot="plantigrade", foot_r=1.7, stride=0.12,
    neck_len=0.12, neck_angle=8, neck_r=(0.24, 0.19),
    head_len=0.60, head_r=(0.165, 0.165), snout_r=(0.13, 0.10), head_pitch=12, jaw=1.0,
    eye_t=0.33, eye_u=0.45, eye_r=0.016,
    ears="none", ear_size=0.045,
    lips=0.0,
    tail_len=0.16, tail_r=0.045, tail_droop=0.75,
    # upper tusks from the front of the upper jaw, down and forward; lower tusks procumbent
    tusks=[dict(t=0.95, s=sx * 0.10, u=-0.14, dir=(sx * 0.10, -1, -0.55), len=0.085, r=0.018, tip=0.007)
           for sx in (-1, 1)]
         + [dict(t=0.96, s=sx * 0.067, u=-0.20, dir=(sx * 0.08, -1, 0.12), len=0.11, r=0.017, tip=0.007)
            for sx in (-1, 1)],
    coat=(0.33, 0.30, 0.27), dark=(0.22, 0.20, 0.18), pale=(0.50, 0.46, 0.42), skin=(0.36, 0.31, 0.29),
    countershade=0.35,
    voxel=0.019, max_tris=4300,
    extra=_muzzle,
    extra_details=_face_details,
    pattern=_gape,
)

_LAYOUT.append(q.Layout(SPEC))

if __name__ == "__main__":
    q.main(SPEC)

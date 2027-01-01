"""
Procedural Tapirus indicus (Malayan tapir; living, Sumatra, Malaysia, Thailand, Myanmar) for map
colonies.

Built in metres to the dossier (tools/dossiers/animals/tapirus_indicus.md), measured on side photos
(Hellabrunn, Rotterdam, Jailloux) scaled to a 1.0 m rump height: head and body ~2.2 m; the back
rises from the low withers (0.88 m) to the highest point over the loins/rump (1.0 m) and falls in a
round arc to the tiny stub tail; a deep, wide, barrel-shaped trunk with the belly ~0.40 m up; short,
thick, straight legs; a short, very deep neck with a convex crest running into the high, narrow
sagittal ridge of the skull; a long head with deep rounded cheeks and jaw angle, small eyes about
halfway along, tall oval upright ears rimmed in white, and the short mobile proboscis (snout and
upper lip) overhanging the shorter lower lip and drooping at the tip. Front feet with three main
toes and a small fourth, hind feet with three, each on a small rounded hoof.

Colour: the black head, neck, shoulders, forelegs and hind legs, and the white-grey "saddle" from
behind the shoulders over the back, flanks, belly and rump (a slanted front border, the rear border
running from the stifle up to the tail root); white-rimmed ears.

The trunk, legs, neck/head and tail are this script's own, swapped into nh_neo_quad for this process
only (the shared builder is unchanged); eyes and export are the builder's. tapirus_polkensis.py
builds on this script (Kit). Faces -Y, pivot on the ground.

--rest: the lying-down pose (TapirusIndicusRest.fbx, species.json restModel). The trunk, neck and
head are lofted from Kit's own absolute-metre tables (TRUNK/NECK/HEAD_BASE), not read off
Spec.leg_f/leg_h, so REST needed its own lowered copy of them (Kit.trunk_rows()/neck_rows()/
head_base(), all sharing one Kit.REST_DROP, in raw pre-scale units so tapirus_polkensis.py's scaled
PolKit gets a proportional drop for free) - the same kind of hand-port as diprotodon_optatum.py /
hipparion_mediterraneum.py. The short, straight legs have no sphinx-fold of their own worth
building, so REST falls back to nh_neo_quad's generic leg_front_rest/leg_hind_rest (as
hipparion_mediterraneum.py does for its horse legs); the saddle() coat pattern's border heights
(measured standing) are compensated back by Kit.REST_DROP so the black/white boundary lands in the
same place on the body.

Usage:
  blender --background --python tools/blender/tapirus_indicus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/TapirusIndicus.fbx (--rest: ...Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

WHITE = (0.80, 0.795, 0.77)
BLACK = (0.075, 0.072, 0.072)
HOOF = (0.42, 0.38, 0.33)
EAR_BASE = None   # ear colour (None = BLACK); tapirus_polkensis.py sets its coat


def catmull(rows, n):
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


def loft(rows, sides, frame, steps=3):
    """Closed tube through rows (Catmull-Rom interpolated, `steps` rings per row span):
    frame(row, angle) -> vertex position."""
    bm = bmesh.new()
    rings = [[bm.verts.new(frame(row, k / sides * math.tau)) for k in range(sides)] for row in catmull(rows, steps)]
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


class Kit:
    """Everything shape-specific of a tapir, in metres. tapirus_polkensis.py makes a scaled /
    reshaped copy (`scale`, and overriding the tables)."""

    # trunk rows (y, z top, z bottom, half width); +y = rear. Hellabrunn side photo, 1 px = 2.1 mm
    TRUNK = [
        (0.818, 0.72, 0.60, 0.04),
        (0.800, 0.80, 0.50, 0.12),
        (0.765, 0.875, 0.455, 0.195),
        (0.700, 0.945, 0.430, 0.245),
        (0.600, 0.985, 0.418, 0.275),
        (0.440, 1.000, 0.405, 0.295),
        (0.240, 0.990, 0.395, 0.305),
        (0.040, 0.955, 0.400, 0.295),
        (-0.100, 0.915, 0.415, 0.265),
        (-0.220, 0.885, 0.440, 0.228),
        (-0.320, 0.860, 0.470, 0.188),
        (-0.390, 0.820, 0.520, 0.150),
    ]
    # neck rows (y, z top, z bottom, half width): the crest runs from the withers down to the nape
    NECK = [
        (-0.120, 0.860, 0.500, 0.180),
        (-0.250, 0.870, 0.460, 0.200),
        (-0.340, 0.855, 0.420, 0.190),
        (-0.430, 0.830, 0.390, 0.175),
        (-0.500, 0.790, 0.380, 0.150),
        (-0.560, 0.750, 0.400, 0.140),
        (-0.600, 0.700, 0.420, 0.120),
    ]
    HEAD_LEN = 0.50
    HEAD_PITCH = 45.0
    HEAD_BASE = (0.0, -0.530, 0.665)   # occiput, the head axis starts here
    # head profile (t from occiput to snout tip, u top, u bottom, half width, crest: narrowing of the top).
    # Side photo (Hellabrunn): depth at the eye 0.55 of the head length, deep rounded jowls, the lower
    # lip ending at t ~0.8 and the proboscis bending down past it.
    HEAD = [
        (-0.12, 0.12, -0.20, 0.120, 0.45),
        (-0.05, 0.17, -0.27, 0.140, 0.45),
        (0.05, 0.255, -0.40, 0.190, 0.55),
        (0.18, 0.275, -0.48, 0.215, 0.52),
        (0.30, 0.265, -0.47, 0.205, 0.30),
        (0.42, 0.245, -0.40, 0.185, 0.15),
        (0.55, 0.205, -0.30, 0.155, 0.08),
        (0.66, 0.170, -0.22, 0.128, 0.03),
        (0.76, 0.135, -0.17, 0.110, 0.03),
        (0.86, 0.105, -0.135, 0.100, 0.0),
        (0.95, 0.085, -0.115, 0.095, 0.0),
        (1.02, 0.060, -0.105, 0.098, 0.0),
        (1.06, 0.010, -0.070, 0.050, 0.0),
    ]
    DROOP = 0.20        # proboscis tip bends down by this (head lengths) over t 0.55 -> 1.06
    EYE_T, EYE_U = 0.52, 0.10
    EAR = dict(t=0.04, s=0.14, u=0.15, h=0.16, w=0.11)
    # legs: front shoulder / hind hip position (y), foot y, leg radii
    FRONT_Y, FRONT_FOOT = -0.235, -0.265
    HIND_Y, HIND_FOOT = 0.560, 0.545
    LEG_X = 0.165
    TAIL = [(0, 0.785, 0.80), (0, 0.825, 0.74), (0, 0.835, 0.68)]

    # REST: lowers the belly (TRUNK's ~0.395 m low point, near the loin) to ~0.145 m, just clear of
    # the ground - close to rest_spec()'s own default front-leg drop once Spec.leg_r below is given
    # the walking leg's real thickness. In raw (pre-scale) Kit units, so tapirus_polkensis.py's
    # PolKit(0.75) gets the same *proportional* drop for free through trunk_rows()/neck_rows()/
    # head_base() below (the final "* self.k" they all go through scales it down to size with
    # everything else).
    REST_DROP = 0.25

    def __init__(self, scale=1.0):
        self.k = scale

    def v(self, *p):
        return Vector(p) * self.k

    def _dropped(self, rows):
        return [(y, zt - self.REST_DROP, zb - self.REST_DROP, hw) for y, zt, zb, hw in rows]

    def trunk_rows(self, rest):
        return self._dropped(self.TRUNK) if rest else self.TRUNK

    def neck_rows(self, rest):
        return self._dropped(self.NECK) if rest else self.NECK

    def head_base(self, rest):
        x, y, z = self.HEAD_BASE
        return (x, y, z - self.REST_DROP) if rest else (x, y, z)


K = Kit()


# ---------------------------------------------------------------- trunk

def trunk(b, L):
    k = K.k
    rest = L.s.rest
    drop = K.REST_DROP if rest else 0.0

    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        # a round barrel: full sides, the back broad and rounded, the belly a little narrower
        w = hw * (1.0 - 0.16 * max(0.0, sa) ** 2.2 - 0.10 * max(0.0, -sa) ** 2)
        return Vector((ca * w, y, zc + sa * hh)) * k
    b.add(loft(K.trunk_rows(rest), 32, ring), BLACK)
    # shoulder blades and the triceps mass behind the elbow, rounded haunches over the hind legs
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(K.v(sx * 0.10, -0.20, 0.64 - drop)), tuple(x * k for x in (0.13, 0.19, 0.22))), BLACK)
        b.add(nh.ellipsoid(tuple(K.v(sx * 0.16, 0.58, 0.66 - drop)), tuple(x * k for x in (0.12, 0.20, 0.25))), BLACK)


# ---------------------------------------------------------------- legs and feet

def hooves(b, foot, toes, r, k):
    """A round foot, the toes in a fan at its front, each with a pale rounded hoof; the sole pad behind."""
    b.add(nh.ellipsoid(tuple(foot + Vector((0, 0.012, 0.05)) * k), tuple(x * k for x in (r * 0.78, r * 0.85, 0.045))), BLACK)
    for ang, sz in toes:
        a = math.radians(ang)
        d = Vector((math.sin(a), -math.cos(a), 0))
        tip = foot + d * (r * 0.78) * k + Vector((0, 0, 0.03)) * k
        b.add(nh.ellipsoid(tuple(tip - d * 0.012 * k + Vector((0, 0, 0.01)) * k), (0.030 * sz * k, 0.030 * sz * k, 0.032 * sz * k)), BLACK)
        b.add(nh.ellipsoid(tuple(tip + d * 0.012 * k + Vector((0, 0, -0.008)) * k), (0.024 * sz * k, 0.016 * sz * k, 0.022 * sz * k),
                           rotation=Matrix.Rotation(-a, 3, "Z")), HOOF)


def front_leg(b, L, x, stride):
    k = K.k
    sx = 1 if x > 0 else -1
    st = stride * 0.6
    top = Vector((sx * K.LEG_X * 0.65, K.FRONT_Y, 0.74))
    elbow = Vector((sx * K.LEG_X * 1.05, K.FRONT_Y + 0.03, 0.42))
    carpus = Vector((sx * K.LEG_X, K.FRONT_FOOT + st * 0.6, 0.19))
    fet = Vector((sx * K.LEG_X, K.FRONT_FOOT + st - 0.005, 0.085))
    foot = Vector((sx * K.LEG_X, K.FRONT_FOOT + st - 0.025, 0.0))
    pts = [top, elbow, elbow.lerp(carpus, 0.5), carpus, fet]
    b.add(nh.tube([tuple(p * k) for p in pts], [x * k for x in (0.11, 0.092, 0.068, 0.054, 0.060)], sides=16), BLACK)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.25) * k), tuple(x * k for x in (0.085, 0.10, 0.15))), BLACK)   # forearm
    hooves(b, foot * k, [(-40, 0.75), (-14, 1.0), (12, 1.05), (36, 0.95)], 0.08, k)


def hind_leg(b, L, x, stride):
    k = K.k
    sx = 1 if x > 0 else -1
    st = stride * 0.6
    hip = Vector((sx * K.LEG_X * 0.80, K.HIND_Y, 0.80))
    stifle = Vector((sx * K.LEG_X * 1.08, K.HIND_Y - 0.10, 0.45))
    hock = Vector((sx * K.LEG_X, K.HIND_FOOT + 0.07 + st * 0.5, 0.25))
    fet = Vector((sx * K.LEG_X, K.HIND_FOOT + st, 0.085))
    foot = Vector((sx * K.LEG_X, K.HIND_FOOT + st - 0.02, 0.0))
    pts = [hip, stifle, stifle.lerp(hock, 0.5), hock, fet]
    b.add(nh.tube([tuple(p * k) for p in pts], [x * k for x in (0.13, 0.11, 0.076, 0.054, 0.058)], sides=16), BLACK)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.3) * k + Vector((0, 0.02, 0)) * k), tuple(x * k for x in (0.085, 0.11, 0.15))),
          BLACK)   # gaskin
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.6) * k + Vector((0, 0.04, 0)) * k), tuple(x * k for x in (0.13, 0.19, 0.22))), BLACK)   # thigh
    hooves(b, foot * k, [(-28, 1.0), (0, 1.1), (28, 1.0)], 0.078, k)


# ---------------------------------------------------------------- neck and head

class Layout(q.Layout):
    def __init__(self, s):
        super().__init__(s)
        p = math.radians(K.HEAD_PITCH)
        self.F = Vector((0, -math.cos(p), -math.sin(p)))
        self.U = Vector((0, -math.sin(p), math.cos(p)))
        self.hb = Vector(K.head_base(s.rest)) * K.k
        self.neck_dir = Vector((0, -0.6, -0.8))


def droop(t):
    return -K.DROOP * nh.smoothstep(0.55, 1.06, t) ** 2


def hp(L, t, w=0.0, u=0.0):
    HL = K.HEAD_LEN * K.k
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * ((u + droop(t)) * HL)


def head_mesh(L):
    HL = K.HEAD_LEN * K.k

    def ring(row, a):
        t, ut, ub, hw, crest = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        # crest: the top narrows to the sagittal ridge; cheeks fullest just below the middle
        w = hw * (1.0 - crest * max(0.0, sa) ** 1.5) * (1.0 + 0.06 * max(0.0, -sa) - 0.25 * max(0.0, -sa) ** 3)
        fold = 0.035 * nh.smoothstep(0.66, 0.78, t) * nh.smoothstep(1.03, 0.95, t) * max(0.0, math.cos(t * 75.0)) ** 3
        w *= 1.0 + fold
        hh *= 1.0 + fold * max(0.0, sa)
        return L.hb + L.F * (t * HL) + Vector((ca * w * HL, 0, 0)) + L.U * ((uc + sa * hh + droop(t)) * HL)
    return loft(K.HEAD, 32, ring, steps=8)


def neck_head(b, L):
    k = K.k

    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - 0.38 * max(0.0, sa) ** 1.6)   # the crest: narrow, rounded top of the neck
        return Vector((ca * w, y, zc + sa * hh)) * k
    b.add(loft(K.neck_rows(L.s.rest), 28, ring), BLACK)
    b.add(head_mesh(L), BLACK)
    HL = K.HEAD_LEN * k
    for sx in (-1, 1):
        # lower jaw: deep and rounded at the angle, ending in the short lower lip under the proboscis
        jaw = [hp(L, 0.14, sx * 0.08, -0.32), hp(L, 0.30, sx * 0.075, -0.36), hp(L, 0.55, sx * 0.055, -0.26),
               hp(L, 0.72, sx * 0.04, -0.20)]
        b.add(nh.tube([tuple(p) for p in jaw], [0.13 * HL, 0.11 * HL, 0.065 * HL, 0.045 * HL], sides=12), BLACK)
    b.add(nh.ellipsoid(tuple(hp(L, 0.72, 0, -0.20)), (0.07 * HL, 0.07 * HL, 0.05 * HL)), BLACK)   # chin / lower lip
    # nape blending the neck crest into the skull, and the throat latch
    b.add(nh.ellipsoid(tuple(hp(L, 0.0, 0, 0.06)), (0.13 * HL, 0.16 * HL, 0.15 * HL)), BLACK)
    b.add(nh.ellipsoid(tuple(hp(L, 0.04, 0, -0.22)), (0.15 * HL, 0.17 * HL, 0.16 * HL)), BLACK)


def ear(mb, L, sx):
    """Tall oval ear, upright and a little out, cupped forward, black with a white rim."""
    e = K.EAR
    HL = K.HEAD_LEN * K.k
    base = hp(L, e["t"], sx * e["s"], e["u"])
    up = (Vector((sx * 0.60, 0.12, 1.0))).normalized()
    out = Vector((sx * 0.45, -0.85, 0.0)).normalized()   # the opening faces forward and out
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out).normalized()
    h, w = e["h"] * K.k, e["w"] * K.k
    base0 = base - up * 0.025 * K.k
    th = 0.012 * K.k
    bm = bmesh.new()
    nu, nv = 10, 14
    grid = []
    for i in range(nu + 1):         # along the height
        a = i / nu
        row = []
        for j in range(nv + 1):     # across, -1..1
            c = -1 + 2 * j / nv
            half = w * 0.5 * math.sqrt(max(0.0, 1 - (2 * (0.15 + a * 0.85) - 1) ** 2))
            p = base0 + up * (a * h) + side * (c * half) - out * (0.35 * half * (1 - c * c))   # cupped
            row.append(p)
        grid.append(row)
    vf = [[bm.verts.new(p + out * th * 0.5) for p in row] for row in grid]
    vb = [[bm.verts.new(p - out * th * 0.5) for p in row] for row in grid]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([vf[i][j], vf[i][j + 1], vf[i + 1][j + 1], vf[i + 1][j]])
            bm.faces.new([vb[i][j], vb[i + 1][j], vb[i + 1][j + 1], vb[i][j + 1]])
    for i in range(nu):   # edges
        for j in (0, nv):
            bm.faces.new([vf[i][j], vf[i + 1][j], vb[i + 1][j], vb[i][j]])
    for j in range(nv):
        bm.faces.new([vf[nu][j], vf[nu][j + 1], vb[nu][j + 1], vb[nu][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = Vector(co) - base0
        a = d.dot(up) / h
        c = abs(d.dot(side)) / (w * 0.5 * max(0.2, math.sqrt(max(0.0, 1 - (2 * (0.15 + a * 0.85) - 1) ** 2))))
        rim = max(nh.smoothstep(0.72, 0.9, c), nh.smoothstep(0.86, 0.97, a))
        return nh.lerp(EAR_BASE or BLACK, (0.86, 0.85, 0.82), rim * nh.smoothstep(0.35, 0.6, a))
    mb.add(bm, col)
    return


def face_details(mb, L, surf):
    HL = K.HEAD_LEN * K.k
    for sx in (-1, 1):
        ear(mb, L, sx)
        # nostrils: crescent openings on the front of the proboscis tip
        o = hp(L, 0.98, sx * 0.03, 0.0)
        p, n = surf.hit(o, tuple(L.F * 1.0 + L.U * -0.2))
        mb.add(nh.ellipsoid(tuple(p - n * 0.002 * K.k), (0.012 * K.k, 0.007 * K.k, 0.012 * K.k)), (0.02, 0.02, 0.02))
        # gape: the mouth line from under the proboscis back to the corner
        pts = []
        for t, u in ((0.76, -0.17), (0.68, -0.185), (0.59, -0.20), (0.50, -0.215)):
            o = hp(L, t, 0, u)
            pp, _n = surf.hit(o, tuple(Vector((sx, 0, 0))))
            pts.append(pp)
        mb.add(nh.tube([tuple(x) for x in pts], [0.0025 * K.k, 0.003 * K.k, 0.003 * K.k, 0.002 * K.k], sides=6), (0.02, 0.02, 0.02))


def tail(b, L):
    k = K.k
    b.add(nh.tube([tuple(Vector(p) * k) for p in K.TAIL], [0.035 * k, 0.026 * k, 0.012 * k], sides=10), BLACK)


def saddle(co, n, c, s):
    """Black with the white-grey saddle; the borders are soft over ~2 cm and slightly ragged."""
    k = K.k
    y, z_ground = co[1] / k, co[2] / k
    # the saddle boundary heights below were measured standing; evaluate them against the
    # standing-equivalent height, but keep the hoof check (just below) ground-relative - REST's
    # generic fallback feet still touch z = 0 like the walking hooves do
    z = z_ground + K.REST_DROP if s.rest else z_ground
    jag = 0.012 * noise.noise(Vector(co) * (14.0 / k))
    yf = -0.063 + (0.93 - z) / 0.53 * 0.115 + jag              # front border, slanting back to the belly
    zr = 0.38 + 0.11 * nh.smoothstep(0.24, 0.40, y) + max(0.0, y - 0.45) / 0.33 * 0.13 + jag          # rear-lower border: stifle up to the tail root
    wk = nh.smoothstep(yf - 0.012, yf + 0.012, y) * nh.smoothstep(zr - 0.015, zr + 0.015, z)
    if y > 0.79:
        wk *= nh.smoothstep(0.83, 0.80, y)
    base = nh.lerp(BLACK, WHITE, wk)
    hoof = max(0.0, min(1.0, (nh.luminance(c) - 0.09) / (nh.luminance(HOOF) - 0.09)))   # keep the hooves
    if hoof > 0 and z_ground < 0.06:
        return nh.lerp(base, HOOF, hoof)
    # a faint grey dusting on the saddle's back and a sheen on the black
    grey = 0.10 * nh.smoothstep(0.3, 0.9, n[2]) * wk + 0.05 * max(0.0, noise.noise(Vector(co) * (9.0 / k)))
    return nh.lerp(base, (0.45, 0.45, 0.44), grey)


SPEC = q.Spec(
    name="TapirusIndicusRest" if REST else "TapirusIndicus",
    rest=REST,
    leg_f=0.44, leg_h=0.42, length=0.80, girth=(0.30, 0.28),
    leg_r=(0.11, 0.13),   # the walking leg's own real thickness (front_leg/hind_leg ignore
    #                       Spec.leg_r; this is read only by the generic REST fallback legs and
    #                       rest_spec()'s drop)
    stride=0.10,
    head_len=Kit.HEAD_LEN, head_r=(0.09, 0.11), snout_r=(0.04, 0.04), head_pitch=Kit.HEAD_PITCH,
    eye_t=Kit.EYE_T, eye_u=Kit.EYE_U / (0.11 / Kit.HEAD_LEN), eye_r=0.0095, ears="none",
    tail_len=0.06, tail_r=0.02,
    coat=BLACK, dark=BLACK, pale=WHITE, hoof_col=HOOF, countershade=0.0, pattern=saddle,
    voxel=0.012, max_tris=6800,
    extra_details=face_details,
)


def install(spec):
    """Swap this script's parts into nh_neo_quad (this process only)."""
    q.Layout = Layout
    q.torso = trunk
    q.leg_front = front_leg
    q.leg_hind = hind_leg
    q.neck_head = neck_head
    q.tail = tail
    q.SMOOTH = 10


if __name__ == "__main__":
    install(SPEC)
    q.main(SPEC)

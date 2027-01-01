"""
Procedural Camelops hesternus (Pliocene-Late Pleistocene of North America), the
"western camel", the last native camel of North America, for map colonies.

Built in metres to the dossier (tools/dossiers/animals/camelops_hesternus.md):
withers 2.2 m, limbs ~20% longer than a dromedary's, the back sloping steeply
from the high withers to a low, narrow rump; a deep, narrow-topped barrel with
the chest floor ~1.25 m up and a tucked flank; the camel's long U-shaped neck
(dipping forward from a deep base, then rising) carrying the head a little
above the withers; a long dromedary-like head with the strongly arched nasal
bones of Camelops (convex "Roman" profile), a deep mandible, a split upper
lip and a pendulous lower lip, heavy-lidded eyes under a bony brow, small
rounded ears set far back. Elbow and stifle hang free of the body at belly
level (the camel's stilted look); long cannons; broad splayed two-toed pads
with small nails; a sternal callus under the chest. No hump (unknown in
Camelops; not shown). Tawny dromedary-like coat (inferred).

The trunk, legs, neck/head and tail are this script's own, swapped into
nh_neo_quad for this process only (the shared builder is unchanged); eyes,
colouring and export are the builder's. Faces -Y, pivot on the ground.

--rest: the lying-down pose (CamelopsHesternusRest.fbx, species.json restModel). Real camels
rest sternally: all four legs fold under the body until the chest settles onto the permanent
sternal callus (already modelled in trunk(), below - every standing camel has one) just clear of
the ground, with the neck still held up. The torso and S-neck here are this script's own lofts
(TRUNK/NECK, absolute metres, not read off Spec.leg_f/leg_h), so unlike a species built straight
from nh_neo_quad's generic torso/neck, REST needed its own lowered copy of both tables
(TRUNK_REST/NECK_REST, shifted down by REST_DROP) - the same kind of hand-port as
diprotodon_optatum.py/hipparion_mediterraneum.py. The long-cannon legs have no sphinx-fold of
their own worth building, so REST falls back to nh_neo_quad's generic leg_front_rest/leg_hind_rest
(as hipparion_mediterraneum.py's lofted horse legs do), registered against the torso via
rest_spec()'s own default leg_f/leg_h drop.

Usage:
  blender --background --python tools/blender/camelops_hesternus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/CamelopsHesternus.fbx (--rest: ...Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

# ---------------------------------------------------------------- trunk
# (y, z top, z bottom, half width); shoulder joint at y = -0.8, hip joint at y = +0.8. Measured on the
# Page Museum / La Brea skeleton proportions and dromedary side photos scaled up 1.15 (legs 1.2):
# withers 2.2 m over the shoulder blades, rump ~1.95 m, chest floor 1.25 m behind the elbows, flank
# tucked up to ~1.45 m in front of the stifle; trunk (breast to buttock) ~2.0 m.
TRUNK_STAND = [
    (-0.98, 1.84, 1.58, 0.10),
    (-0.92, 1.99, 1.42, 0.19),
    (-0.80, 2.13, 1.30, 0.245),
    (-0.63, 2.21, 1.25, 0.28),
    (-0.40, 2.19, 1.21, 0.31),
    (-0.14, 2.12, 1.20, 0.33),
    (0.12, 2.06, 1.25, 0.325),
    (0.36, 2.01, 1.36, 0.29),
    (0.56, 1.98, 1.44, 0.25),
    (0.73, 1.94, 1.49, 0.215),
    (0.86, 1.86, 1.56, 0.16),
    (0.93, 1.76, 1.63, 0.08),
]
# REST: lowers the chest floor (TRUNK_STAND's 1.20 m low point) to ~0.10 m, close to the ground -
# close to where the sternal callus (added in trunk(), below) already sits relative to the belly,
# and (with leg_r below corrected to the walking leg's own real thickness) close to rest_spec()'s
# own default front-leg drop, so the generic folded front legs register against the lowered chest
# without a separate override.
REST_DROP = 1.10
TRUNK_REST = [(y, zt - REST_DROP, zb - REST_DROP, hw) for y, zt, zb, hw in TRUNK_STAND]


def loft(rows, sides, frame):
    """Lofted closed tube from rows of egg-shaped rings: frame(row, a) -> vertex position."""
    bm = bmesh.new()
    rings = []
    for row in rows:
        rings.append([bm.verts.new(frame(row, k / sides * math.tau)) for k in range(sides)])
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def trunk(b, L):
    c = q.colour_of(L.s, q.COAT)
    drop = REST_DROP if L.s.rest else 0.0

    def ring(row, a):
        y, zt, zb, hw = row
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        sa, ca = math.sin(a), math.cos(a)
        # egg: narrow along the spine (the tall withers spines), fullest just below the middle
        w = hw * (1.0 - 0.30 * max(0.0, sa) ** 1.6 + 0.03 * max(0.0, -sa))
        return Vector((ca * w, y, zc + sa * hh))
    b.add(loft(TRUNK_REST if L.s.rest else TRUNK_STAND, 28, ring), c)
    # sternal callus: the leathery pad under the breast the camel kneels on (REST: touching the
    # ground it kneels on)
    b.add(nh.ellipsoid((0, -0.70, 1.26 - drop), (0.10, 0.16, 0.06)), q.colour_of(L.s, q.LEG))


# ---------------------------------------------------------------- legs

def pad(b, L, foot, r):
    """Broad camelid pad: two splayed toe lobes over a common sole, a small nail on each toe."""
    s = L.s
    pc = s.leg_col or s.pale
    b.add(nh.ellipsoid(tuple(foot + Vector((0, -r * 0.2, r * 0.55))), (r * 1.25, r * 1.5, r * 0.62), subdivisions=3), pc)
    for sx in (-1, 1):
        toe = foot + Vector((sx * r * 0.55, -r * 1.05, r * 0.5))
        b.add(nh.ellipsoid(tuple(toe), (r * 0.62, r * 0.95, r * 0.5), subdivisions=3), pc)
        s._claws.append((toe + Vector((sx * r * 0.05, -r * 0.8, -r * 0.05)), Vector((sx * 0.1, -1, -0.5)).normalized(),
                         r * 0.6))


def front_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    ys = L.ys
    foot = Vector((x, ys + stride, 0.0))
    top = Vector((x * 0.74, ys + 0.02, 1.80))
    elbow = Vector((x * 1.04, ys + 0.12, 1.30))
    carpus = Vector((x, ys + stride * 0.45 + 0.03, 0.74))
    fet = Vector((x, foot.y + 0.05, 0.17))
    toe = Vector((x, foot.y - 0.03, 0.07))
    # shoulder blade and triceps fused into the chest, forearm muscle tapering to a bony knee
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.42) + Vector((0, 0.01, 0))), (0.095, 0.19, 0.30)), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.22)), (0.080, 0.092, 0.21)), col)
    b.add(nh.ellipsoid(tuple(elbow + Vector((0, 0.05, -0.01))), (0.06, 0.06, 0.06)), col)   # elbow callus
    b.add(nh.ellipsoid(tuple(carpus + Vector((0, -0.012, 0))), (0.052, 0.05, 0.06)), col)   # knee (carpus) knob
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.5)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.13, 0.092, 0.068, 0.056, 0.045, 0.058, 0.050], sides=14), col)
    pad(b, L, foot, 0.072)


def hind_leg(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    yh = L.yh
    foot = Vector((x, yh + stride * 0.9 - 0.04, 0.0))
    hip = Vector((x * 0.74, yh + 0.02, 1.74))
    stifle = Vector((x * 1.08, yh - 0.16 + stride * 0.15, 1.30))
    hock = Vector((x, yh + 0.14 + stride * 0.55, 0.70))
    fet = Vector((x, foot.y + 0.05, 0.17))
    toe = Vector((x, foot.y - 0.03, 0.07))
    # thigh: a long flat triangle from the rump to the stifle at belly level (camel thighs are thin);
    # slim gaskin; a sharp point of the hock
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((0, 0.07, 0))), (0.11, 0.25, 0.32)), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.28) + Vector((0, 0.02, 0))), (0.07, 0.095, 0.21)), col)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [0.12, 0.088, 0.064, 0.056, 0.044, 0.057, 0.050], sides=14), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.045, 0.03))), (0.045, 0.055, 0.07)), col)   # point of the hock
    pad(b, L, foot, 0.070)


# ---------------------------------------------------------------- neck and head
# Neck centre line and radii (vertical half-depth; width = 0.72 of it): from a deep base low on the
# breast it runs forward and a little down, then turns up to the head - the camel's U-shaped neck.
NECK_STAND = [((0, -0.62, 1.78), 0.24), ((0, -0.84, 1.84), 0.29), ((0, -1.06, 1.80), 0.215), ((0, -1.32, 1.82), 0.165), ((0, -1.54, 1.97), 0.135),
        ((0, -1.69, 2.22), 0.118), ((0, -1.76, 2.44), 0.11)]
# REST: same drop as the trunk, so the neck base stays planted on the (lowered) chest; the camel
# still carries its head up (kneeling camels stay alert), ending near 1.4 m instead of 2.4 m.
NECK_REST = [((x, y, z - REST_DROP), r) for (x, y, z), r in NECK_STAND]
HEAD_LEN = 0.56
HEAD_PITCH = 14.0

# Head profile in head-length units along the head axis (t from occiput to nose, u up, w half width,
# bias > 0: wider at the bottom). Dromedary side and front photos, with Camelops' strongly arched
# nasals (Webb 1965): depth at the orbits 0.58, at mid-muzzle 0.42, at the lips 0.30; the forehead
# flat, then a convex Roman nose; deep rounded jaw angle; narrow muzzle swelling into the lip pad.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.06, 0.10, -0.02, 0.08, 0.0),
    (0.00, 0.19, -0.14, 0.135, 0.0),
    (0.07, 0.205, -0.26, 0.165, -0.05),
    (0.15, 0.22, -0.33, 0.185, -0.10),
    (0.26, 0.225, -0.355, 0.205, -0.12),
    (0.37, 0.205, -0.32, 0.185, -0.10),
    (0.48, 0.19, -0.285, 0.135, -0.04),
    (0.60, 0.185, -0.25, 0.098, 0.02),
    (0.72, 0.17, -0.23, 0.095, 0.06),
    (0.83, 0.15, -0.225, 0.105, 0.10),
    (0.92, 0.125, -0.225, 0.122, 0.10),
    (0.99, 0.095, -0.21, 0.118, 0.08),
    (1.03, 0.06, -0.16, 0.085, 0.04),
    (1.05, 0.02, -0.07, 0.035, 0.0),
]
EYE_T, EYE_U = 0.38, 0.07
MOUTH = [(1.0, -0.115), (0.92, -0.135), (0.80, -0.145), (0.68, -0.14), (0.60, -0.125)]   # gape, front to corner


class Layout(q.Layout):
    """The builder's layout with this script's neck: the head sits at the end of NECK."""

    def __init__(self, s):
        super().__init__(s)
        neck = NECK_REST if s.rest else NECK_STAND
        self.neck0 = Vector(neck[0][0])
        self.head0 = Vector(neck[-1][0])
        self.neck_dir = (Vector(neck[-1][0]) - Vector(neck[-2][0])).normalized()
        p = math.radians(HEAD_PITCH)
        self.F = Vector((0, -math.cos(p), -math.sin(p)))
        self.U = Vector((0, -math.sin(p), math.cos(p)))
        self.hb = self.head0 + self.F * 0.02 + self.U * 0.015


def hp(L, t, w=0.0, u=0.0):
    return L.hb + L.F * (t * HEAD_LEN) + Vector((w * HEAD_LEN, 0, 0)) + L.U * (u * HEAD_LEN)


def head_mesh(L):
    HL = HEAD_LEN

    def ring(row, a):
        t, ut, ub, hw, bias = row
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        sa, ca = math.sin(a), math.cos(a)
        w = hw * (1.0 - bias * sa) * (1.0 - 0.10 * max(0.0, sa) ** 2)
        return L.hb + L.F * (t * HL) + Vector((ca * w * HL, 0, 0)) + L.U * ((uc + sa * hh) * HL)
    return loft(HEAD, 30, ring)


def neck_head(b, L):
    global _L
    _L = L   # REST: face_colour() below reads the *current* build's Layout, not a stale module-load one
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = HEAD_LEN
    drop = REST_DROP if s.rest else 0.0
    neck = NECK_REST if s.rest else NECK_STAND
    pts = [p for p, _r in neck]
    b.add(nh.tube(pts, [r for _p, r in neck], sides=18, scale_xy=(0.72, 1.0)), c)
    # throat: the windpipe line slightly convex under the neck, and the deep neck root on the breast
    b.add(nh.ellipsoid((0, -0.92, 1.72 - drop), (0.21, 0.22, 0.29)), c)
    b.add(head_mesh(L), c)
    for sx in (-1, 1):
        # orbit bulging out of the skull side under a heavy bony supraorbital rim (camels' hooded eyes)
        b.add(nh.ellipsoid(tuple(hp(L, EYE_T, sx * 0.15, EYE_U)), (0.05 * HL, 0.08 * HL, 0.075 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(L, EYE_T - 0.01, sx * 0.15, EYE_U + 0.065)), (0.05 * HL, 0.10 * HL, 0.035 * HL)), c)
        # masseter over the deep mandible
        b.add(nh.ellipsoid(tuple(hp(L, 0.22, sx * 0.11, -0.19)), (0.075 * HL, 0.16 * HL, 0.13 * HL)), c)
        # split upper lip: two lobes either side of the cleft, overhanging the lower lip
        b.add(nh.ellipsoid(tuple(hp(L, 1.0, sx * 0.058, -0.09)), (0.075 * HL, 0.09 * HL, 0.085 * HL)), c)
        # nostril wings: the folded pads either side of the slit nostrils, raised above the muzzle top
        b.add(nh.ellipsoid(tuple(hp(L, 0.95, sx * 0.065, 0.045)), (0.05 * HL, 0.075 * HL, 0.045 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(L, 1.005, sx * 0.07, 0.01)), (0.045 * HL, 0.05 * HL, 0.05 * HL)), c)
    # nape and throat latch blend into the neck
    b.add(nh.ellipsoid(tuple(hp(L, -0.01, 0, 0.04) - L.neck_dir * 0.03), (0.13 * HL, 0.15 * HL, 0.14 * HL)), c)
    b.add(nh.ellipsoid(tuple(hp(L, 0.06, 0, -0.22) - L.neck_dir * 0.04), (0.12 * HL, 0.17 * HL, 0.15 * HL)), c)
    # pendulous lower lip and chin, hanging below and a little behind the upper lip
    b.add(nh.ellipsoid(tuple(hp(L, 0.90, 0, -0.215)), (0.10 * HL, 0.13 * HL, 0.075 * HL)), c)
    # small rounded ears set far back and high, pointing up and back
    e = 0.10
    for sx in (-1, 1):
        base = hp(L, 0.04, sx * 0.13, 0.14)
        tip = base + Vector((sx * e * 0.45, e * 0.35, e * 0.70))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.4)), tuple(base.lerp(tip, 0.8)), tuple(tip)],
                      [e * 0.40, e * 0.46, e * 0.38, e * 0.18], sides=12, scale_xy=(1.0, 0.40)), c)


def face_details(mb, L, surf):
    """Crisp face marks: slit nostrils angled up and back, the gape, the cleft of the upper lip."""
    dark = (0.24, 0.17, 0.13)
    for sx in (-1, 1):
        a, _ = surf.near(hp(L, 1.035, sx * 0.062, -0.01))
        bpt, _ = surf.near(hp(L, 1.015, sx * 0.022, 0.05))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.007, 0, 0))
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.0035, 0.0045, 0.002], sides=8), (0.22, 0.16, 0.13))
        pts = []
        for t, u in MOUTH:
            o = hp(L, t, 0, u)
            p, _n = surf.hit(o, tuple(Vector((sx, 0, 0)) + L.F * 0.15))
            pts.append(p + (p - o).normalized() * 0.0006)
        mb.add(nh.tube([tuple(p) for p in pts], [0.003, 0.0038, 0.0036, 0.003, 0.0018], sides=6), dark)
    top, _ = surf.hit(hp(L, 0.9, 0, -0.03), tuple(L.F))
    low, _ = surf.hit(hp(L, 0.9, 0, -0.09), tuple(L.F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.002, 0.0025], sides=6), dark)


def tail(b, L):
    """Thin camel tail hanging close against the buttocks, a dark hair brush at the end.
    (Walking pose only: nh_neo_quad.build() calls its own generic tail_rest() for REST, since
    this script never overrides it - the generic one already trails correctly off this script's
    own, already-lowered Layout.)"""
    s = L.s
    pts = [(0, 0.90, 1.80), (0, 0.96, 1.66), (0, 0.98, 1.48), (0, 0.97, 1.30)]
    b.add(nh.tube(pts, [0.045, 0.035, 0.026, 0.02], sides=10), q.colour_of(s, q.COAT))
    b.add(nh.ellipsoid((0, 0.97, 1.24), (0.035, 0.03, 0.09)), q.colour_of(s, q.MANE))


def extra(b, L):
    """Withers: the tall thoracic spines make a rounded ridge over the shoulders."""
    drop = REST_DROP if L.s.rest else 0.0
    b.add(nh.ellipsoid((0, -0.56, 2.13 - drop), (0.13, 0.30, 0.10)), q.colour_of(L.s, q.COAT))


_L = None


def face_colour(co, n, c, s):
    """Dromedary-like face: slightly darker muzzle, pale lips and chin, darker hair brush at the
    elbows and tail, pale soles."""
    L = _L
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HEAD_LEN, d.dot(L.U) / HEAD_LEN, abs(d.x) / HEAD_LEN
    if -0.1 < t < 1.2 and abs(u) < 0.45 and abs(w) < 0.4:
        k = nh.smoothstep(0.35, 0.8, t)
        c = nh.lerp(c, tuple(x * 0.82 for x in s.coat), 0.6 * k)
        lips = nh.smoothstep(0.84, 0.95, t) * nh.smoothstep(-0.05, -0.11, u)
        chin = nh.smoothstep(0.55, 0.8, t) * nh.smoothstep(-0.17, -0.23, u)
        c = nh.lerp(c, (0.74, 0.66, 0.56), min(1.0, max(lips, chin) * 0.7))
    return c


SPEC = q.Spec(
    name="CamelopsHesternusRest" if REST else "CamelopsHesternus",
    rest=REST,
    leg_f=1.25, leg_h=1.45, length=1.46, girth=(0.33, 0.46),
    leg_r=(0.13, 0.12),   # the walking leg's own real thickness (front_leg/hind_leg ignore Spec.leg_r;
    #                       this is read only by the generic REST fallback legs and rest_spec()'s drop)
    stride=0.22,
    neck_len=1.0, neck_angle=40, neck_r=(0.2, 0.11),
    head_len=HEAD_LEN, head_r=(0.105, 0.13), snout_r=(0.055, 0.08), head_pitch=HEAD_PITCH, jaw=1.2,
    eye_t=EYE_T, eye_u=EYE_U / (0.13 / HEAD_LEN), eye_r=0.029, ears="none",
    tail_len=0.5, tail_r=0.04,
    coat=(0.70, 0.54, 0.36), dark=(0.52, 0.37, 0.23), pale=(0.86, 0.79, 0.66), mane_col=(0.36, 0.25, 0.16),
    leg_col=(0.80, 0.73, 0.60), hoof_col=(0.20, 0.16, 0.13), countershade=0.75, shag=0.0,
    pattern=q.combine(q.lower_legs((0.82, 0.75, 0.62), z1=0.6, amount=0.5), face_colour),
    voxel=0.020, max_tris=7000,
    extra=extra, extra_details=face_details,
)

# species-specific body parts (this process only; the shared builder is unchanged)
q.Layout = Layout
q.torso = trunk
q.leg_front = front_leg
q.leg_hind = hind_leg
q.neck_head = neck_head
q.tail = tail
_L = Layout(SPEC)

if __name__ == "__main__":
    q.main(SPEC)

"""
Procedural Synthetoceras tricornatus (Late Miocene of North America) for map
colonies: the largest protoceratid, a deer-like relative of camels.

A long-legged, deer-sized browser. Males bore a pair of horns curving up behind
the eyes and one long nose horn that forked into a Y at the tip. Sandy brown
coat, pale belly.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--female: the hornless-snouted female (SynthetocerasTricornatusFemale.fbx, species.json femaleModel):
only short paired horn knobs over the orbits, no rostral horn (UF 16154 female skull, FLMNH), a little
smaller-headed.

--rest: the lying-down pose (SynthetocerasTricornatusRest.fbx / …FemaleRest.fbx, species.json
restModel / femaleRestModel) - nh_neo_quad.py's generic opt-in rest=True sphinx pose (see
ursus_maritimus.py for the mechanism); the head/horns (q.neck_head=deer_neck_head, extra=barrel)
are placed through nh_neo_quad's own Layout, so they settle down with the rest of the body with no
separate change.

Usage:
  blender --background --python tools/blender/synthetoceras_tricornatus.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/SynthetocerasTricornatus.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
FEMALE = "--female" in sys.argv
NOSE = dict(t=0.80, u=0.05, len=0.27, r=0.033, dir=(0, -0.22, 1), tip=0.022)


def fork(mb, L, surf):
    """The male's rostral horn: a stout bony stem rising from the nasals just behind the nostrils,
    splitting into a transverse Y (seen as a V from the front; AMNH and UF skulls, Anton)."""
    o = q.Vector(L.h(NOSE["t"], 0, NOSE["u"]))
    p, n = surf.near(o)
    o = p - n * NOSE["r"] * 0.4
    base, tipc = q.horn_colours(L.s, dict(material="bone", color=HORN_COL))
    top = q.tube_tip(o, NOSE["dir"], NOSE["len"])
    mb.add(q.bent_tube(o, NOSE["dir"], NOSE["len"], NOSE["r"], tip_r=NOSE["tip"]),
           nh.horn_gradient(o, top, base, nh.lerp(base, tipc, 0.6)), alpha=nh.IVORY_ALPHA)
    mid = nh.lerp(base, tipc, 0.6)
    # the fork: two arms diverging sideways ~30 deg each from the stem line (a wide "slingshot" V
    # from the front, AMNH skull and the dorsal skull photo), each ~40% of the horn's height
    for sx in (-1, 1):
        d = (sx * 0.95, -0.15, 1)
        arm = q.bent_tube(top - q.Vector((0, 0, 0.02)), d, 0.21, NOSE["tip"] * 0.95, bend=(-sx * 0.25, 0.05, 0.15), tip_r=0.008)
        mb.add(arm, nh.horn_gradient(top, q.tube_tip(top, d, 0.21), mid, tipc), alpha=nh.IVORY_ALPHA)


HORN_COL = (0.34, 0.29, 0.23)


def barrel(b, L):
    """One smooth barrel over the builder's chest, tube and rump bulbs, so the trunk reads as a
    single egg-sectioned body (deep at the girth, Anton) instead of a sausage with knobs on its ends."""
    s = L.s
    gy, gz = s.girth
    c = q.colour_of(s, q.COAT)
    yc = (L.ys + L.yh) * 0.5
    b.add(nh.ellipsoid((0, yc + 0.01, L.axis_z(yc) - gz * 0.04), (gy * 1.0, s.length * 0.66, gz * 1.04), subdivisions=3), c)
    # withers rising into the neck, and a level croup
    b.add(nh.ellipsoid((0, L.ys + gy * 0.25, L.zf + gz * 0.25), (gy * 0.8, s.length * 0.3, gz * 0.8), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh - gy * 0.2, L.zh + gz * 0.12), (gy * 0.92, s.length * 0.32, gz * 0.88), subdivisions=3), c)


# ---------------------------------------------------------------- legs (this script only)
# The builder's legs (stacked tubes, muscle balls and knobs on top of the barrel's own) read as lumpy
# posts. Anton's skeletal: robust upper limbs, slender cannons (~half the forearm width), knee and hock
# about 0.36 of the leg's height, paraxonic two-toed hooves.

def _hoof(b, s, fet, toe, r):
    col = q.colour_of(s, q.COAT)
    b.add(nh.ellipsoid(tuple(fet), (r * 1.1, r * 1.25, r * 1.2)), col)                       # fetlock
    pastern = fet.lerp(toe, 0.55) + Vector((0, 0, 0.004))
    b.add(nh.tube([tuple(fet), tuple(pastern)], [r * 0.95, r * 0.85], sides=10), col)
    b.add(nh.tube([tuple(pastern), tuple(toe + Vector((0, 0, r * 0.35)))], [r * 0.95, r * 1.1], sides=10),
          q.colour_of(s, q.HOOFC))


def leg_front(b, L, x, stride):
    s = L.s
    gz = s.girth[1]
    zt, ys = s.leg_f, L.ys
    col = q.colour_of(s, q.COAT)
    elbow = Vector((x, ys + 0.045, zt * 0.95))
    knee = Vector((x, ys + stride * 0.5, zt * 0.40))
    fet = Vector((x, ys + stride * 0.95 - 0.014, 0.075))
    toe = Vector((x, ys + stride - 0.04, 0.0))
    b.add(nh.ellipsoid((x * 0.92, ys + 0.01, zt + gz * 0.05), (0.06, 0.09, 0.15), subdivisions=3), col)   # arm, inside the body line
    b.add(nh.tube([(x * 0.95, ys + 0.01, zt + gz * 0.3), tuple(elbow), tuple(knee)], [0.062, 0.05, 0.027], sides=14), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(knee, 0.28)), (0.042, 0.048, (knee - elbow).length * 0.36), subdivisions=3), col)
    b.add(nh.ellipsoid(tuple(knee + Vector((0, -0.004, 0))), (0.027, 0.028, 0.034), subdivisions=2), col)   # knee
    b.add(nh.tube([tuple(knee), tuple(fet)], [0.023, 0.021], sides=10), col)                            # cannon
    _hoof(b, s, fet, toe, 0.022)


def leg_hind(b, L, x, stride):
    s = L.s
    gz = s.girth[1]
    zt, yh = s.leg_h, L.yh
    col = q.colour_of(s, q.COAT)
    stifle = Vector((x * 1.04, yh - 0.06, zt * 0.88))
    hock = Vector((x, yh + 0.085 + stride * 0.5, zt * 0.42))
    fet = Vector((x, yh + stride * 0.7 + 0.014, 0.075))
    toe = Vector((x, yh + stride * 0.7 - 0.03, 0.0))
    b.add(nh.ellipsoid((x * 0.9, yh + 0.03, zt + gz * 0.05), (0.08, 0.135, 0.18), subdivisions=3), col)    # thigh, inside the croup line
    b.add(nh.tube([(x * 0.9, yh, zt + gz * 0.35), tuple(stifle), tuple(hock)], [0.072, 0.056, 0.028], sides=14), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.33) + Vector((0, 0.008, 0))), (0.042, 0.052, (hock - stifle).length * 0.36),
                       subdivisions=3), col)                                                                # gaskin
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.014, 0.014))), (0.022, 0.032, 0.036), subdivisions=2), col)  # point of hock
    b.add(nh.tube([tuple(hock), tuple(fet)], [0.024, 0.021], sides=10), col)                             # cannon
    _hoof(b, s, fet, toe, 0.022)


# ---------------------------------------------------------------- face (custom head, this script only)
# Head profile in head-length units along the head axis (t from occiput to nose, u up, w half width,
# bias > 0: wider at the bottom). Measured on the lateral AMNH skull (Commons "Synthetoceras tricoronatus"),
# the paleoalberca head restoration and Anton's life restoration, with a pronghorn for the soft parts:
# a long, low, nearly straight dorsal profile from the poll to the nose; deep mandible at the jaw angle
# (head depth ~0.49 HL at t 0.2), muzzle tapering to ~0.26 HL at the nostrils; widest (0.34 HL) across
# the bulging orbits a third of the way along; narrow muzzle (0.16 HL) ending in a rounded nose pad.
HEAD = [  # (t, u top, u bottom, half width, bias)
    (-0.07, 0.09, -0.03, 0.07, 0.0),
    (0.00, 0.155, -0.13, 0.12, 0.0),
    (0.08, 0.175, -0.24, 0.145, -0.06),
    (0.18, 0.18, -0.305, 0.16, -0.12),
    (0.28, 0.175, -0.29, 0.165, -0.12),
    (0.38, 0.16, -0.235, 0.14, -0.08),
    (0.48, 0.145, -0.195, 0.11, -0.02),
    (0.60, 0.13, -0.165, 0.088, 0.02),
    (0.72, 0.12, -0.148, 0.078, 0.04),
    (0.82, 0.115, -0.14, 0.076, 0.06),
    (0.91, 0.10, -0.135, 0.08, 0.08),
    (0.97, 0.08, -0.125, 0.08, 0.06),
    (1.015, 0.045, -0.10, 0.062, 0.03),
    (1.04, 0.005, -0.06, 0.03, 0.0),
]
EYE_T, EYE_U = 0.30, 0.075        # big lateral eye under a bony rim, just in front of the horn roots
MOUTH = [(0.99, -0.07), (0.93, -0.08), (0.85, -0.085), (0.77, -0.085)]   # gape, front to corner


def head_pt(L, t, w=0.0, u=0.0):
    HL = L.s.head_len
    return L.hb + L.F * (t * HL) + Vector((w * HL, 0, 0)) + L.U * (u * HL)


def lofted_head(L):
    HL, o, F, U, X = L.s.head_len, L.hb, L.F, L.U, Vector((1, 0, 0))
    bm = bmesh.new()
    sides = 28
    rings = []
    for t, ut, ub, hw, bias in HEAD:
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - bias * sa) * (1.0 - 0.12 * max(0.0, sa) ** 2)
            ring.append(bm.verts.new(o + F * (t * HL) + X * (ca * w * HL) + U * ((uc + sa * hh) * HL)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def deer_neck_head(b, L):
    """The builder's neck, then this script's protoceratid head: bulging orbits under a bony brow,
    masseter cheeks over a deep jaw angle, a long narrow muzzle with a nasal swelling under the
    rostral horn, a rounded nose pad and lips, and long pointed ears set behind the horn roots."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    HL = s.head_len
    b.add(lofted_head(L), c)
    for sx in (-1, 1):
        # orbit bulging out of the skull side, and the supraorbital rim over it
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T, sx * 0.135, EYE_U)), (0.05 * HL, 0.075 * HL, 0.07 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.13, EYE_U + 0.06)), (0.035 * HL, 0.08 * HL, 0.025 * HL)), c)
        # masseter below and behind the eye over the deep mandible
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.22, sx * 0.10, -0.15)), (0.065 * HL, 0.14 * HL, 0.11 * HL)), c)
        # nostril wings on the nose pad
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.975, sx * 0.045, 0.02)), (0.035 * HL, 0.05 * HL, 0.04 * HL)), c)
        # upper-lip lobes
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.985, sx * 0.035, -0.065)), (0.045 * HL, 0.05 * HL, 0.045 * HL)), c)
    # nasal swelling where the rostral horn grows from the nasals
    b.add(nh.ellipsoid(tuple(head_pt(L, NOSE["t"] - 0.03, 0, 0.075)), (0.065 * HL, 0.10 * HL, 0.045 * HL)), c)
    # nape and throat latch: blend the poll and the jaw angle into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.0, 0, -0.02) + L.neck_dir * 0.03), (0.11 * HL, 0.12 * HL, 0.11 * HL)), c)
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.08, 0, -0.19) + L.neck_dir * 0.02), (0.11 * HL, 0.16 * HL, 0.13 * HL)), c)
    # chin / lower lip
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.93, 0, -0.125)), (0.06 * HL, 0.08 * HL, 0.04 * HL)), c)
    # ears: long, pointed, ~0.3 head length, set high behind the postorbital horns, up and outward
    e = 0.17
    for sx in (-1, 1):
        base = head_pt(L, 0.07, sx * 0.12, 0.12)
        tip = base + Vector((sx * e * 0.55, e * 0.35, e * 0.80))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.35)), tuple(base.lerp(tip, 0.75)), tuple(tip)],
                      [e * 0.19, e * 0.25, e * 0.17, 0.008], sides=12, scale_xy=(1.0, 0.55)), c)


def face_details(mb, L, surf):
    """Rostral horn, then crisp face marks: nostril commas, the gape, the lip cleft."""
    if not FEMALE:
        fork(mb, L, surf)
    X, F = Vector((1, 0, 0)), L.F
    dark = (0.08, 0.06, 0.05)
    axis = lambda t, u: head_pt(L, t, 0, u)  # noqa: E731
    for sx in (-1, 1):
        a, _ = surf.near(head_pt(L, 1.02, sx * 0.05, -0.01))
        bpt, _ = surf.near(head_pt(L, 1.0, sx * 0.02, 0.035))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.005, 0, 0))
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.004, 0.005, 0.0025], sides=8), (0.05, 0.04, 0.04))
        pts = []
        for t, u in MOUTH:
            hw = next(r[3] for r in HEAD if r[0] >= t)
            p, nrm = surf.near(head_pt(L, t, sx * hw, u))
            pts.append(p + nrm * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0035, 0.0045, 0.004, 0.0025], sides=6), dark)
    top, _ = surf.hit(axis(0.95, -0.03), tuple(F))
    low, _ = surf.hit(axis(0.95, -0.075), tuple(F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.0022, 0.0028], sides=6), dark)


def face_colour(co, n, c, s):
    """Anton / paleoalberca / pronghorn face: dark brown band from the forehead down the nose to a
    black nose pad, pale cheeks and eye ring, white lips and chin."""
    L = q.Layout(s)   # rebuilt from this call's own spec (rs under REST), not a stale cached one
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, w = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(d.x) / HL
    if t < -0.1 or t > 1.2 or abs(u) > 0.45:
        return c
    k = nh.smoothstep(0.02, 0.15, t)
    pale = (0.88, 0.83, 0.72)
    # pale cheeks and throat below the eye line
    c = nh.lerp(c, pale, 0.8 * k * nh.smoothstep(0.0, -0.10, u))
    cheek = max(0.0, 1.0 - ((t - 0.22) / 0.12) ** 2 - ((u + 0.06) / 0.09) ** 2)   # pale masseter patch
    c = nh.lerp(c, pale, 0.6 * cheek)
    # dark mask: down the front of the face, narrowing toward the nose
    band = nh.smoothstep(0.07, 0.04, w) * nh.smoothstep(0.02, 0.09, u + 0.03 * t)
    brow = max(0.0, 1.0 - ((t - EYE_T) / 0.10) ** 2 - ((u - EYE_U - 0.07) / 0.06) ** 2)
    c = nh.lerp(c, (0.24, 0.17, 0.12), min(1.0, 0.85 * band * nh.smoothstep(0.1, 0.3, t) + 0.5 * brow))
    nose = nh.smoothstep(0.93, 0.98, t) * nh.smoothstep(-0.07, -0.03, u)
    c = nh.lerp(c, (0.09, 0.07, 0.06), 0.9 * nose)
    lips = nh.smoothstep(0.86, 0.95, t) * nh.smoothstep(-0.06, -0.09, u)
    chin = nh.smoothstep(0.6, 0.85, t) * nh.smoothstep(-0.11, -0.13, u)
    ring = max(0.0, 1.0 - ((t - EYE_T) / 0.075) ** 2 - ((u - EYE_U) / 0.06) ** 2) * nh.smoothstep(0.10, 0.13, w)
    return nh.lerp(c, (0.92, 0.89, 0.82), min(1.0, max(lips, chin) * 0.9 + ring * 0.5))


SPEC = q.Spec(
    name=("SynthetocerasTricornatusFemaleRest" if REST else "SynthetocerasTricornatusFemale") if FEMALE
         else ("SynthetocerasTricornatusRest" if REST else "SynthetocerasTricornatus"),
    rest=REST,
    # Anton's skeletal (AMNH "Extreme Mammals"): withers 87-90 cm, belly about half-way down,
    # trunk (chest to buttock) ~1.25x withers height, stout cannon bones, deep barrel
    leg_f=0.50, leg_h=0.53, length=0.86, girth=(0.19, 0.25), belly=1.12,
    leg_r=(0.052, 0.054), leg_taper=0.5, foot="hoof", stride=0.12,
    neck_len=0.40, neck_angle=50, neck_r=(0.15, 0.10),
    # skull 46.5 cm (~0.52 withers): long, low, narrow-snouted
    head_len=0.50, head_r=(0.08, 0.09), snout_r=(0.038, 0.048), head_pitch=42, eye_t=EYE_T, eye_u=EYE_U / (0.09 / 0.50), eye_r=0.017,
    ears="none",
    tail_len=0.24, tail_r=0.03, tail_droop=0.8,
    # postorbital horns: from behind the orbits, swept out sideways then curving up and in (crescents)
    # (AMNH skull: tall crescents ~0.6 skull length, out from behind the orbits then up and in, tips facing;
    # female: short knobs only)
    horns=[dict(material="bone", t=0.24, s=sx * 0.10, u=0.17, len=0.09, r=0.024, dir=(sx * 0.8, 0.2, 0.8),
                tip=0.016, knob=0.017, color=HORN_COL) for sx in (-1, 1)] if FEMALE else
          [dict(material="bone", t=0.24, s=sx * 0.10, u=0.17, len=0.34, r=0.031, dir=(sx * 1.0, 0.25, 0.45),
                bend=(-sx * 1.15, -0.1, 1.0), tip=0.011, knob=0.014, color=HORN_COL) for sx in (-1, 1)],
    coat=(0.60, 0.42, 0.26), dark=(0.36, 0.25, 0.16), pale=(0.86, 0.81, 0.71), countershade=0.7,
    pattern=q.combine(q.lower_legs((0.80, 0.73, 0.60), z1=0.5, amount=0.55), face_colour),   # pale stockings (Anton)
    extra=barrel, extra_details=face_details,
    shag=0.0, voxel=0.015, max_tris=4600,
)

q.neck_head = deer_neck_head   # this process only; the shared builder is unchanged
q.leg_front = leg_front
q.leg_hind = leg_hind

if __name__ == "__main__":
    q.main(SPEC)

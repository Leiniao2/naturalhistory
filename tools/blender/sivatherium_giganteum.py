"""
Procedural Sivatherium giganteum (Pliocene - Early Pleistocene of the Indian
subcontinent) for map colonies.

A massive, okapi-like giraffid, among the heaviest ruminants ever: a deep,
heavy body with strong shoulders, a short thick neck, and on the broad skull
two pairs of ossicones - a pair of large, palmate, branching ones at the back
of the head (dark at the root, weathered pale toward the knobbed tines) and a
pair of small cones over the eyes. Plain brown coat with a
pale belly and paler lower legs. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

--rest: the lying-down pose (SivatheriumGiganteumRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py and
samotherium_boissieri.py for the mechanism); the head/ossicones (q.neck_head=sivatherium_neck_head,
extra_details=face_details/rear_ossicones) are placed through nh_neo_quad's own Layout, so they
settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/sivatherium_giganteum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/SivatheriumGiganteum.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


def rear_ossicones(mb, L, surf, t=0.12, side=0.11, u=0.30, length=0.36, width=0.27, r=0.042,
                   base=(0.27, 0.21, 0.16), tip=(0.80, 0.70, 0.54)):
    """The great rear ossicones (Iofrida 2022 skeletal; Abel 1919 skull, front view): from the back
    of the skull a stout stem runs out sideways and curves up, then widens into a flat blade whose
    broad face looks sideways (seen edge-on from the front, broad from the side), its upper rim
    broken into short blunt tines, the front and back tines the longest. Dark at the root,
    weathered pale toward the tines."""
    for sx in (-1, 1):
        o = Vector(L.h(t, sx * side, u))
        p, n = surf.near(o)
        o = p - n * r * 0.6
        out = Vector((sx * 0.95, 0.12, 0.22)).normalized()        # first leg of the stem: outward
        d = Vector((sx * 0.80, 0.22, 1.0)).normalized()           # the blade rises up and a little out and back
        bend = o + out * length * 0.30
        top = bend + d * length * 0.36
        part = nh.MeshBuilder()
        part.add(nh.tube([tuple(o - out * r), tuple(o + out * length * 0.15), tuple(bend), tuple(top)],
                         [r * 1.25, r * 1.1, r * 0.95, r * 0.8], sides=12), base)
        # blade plane: spanned by d and the fore-aft axis (orthogonalised)
        # twisted half-way between fore-aft and outward, so the blade reads broad both from the side
        # (Iofrida skeletal) and from the front (Abel's skull)
        w = Vector((sx * 0.75, 1.0, 0))
        w = (w - d * w.dot(d)).normalized()
        nrm = w.cross(d).normalized()
        rot = Matrix((w, d, nrm)).transposed()
        c = top + d * length * 0.10
        # the stem flattens and widens gradually into the blade (no stick-and-fan)
        for k in (0.25, 0.55, 0.85):
            qq = bend.lerp(top, k)
            part.add(nh.ellipsoid(tuple(qq), (r * (1.1 + 1.6 * k), length * 0.12, r * 0.75), rotation=rot), base)
        th = r * 0.40
        for along, across, a_r, l_r in ((-0.08, 0.0, 0.14, 0.16), (0.04, 0.0, 0.42, 0.20),
                                        (0.10, -0.26, 0.20, 0.16), (0.10, 0.26, 0.20, 0.16)):
            qq = c + d * (along * length) + w * (across * width / 0.55)
            part.add(nh.ellipsoid(tuple(qq), (width * a_r * 1.5, length * l_r, th), rotation=rot), base)
        # blunt tines along the upper rim; the outer (front and back) ones longest
        for a, ln in ((-1.15, 0.30), (-0.55, 0.22), (0.0, 0.20), (0.55, 0.22), (1.15, 0.30)):
            k = (d * math.cos(a) + w * math.sin(a) * 1.15).normalized()
            q0 = c + d * length * 0.10 + w * (math.sin(a) * width * 0.30)
            q1 = q0 + k * length * ln
            part.add(nh.tube([tuple(q0), tuple(q1)], [r * 0.62, r * 0.40], sides=8), base)
            part.add(nh.ellipsoid(tuple(q1), (r * 0.40,) * 3, subdivisions=2), base)
        fused = part.fuse(voxel=r * 0.16, smooth=4, max_tris=1500)
        mb.add(fused, nh.horn_gradient(o, top + d * length * 0.45, base, tip, start=0.35), alpha=nh.IVORY_ALPHA)


# ---------------------------------------------------------------- head and face
# The face is this script's own (sivatherium_neck_head, face_details), swapped in for the builder's
# generic tube head in this process only. Measured on the Abel (1919) and MEPAN skulls (front), the
# Harder paintings and the Warsaw / Iofrida restorations (side) and okapi head photos (soft parts):
# a short, deep, very broad skull, widest across the orbits; a flat, broad forehead between the
# small front ossicones; a short face that narrows only a little into a broad, deep, moose-like
# muzzle with a fleshy overhanging upper lip (the nasals are short and retracted); a deep jaw angle
# with heavy masseter cheeks; eyes high on the sides under a bony orbital rim; large okapi-like ears
# set low behind the eyes, under the rear ossicones.
# Rows: (t along the head axis from the occiput, top u, bottom u, half width, top-wide bias), in
# head lengths; u up, w sideways. bias < 0: the top of the section is wider (flat forehead over a
# narrower jaw); > 0: the bottom is wider.
HEAD = [
    (-0.04, 0.14, -0.20, 0.17, -0.05),
    (0.04, 0.21, -0.28, 0.21, -0.10),
    (0.14, 0.235, -0.35, 0.235, -0.16),
    (0.25, 0.235, -0.36, 0.245, -0.20),
    (0.34, 0.215, -0.33, 0.24, -0.22),
    (0.44, 0.18, -0.29, 0.205, -0.16),
    (0.55, 0.145, -0.26, 0.17, -0.08),
    (0.66, 0.12, -0.245, 0.155, -0.02),
    (0.77, 0.105, -0.24, 0.165, 0.02),
    (0.86, 0.11, -0.235, 0.175, 0.04),
    (0.94, 0.10, -0.225, 0.175, 0.04),
    (1.00, 0.065, -0.215, 0.155, 0.03),
    (1.045, 0.0, -0.19, 0.115, 0.0),
    (1.075, -0.05, -0.15, 0.06, 0.0),
]
EYE_T, EYE_U = 0.31, 0.085          # eye: a third of the way from the occiput, high on the side
MOUTH = [(1.04, -0.19), (0.97, -0.21), (0.88, -0.215), (0.79, -0.215), (0.71, -0.21)]   # gape, front to corner


def head_frame(L):
    return L.s.head_len, L.hb, L.F, L.U, Vector((1, 0, 0))


def head_pt(L, t, w=0.0, u=0.0):
    HL, o, F, U, X = head_frame(L)
    return o + F * (t * HL) + X * (w * HL) + U * (u * HL)


EAR_LEN = 0.46


def ear_axis(L, sx):
    """Ear root (low on the skull side behind the eye, under the ossicone stem) and its direction:
    out sideways, a little up and back, like an okapi's."""
    return head_pt(L, 0.17, sx * 0.21, 0.03), Vector((sx * 0.80, 0.25, 0.52)).normalized()


def head_loft(L):
    """Lofted skull and muzzle: egg sections that follow the measured rows."""
    HL, o, F, U, X = head_frame(L)
    bm = bmesh.new()
    sides = 32
    rings = []
    for t, ut, ub, hw, bias in HEAD:
        uc, hh = (ut + ub) / 2, (ut - ub) / 2
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - bias * sa) * (1.0 - 0.08 * max(0.0, sa) ** 4)
            # flatter forehead: pull the top of the section towards a plane
            uu = uc + hh * (sa if sa < 0 else sa ** 0.8)
            ring.append(bm.verts.new(o + F * (t * HL) + X * (ca * w * HL) + U * (uu * HL)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], d[j], d[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def sivatherium_neck_head(b, L):
    """The builder's neck (ending a little slimmer at the throat latch), then this script's head."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    HL = s.head_len
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.25))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(mid), tuple(n1 - L.F * 0.02)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1] * 0.86], sides=14,
                  scale_xy=(0.85, 1.0)), c)
    b.add(head_loft(L), c)
    for sx in (-1, 1):
        # orbit: the eye sits in a low bulge of the skull side under a bony supraorbital rim
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T, sx * 0.205, EYE_U - 0.005)), (0.05 * HL, 0.085 * HL, 0.075 * HL)), c)
        b.add(nh.ellipsoid(tuple(head_pt(L, EYE_T - 0.01, sx * 0.20, EYE_U + 0.07)),
                           (0.065 * HL, 0.11 * HL, 0.036 * HL)), c)
        # masseter cheek below and behind the eye, over the deep mandible
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.24, sx * 0.17, -0.17)), (0.08 * HL, 0.17 * HL, 0.13 * HL)), c)
        # zygomatic ridge running forward from under the eye
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.44, sx * 0.17, -0.04)), (0.035 * HL, 0.14 * HL, 0.04 * HL)), c)
        # fleshy upper lip lobes overhanging the lower lip (moose-like), either side of a shallow cleft
        b.add(nh.ellipsoid(tuple(head_pt(L, 1.02, sx * 0.07, -0.14)), (0.08 * HL, 0.08 * HL, 0.08 * HL)), c)
        # nostril wings on the top-front of the broad muzzle
        b.add(nh.ellipsoid(tuple(head_pt(L, 0.97, sx * 0.075, 0.01)), (0.05 * HL, 0.07 * HL, 0.045 * HL)), c)
    # nape and throat latch: blend the poll and the jaw angle smoothly into the neck
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.02, 0, 0.06) + L.neck_dir * 0.04), (0.16 * HL, 0.16 * HL, 0.15 * HL)), c)
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.02, 0, -0.20) + L.neck_dir * 0.05), (0.14 * HL, 0.16 * HL, 0.14 * HL)), c)
    # lower lip and chin: a rounded pad set back under the overhanging upper lip
    b.add(nh.ellipsoid(tuple(head_pt(L, 0.92, 0, -0.235)), (0.08 * HL, 0.09 * HL, 0.04 * HL)), c)
    # ears: broad okapi-like leaves, ~0.4 head long, set low behind the eyes under the rear
    # ossicones, held out sideways and a little up and back
    e = EAR_LEN * HL
    for sx in (-1, 1):
        base, d = ear_axis(L, sx)
        tip = base + d * e
        bend = base.lerp(tip, 0.55) + Vector((0, 0, 0.012))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.25)), tuple(bend), tuple(base.lerp(tip, 0.85)), tuple(tip)],
                      [e * 0.15, e * 0.25, e * 0.27, e * 0.17, 0.006], sides=12, scale_xy=(0.36, 1.0)), c)


def face_details(mb, L, surf):
    """Crisp face marks: nostril commas, the gape and the cleft of the upper lip."""
    HL, o, F, U, X = head_frame(L)
    dark = (0.10, 0.07, 0.06)
    axis = lambda t, u: head_pt(L, t, 0, u)  # noqa: E731
    for sx in (-1, 1):
        # nostril: a comma on the top-front of the muzzle, from low-outside to high-inside
        a, _ = surf.near(head_pt(L, 1.03, sx * 0.095, -0.03))
        bpt, _ = surf.near(head_pt(L, 1.0, sx * 0.04, 0.04))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.006, 0, 0))
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.005, 0.0065, 0.003], sides=8), (0.12, 0.09, 0.08))
        # gape along the side of the muzzle, under the overhanging upper lip
        pts = []
        for t, u in MOUTH:
            p, _n = surf.hit(axis(t, u), tuple(X * sx + F * 0.1))
            pts.append(p + (p - axis(t, u)).normalized() * 0.0005)
        mb.add(nh.tube([tuple(p) for p in pts], [0.004, 0.005, 0.005, 0.0045, 0.003], sides=6), dark)
    top, _ = surf.hit(axis(1.0, -0.10), tuple(F))
    low, _ = surf.hit(axis(1.0, -0.165), tuple(F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.003, 0.0035], sides=6), dark)
    rear_ossicones(mb, L, surf)


def face_colour(co, n, c, s):
    """Darker muzzle and nose, pale lips and chin, a little paler cheek (okapi-like, inferred)."""
    L = q.Layout(s)   # rebuilt from this call's own spec (rs under REST), not a stale cached one
    HL, o, F, U, X = head_frame(L)
    d = Vector(co) - o
    t, u, w = d.dot(F) / HL, d.dot(U) / HL, abs(d.x) / HL
    if t < -0.1 or t > 1.2 or abs(u) > 0.5 or w > 0.5:
        return c
    c = nh.lerp(c, (0.30, 0.22, 0.16), 0.55 * nh.smoothstep(0.80, 0.98, t) * nh.smoothstep(-0.12, 0.0, u))
    lips = nh.smoothstep(0.82, 0.95, t) * nh.smoothstep(-0.15, -0.20, u)
    chin = nh.smoothstep(0.70, 0.88, t) * nh.smoothstep(-0.21, -0.25, u)
    cheek = nh.smoothstep(0.10, 0.25, t) * (1 - nh.smoothstep(0.45, 0.6, t)) * nh.smoothstep(-0.05, -0.18, u) * \
        nh.smoothstep(0.10, 0.16, w)
    c = nh.lerp(c, (0.80, 0.72, 0.60), min(1.0, max(lips, chin) * 0.8 + cheek * 0.35))
    # ears: darker inside the forward-facing cup, dark-rimmed
    base, dd = ear_axis(L, 1 if co[0] > 0 else -1)
    r = Vector(co) - base
    along = r.dot(dd) / (EAR_LEN * HL)
    if 0.12 < along < 1.05 and (r - dd * r.dot(dd)).length < EAR_LEN * HL * 0.32:
        inner = nh.smoothstep(-0.1, 0.3, -n[1]) * nh.smoothstep(0.12, 0.3, along) * (1 - nh.smoothstep(0.8, 0.95, along))
        c = nh.lerp(c, (0.18, 0.12, 0.09), 0.9 * inner)
        c = nh.lerp(c, (0.20, 0.14, 0.10), 0.6 * nh.smoothstep(0.85, 1.0, along))
    return c


# Proportions from the Iofrida (2022) skeletal (1 m bar): nose-rump ~3.5 m, withers 2.25 m, rump 2.0 m,
# chest 1.05 m deep, ground-belly 1.25 m, head 0.75 m, neck short and rising ~45 deg. 1 unit ~ 1.85 m.
SPEC = q.Spec(
    name="SivatheriumGiganteumRest" if REST else "SivatheriumGiganteum",
    rest=REST,
    leg_f=0.73, leg_h=0.61, length=0.92, girth=(0.275, 0.29), belly=1.08,
    hump=0.28, hump_y=-0.40,
    leg_r=(0.105, 0.10), leg_taper=0.56, foot="hoof", foot_r=1.15, stride=0.13,
    neck_len=0.34, neck_angle=42, neck_r=(0.22, 0.15),
    head_len=0.44, head_r=(0.135, 0.14), snout_r=(0.075, 0.085), head_pitch=40, cranium=1.05,
    eye_t=EYE_T, eye_u=EYE_U / (0.14 / 0.44), eye_r=0.031, ears="none",
    tail_len=0.36, tail_r=0.028, tail_tuft=0.04, tail_droop=0.92,
    # the small cones over the eyes; the great palmate pair behind them is extra_details
    horns=[dict(t=0.33, s=sx * 0.12, u=0.22, len=0.08, r=0.026, dir=(sx * 0.45, -0.15, 1), tip=0.009, knob=0.012,
                color=(0.24, 0.19, 0.15), tip_color=(0.82, 0.72, 0.56)) for sx in (-1, 1)],
    extra_details=face_details,
    coat=(0.48, 0.35, 0.24), dark=(0.30, 0.21, 0.14), pale=(0.80, 0.72, 0.60),
    pattern=q.combine(q.lower_legs((0.78, 0.70, 0.58), z1=0.35, amount=0.7), face_colour), shag=0.0, voxel=0.018,
    max_tris=5900,
)

# species-specific head and legs (this process only; the shared builder is unchanged): the lofted
# giraffid legs of samotherium_boissieri.py (knee, hock with its point, long cannons, fetlock, cloven
# hooves) replace the builder's ellipsoid muscle blobs, which read as lumpy sticks
import samotherium_boissieri as samo  # noqa: E402
q.leg_front = samo.leg_front
q.leg_hind = samo.leg_hind
q.neck_head = sivatherium_neck_head

if __name__ == "__main__":
    q.main(SPEC)

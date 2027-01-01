"""
Procedural Hemiauchenia macrocephala (Late Miocene to Late Pleistocene, ~10.3
Ma-12 ka, North and Central America), the "large-headed llama", for map
colonies.

A big, long-legged lamine camelid, larger than a llama (~2.1 m head-body,
~1.3 m at the withers, head ~2 m up), with long robust limbs, a long neck held
up at ~60 degrees, a relatively large head, padded two-toed feet with small
nails, a humpless level back, a deep narrow chest and tucked flank, and a short
hanging tail. Coat inferred from the guanaco: tawny above, whitish belly and
inner legs, grey face, pale lips and chin. See
tools/dossiers/animals/hemiauchenia_macrocephala.md.

Built with nh_neo_quad.py (layout, eyes, tail, colouring) plus this script's
camelid parts, which the other camelids in this batch (oxydactylus_longipes.py,
poebrotherium_wilsoni.py) import: install(cfg) swaps in, for this process
only, a lofted camelid trunk (egg sections, deep chest, tucked flank, rounded
rump - stations measured on the Aepycamelus/guanaco restorations, scaled to
each species), slender camelid legs (free thigh, long cannon bones, low
carpus and hock) on pads or narrow two-toed hooves, a gently bowed neck and
the lofted camelid head of aepycamelus_giraffinus.py with ears, nostrils and
gape scaled to the head. Faces -Y, pivot on the ground.

--rest: the lying-down pose (HemiaucheniaMacrocephalaRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).
The camelid kit's trunk()/neck_head() (also used by oxydactylus_longipes.py/poebrotherium_wilsoni.py)
read the chest floor and neck/head anchor off s.leg_f and the builder's own Layout, so they settle
down with the rest of the body with no separate change; leg_front()/leg_hind() have no rest
equivalent, so REST falls back to nh_neo_quad's own generic fold.

Usage:
  blender --background --python tools/blender/hemiauchenia_macrocephala.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/HemiaucheniaMacrocephala.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
_default = dict(torso=q.torso, leg_front=q.leg_front, leg_hind=q.leg_hind, neck_head=q.neck_head)
import aepycamelus_giraffinus as ac  # noqa: E402 (lofted camelid head profile only)
q.torso, q.leg_front, q.leg_hind, q.neck_head = (_default["torso"], _default["leg_front"], _default["leg_hind"],
                                                  _default["neck_head"])

# ------------------------------------------------------------------ camelid kit (also used by the other camelids)

CAM = {}

# Trunk stations (u along the trunk -1 front .. 1 back; top / bottom as fractions of the trunk depth
# above the chest floor; half width as a fraction of the depth), from the Aepycamelus trunk (Harder and
# Tamura restorations) which matches guanaco/llama side photos: deep chest just behind the elbow,
# flank tucked up in front of the stifle, level back, rounded rump.
TRUNK_N = [
    (-0.995, 0.59, 0.34, 0.113),
    (-0.92, 0.79, 0.155, 0.211),
    (-0.80, 0.944, 0.042, 0.275),
    (-0.59, 1.0, 0.0, 0.303),
    (-0.31, 0.958, 0.014, 0.317),
    (-0.02, 0.915, 0.085, 0.317),
    (0.27, 0.901, 0.211, 0.289),
    (0.48, 0.915, 0.282, 0.275),
    (0.67, 0.901, 0.254, 0.268),
    (0.84, 0.817, 0.254, 0.239),
    (0.95, 0.662, 0.324, 0.176),
    (1.005, 0.507, 0.394, 0.085),
]


def _dims(s):
    D = s.girth[1] * 2.0           # trunk depth
    Zb = s.leg_f                   # chest floor
    half = s.length * 0.746        # half trunk length
    return D, Zb, half


def trunk(b, L):
    s = L.s
    c = q.colour_of(s, q.COAT)
    D, Zb, half = _dims(s)
    wf = CAM.get("width", 1.0)
    rise = CAM.get("rump_rise", 0.0)    # + = croup higher than the withers (fraction of depth)
    bm = bmesh.new()
    sides = 24
    rings = []
    for u, tr, br, hr in TRUNK_N:
        y = u * half
        k = (u + 1) * 0.5
        zt = Zb + D * (tr + rise * k)
        zb = Zb + D * (br + rise * k * 0.5)
        zc, hh = (zt + zb) / 2, (zt - zb) / 2
        hw = hr * D * wf
        ring = []
        for kk in range(sides):
            a = kk / sides * math.tau
            sa, ca = math.sin(a), math.cos(a)
            w = hw * (1.0 - 0.18 * max(0.0, sa) ** 1.5 + 0.04 * max(0.0, -sa))
            ring.append(bm.verts.new((ca * w, y, zc + sa * hh)))
        rings.append(ring)
    for a, d in zip(rings, rings[1:]):
        for kk in range(sides):
            j = (kk + 1) % sides
            bm.faces.new([a[kk], a[j], d[j], d[kk]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, c)


def _foot(b, L, foot, r):
    """Pads (lamines: a broad flat sole and two small nails) or narrow two-toed hooves (the early
    camelids Poebrotherium and Oxydactylus walked on hooves, not pads)."""
    s = L.s
    if CAM.get("feet", "pad") == "pad":
        pad = s.leg_col or s.pale
        c = foot + Vector((0, -r * 0.4, r * 0.48))
        b.add(nh.ellipsoid(tuple(c), (r * 1.45, r * 1.9, r * 0.6), subdivisions=3), pad)
        for sx in (-1, 1):
            tip = c + Vector((sx * r * 0.5, -r * 1.7, -r * 0.15))
            s._claws.append((tip, Vector((sx * 0.15, -1, -0.4)).normalized(), r * 0.85))
        return
    hc = q.colour_of(s, q.HOOFC)
    for sx in (-1, 1):
        root = foot + Vector((sx * r * 0.45, r * 0.1, r * 1.1))
        tip = foot + Vector((sx * r * 0.55, -r * 0.9, r * 0.12))
        b.add(nh.tube([tuple(root), tuple(root.lerp(tip, 0.5)), tuple(tip)], [r * 0.55, r * 0.5, r * 0.3], sides=10), hc)


def leg_front(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    D, Zb, half = _dims(s)
    k = s.leg_r[0] / 0.068
    sd = D / 0.71
    ys = L.ys
    foot = Vector((x, ys + stride, 0.0))
    top = Vector((x * 0.7, ys + 0.04 * sd, Zb + 0.73 * D))
    elbow = Vector((x * 1.02, ys + 0.12 * sd, Zb + 0.04 * D))
    carpus = Vector((x, ys + stride * 0.45 + 0.02 * sd, Zb * 0.65))
    fet = Vector((x, foot.y + 0.05 * k, Zb * 0.117))
    toe = Vector((x, foot.y - 0.03 * k, Zb * 0.042))
    b.add(nh.ellipsoid(tuple(top.lerp(elbow, 0.45) + Vector((0, 0.01 * sd, 0))), (0.10 * k, 0.14 * sd, 0.30 * sd)), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(carpus, 0.25)), (0.055 * k, 0.065 * k, (elbow - carpus).length * 0.30)), col)
    b.add(nh.tube([tuple(top), tuple(elbow), tuple(elbow.lerp(carpus, 0.5)), tuple(carpus), tuple(carpus.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [r * k for r in (0.10, 0.068, 0.046, 0.042, 0.031, 0.040, 0.034)], sides=12), col)
    _foot(b, L, foot, 0.05 * k)


def leg_hind(b, L, x, stride):
    s = L.s
    col = q.colour_of(s, q.COAT)
    D, Zb, half = _dims(s)
    k = s.leg_r[1] / 0.068
    sd = D / 0.71
    rise = CAM.get("rump_rise", 0.0) * D
    yh = L.yh
    foot = Vector((x, yh + stride * 0.9 - 0.04 * sd, 0.0))
    hip = Vector((x * 0.7, yh + 0.04 * sd, Zb + 0.73 * D + rise))
    stifle = Vector((x * 1.06, yh - 0.12 * sd + stride * 0.15, Zb + 0.03 * D + rise * 0.5))
    hock = Vector((x, yh + 0.12 * sd + stride * 0.55, Zb * 0.5))
    fet = Vector((x, foot.y + 0.05 * k, Zb * 0.117))
    toe = Vector((x, foot.y - 0.03 * k, Zb * 0.042))
    b.add(nh.ellipsoid(tuple(hip.lerp(stifle, 0.42) + Vector((0, 0.06 * sd, 0))), (0.11 * k, 0.18 * sd, 0.32 * sd)), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.28) + Vector((0, 0.015 * sd, 0))), (0.05 * k, 0.07 * k,
                                                                                     (stifle - hock).length * 0.30)), col)
    b.add(nh.tube([tuple(hip), tuple(stifle), tuple(stifle.lerp(hock, 0.5)), tuple(hock), tuple(hock.lerp(fet, 0.5)),
                   tuple(fet), tuple(toe)],
                  [r * k for r in (0.11, 0.066, 0.046, 0.042, 0.030, 0.040, 0.034)], sides=12), col)
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.022 * k, 0.02 * k))), (0.022 * k, 0.028 * k, 0.04 * k)), col)
    _foot(b, L, foot, 0.05 * k)


def neck_head(b, L):
    """A camelid neck (thick at the root, slim and slightly bowed forward below, the throat line
    straight), then the lofted camelid head of aepycamelus_giraffinus.py with its orbits, cheeks,
    split lip, nostril wings and leaf ears - every part scaled to this head."""
    s = L.s
    c = q.colour_of(s, q.COAT)
    n0, n1 = L.neck0, L.head0
    d = n1 - n0
    fwd = Vector((0, -1, 0))
    bow = CAM.get("neck_bow", 0.05) * s.neck_len
    p1 = n0 + d * 0.33 + fwd * bow
    p2 = n0 + d * 0.66 + fwd * bow * 0.6
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.5), tuple(p1), tuple(p2), tuple(n1)],
                  [s.neck_r[0], s.neck_r[0] * 0.72 + s.neck_r[1] * 0.28, s.neck_r[0] * 0.35 + s.neck_r[1] * 0.65,
                   s.neck_r[1]], sides=16, scale_xy=(0.80, 1.0)), c)
    # neck root: blends into the chest in front of the shoulders
    b.add(nh.ellipsoid(tuple(n0 + L.neck_dir * s.neck_len * 0.10 + Vector((0, 0, -s.neck_r[0] * 0.25))),
                       (s.neck_r[0] * 1.0, s.neck_r[0] * 1.2, s.neck_r[0] * 1.55)), c)
    HL = s.head_len
    hp = lambda t, w=0.0, u=0.0: ac.head_pt(L, t, w, u)   # noqa: E731
    b.add(ac.camel_head(L, c), c)
    ET, EU = ac.EYE_T, ac.EYE_U
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(hp(ET, sx * 0.15, EU)), (0.05 * HL, 0.08 * HL, 0.075 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(ET - 0.01, sx * 0.14, EU + 0.065)), (0.035 * HL, 0.08 * HL, 0.025 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(0.24, sx * 0.105, -0.17)), (0.07 * HL, 0.15 * HL, 0.12 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(0.99, sx * 0.045, -0.06)), (0.06 * HL, 0.065 * HL, 0.065 * HL)), c)
        b.add(nh.ellipsoid(tuple(hp(0.955, sx * 0.055, 0.04)), (0.04 * HL, 0.06 * HL, 0.04 * HL)), c)
    b.add(nh.ellipsoid(tuple(hp(-0.01, 0, 0.04) + L.neck_dir * 0.10 * HL), (0.12 * HL, 0.14 * HL, 0.13 * HL)), c)
    b.add(nh.ellipsoid(tuple(hp(0.06, 0, -0.20) + L.neck_dir * 0.04 * HL), (0.11 * HL, 0.16 * HL, 0.13 * HL)), c)
    b.add(nh.ellipsoid(tuple(hp(0.92, 0, -0.165)), (0.08 * HL, 0.10 * HL, 0.06 * HL)), c)
    # ears: leaf-shaped, CAM['ear'] head lengths long (guanaco ~0.4, llama ~0.5 with a curved tip),
    # set high behind the eyes, up and a little back and out
    e = CAM.get("ear", 0.40) * HL
    for sx in (-1, 1):
        base = hp(0.07, sx * 0.13, 0.15)
        tip = base + Vector((sx * e * 0.35, e * 0.30, e * 0.90))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.35)), tuple(base.lerp(tip, 0.75)), tuple(tip)],
                      [e * 0.20, e * 0.25, e * 0.16, e * 0.03], sides=12, scale_xy=(1.0, 0.40)),
              CAM.get("ear_col", c))


def face_details(mb, L, surf):
    """Slit nostrils, the gape and the cleft of the upper lip, sized to the head (the aepycamelus
    versions are in metres for its 0.48 m head)."""
    s = L.s
    HL = s.head_len
    k = HL / 0.48
    F, X = L.F, Vector((1, 0, 0))
    dark = (0.10, 0.07, 0.06)
    hp = lambda t, w=0.0, u=0.0: ac.head_pt(L, t, w, u)   # noqa: E731
    for sx in (-1, 1):
        a, _ = surf.near(hp(1.035, sx * 0.06, -0.005))
        bpt, _ = surf.near(hp(1.02, sx * 0.022, 0.05))
        mid = a.lerp(bpt, 0.5) + Vector((sx * 0.006 * k, 0, 0))
        mb.add(nh.tube([tuple(a), tuple(mid), tuple(bpt)], [0.0022 * k, 0.003 * k, 0.0014 * k], sides=8), (0.22, 0.16, 0.13))
        pts = []
        for t, u in ac.MOUTH:
            p, _n = surf.hit(hp(t, 0, u), tuple(X * sx + F * 0.15))
            pts.append(p + (p - hp(t, 0, u)).normalized() * 0.0005 * k)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0022 * k, 0.0028 * k, 0.0025 * k, 0.0016 * k], sides=6), dark)
    top, _ = surf.hit(hp(0.9, 0, -0.03), tuple(F))
    low, _ = surf.hit(hp(0.9, 0, -0.085), tuple(F))
    mb.add(nh.tube([tuple(top), tuple(low)], [0.0015 * k, 0.0018 * k], sides=6), dark)


def coat(co, n, c, s):
    """Camelid colouring: pale belly, inner legs and lower legs (CAM['legs']), a darker back
    (countershading does that), the face colour (CAM['face']) with pale lips and chin."""
    L = q.Layout(s)
    D, Zb, half = _dims(s)
    if CAM.get("belly"):
        line = Zb + D * CAM.get("belly_line", 0.0)     # the pale belly reaches up the lower flank
        if -half * 1.05 < co.y < half and co.z > Zb * 0.85:
            k = nh.smoothstep(-0.3, -0.75, n.z)
            if co.z > Zb + D * 0.02:     # the flank only, not the upper legs below the chest floor
                k = max(k, nh.smoothstep(line + D * 0.04, line - D * 0.04, co.z) * nh.smoothstep(Zb + D * 0.02, Zb + D * 0.08, co.z))
            c = nh.lerp(c, CAM["belly"], k)
        L0 = q.Layout(s)
        if CAM.get("throat") and co.z > Zb and co.y < L0.ys - s.girth[0] * 0.3:   # pale throat / front of the neck
            c = nh.lerp(c, CAM["belly"], CAM["throat"] * nh.smoothstep(-0.2, -0.6, n.y + n.z * 0.3))
        if co.z < Zb * 0.95 and co.x * n.x < 0 and abs(co.x) > s.girth[0] * 0.3:   # inner faces of the legs
            c = nh.lerp(c, CAM["belly"], 0.6 * nh.smoothstep(0.2, 0.7, abs(n.x)) * nh.smoothstep(Zb * 0.95, Zb * 0.8, co.z))
    if CAM.get("legs") and co.z < Zb * 0.55:
        c = nh.lerp(c, CAM["legs"], CAM.get("legs_amount", 0.6) * nh.smoothstep(Zb * 0.55, Zb * 0.35, co.z))
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    if -0.15 < t < 1.2 and abs(u) < 0.45 and abs(d.x) / HL < 0.4:
        if CAM.get("face"):
            c = nh.lerp(c, CAM["face"], 0.7 * nh.smoothstep(0.0, 0.2, t) * nh.smoothstep(-0.25, 0.0, u))
        lips = nh.smoothstep(0.80, 0.92, t) * nh.smoothstep(-0.02, -0.07, u)
        chin = nh.smoothstep(0.45, 0.75, t) * nh.smoothstep(-0.15, -0.21, u)
        c = nh.lerp(c, CAM.get("lip_col", (0.90, 0.86, 0.78)), min(1.0, max(lips, chin) * 0.85))
    return c


def install(cfg):
    """Use the camelid parts for this build (this process only)."""
    CAM.clear()
    CAM.update(cfg)
    q.torso, q.leg_front, q.leg_hind, q.neck_head = trunk, leg_front, leg_hind, neck_head


# ------------------------------------------------------------------ Hemiauchenia macrocephala

HEAD_LEN = 0.36
FACE = dict(feet="pad", width=1.15, rump_rise=0.03, neck_bow=0.03, ear=0.30, belly_line=0.28, throat=0.7,
            belly=(0.90, 0.85, 0.74), legs=(0.84, 0.76, 0.62), legs_amount=0.45,
            face=(0.46, 0.38, 0.31))

SPEC = q.Spec(
    name="HemiaucheniaMacrocephalaRest" if REST else "HemiaucheniaMacrocephala",
    rest=REST,
    leg_f=0.72, leg_h=0.74, length=0.92, girth=(0.17, 0.27),
    leg_r=(0.068, 0.072), leg_taper=0.6, foot="pillar", foot_r=0.75, stride=0.16,
    neck_len=0.80, neck_angle=72, neck_r=(0.14, 0.10),
    head_len=HEAD_LEN, head_r=(0.065, 0.075), snout_r=(0.042, 0.055), head_pitch=14, lips=0.0, jaw=0.0,
    eye_t=ac.EYE_T, eye_u=ac.EYE_U / (0.075 / HEAD_LEN), eye_r=0.017, ears="none",
    tail_len=0.26, tail_r=0.022, tail_tuft=0.015, tail_droop=0.88,
    coat=(0.70, 0.46, 0.25), dark=(0.58, 0.34, 0.17), pale=(0.90, 0.85, 0.74),
    leg_col=(0.84, 0.76, 0.62), hoof_col=(0.20, 0.16, 0.13), countershade=0.7,
    pattern=coat, extra_details=face_details, voxel=0.013, max_tris=5600,
)

if __name__ == "__main__":
    install(FACE)
    q.main(SPEC)

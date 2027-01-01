"""
Procedural Enhydriodon dikikae (Early Pliocene of Ethiopia, about 3.5 million
years ago) for map colonies: a giant otter about the size of a lion (perhaps
200 kg), the largest otter known.

A heavy, wolverine-to-bear-like otter: a long, thick body on short, strong
legs with broad webbed paws, a short thick neck, a broad, blunt, flat-topped
head with small ears and a powerful, deep muzzle with big crushing cheek
teeth, and a long, thick, tapering tail. Dense dark chocolate-brown fur with a
paler cream throat. Built with nh_neo_quad.py; the builder's ungulate-style neck
and head are replaced here (otter_neck_head) by an otter head - broad, flat-topped,
short blunt muzzle with whisker pads, low round ears - on a thick sloping neck,
and the thin builder tail is wrapped in a muscular otter tail cone. Proportions
follow the Grohe et al. 2022 Enhydriodon restoration and living Aonyx/Lutra/
Pteronura photos (tools/dossiers/animals/enhydriodon_dikikae.md).
Faces -Y, pivot on the ground.

--rest: the lying-down pose (EnhydriodonDikikaeRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
the otter head/tail (otter_neck_head, otter_extra) are placed through nh_neo_quad's own Layout, so
they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/enhydriodon_dikikae.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/EnhydriodonDikikae.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


def otter_extra(b, L):
    """An otter tail: starts nearly as thick as the hips and tapers to a point (otter tails
    are muscular cones, not thin ropes)."""
    s = L.s
    c = s.coat
    # tail: a muscular cone from the rump
    gy, gz = s.girth
    root = Vector((0, L.yh + gy * 0.2, L.zh + gz * 0.15))
    pts, rad = [], []
    n = 7
    for i in range(n + 1):
        t = i / n
        y = root.y + s.tail_len * 1.02 * t
        z = root.z - s.tail_len * (0.10 * t + 0.32 * t * t) * s.tail_droop * 2.2
        pts.append((0, y, z))
        rad.append(max(0.008, gz * 0.80 * (1 - t) ** 0.85))
    b.add(nh.tube(pts, rad, sides=16, scale_xy=(1.12, 0.82)), c)
    # muscle sheaths: the upper arm and thigh sit inside the body skin (otters, bears), so the
    # trunk runs down into the legs instead of the legs hanging off it as separate pillars
    for y, z, sy in ((L.ys + gy * 0.10, L.zf - gz * 0.55, 0.17), (L.yh - gy * 0.15, L.zh - gz * 0.50, 0.19)):
        b.add(nh.ellipsoid((0, y, z), (gy * 0.98, s.length * sy, gz * 0.80), subdivisions=3), c)


def otter_neck_head(b, L):
    """Replaces the builder's ungulate-style neck and head (nh_neo_quad.neck_head) for this
    species with an otter head (face rework after Aonyx/Pteronura/Lutra face photos and the
    short, broad Enhydriodon skull): a thick neck that runs into the head with no notch; a broad,
    flat-topped cranium whose top line slopes straight down to the nose (no stop); a short, broad
    muzzle about a third of the head; big whisker pads flaring sideways under the nose; a small
    dark nose pad on the front of the muzzle (not a ball); a receding pale chin; heavy cheeks
    (the crushing bite). Eyes (builder) sit high and forward, just behind the muzzle; the small
    round ears are crisp parts (otter_ears) low on the back of the head. Uses the builder's head
    axis (L.h): t along the head, s sideways and u up, in head lengths."""
    s = L.s
    c = s.coat
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    h = L.h
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5 + Vector((0, 0, s.neck_r[1] * 0.15))
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.6), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=18, scale_xy=(1.0, 0.92)), c)
    # throat swelling under the neck into the chest
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.35) + Vector((0, 0, -s.neck_r[0] * 0.3))),
                       (s.neck_r[0] * 0.8, s.neck_len * 0.5, s.neck_r[0] * 0.6), subdivisions=3), c)
    ux, uz = hr[0] / HL, hr[1] / HL
    # nape: fills the step between the neck and the back of the skull
    b.add(nh.ellipsoid(h(0.02, 0, -uz * 0.12), (hr[0] * 0.92, HL * 0.30, hr[1] * 0.80), subdivisions=3), c)
    # broad, flat-topped cranium (wider than high)
    b.add(nh.ellipsoid(h(0.30, 0, -uz * 0.05), (hr[0], HL * 0.40, hr[1] * 0.70), subdivisions=3), c)
    # forehead-to-nose bridge: keeps the top line straight and sloping, no stop
    b.add(nh.ellipsoid(h(0.55, 0, -uz * 0.04), (hr[0] * 0.80, HL * 0.28, hr[1] * 0.58), subdivisions=3), c)
    # cheeks (masseters): the head is widest here, just below and behind the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.40, sx * ux * 0.52, -uz * 0.24), (hr[0] * 0.50, HL * 0.22, hr[1] * 0.46),
                           subdivisions=3), c)
    # short, broad muzzle
    b.add(nh.ellipsoid(h(0.77, 0, -uz * 0.06), (sr[0] * 0.92, HL * 0.22, sr[1] * 0.60), subdivisions=3), c)
    # whisker pads: broad puffs flaring to the sides under the nose
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.81, sx * sr[0] / HL * 0.54, -uz * 0.20), (sr[0] * 0.56, HL * 0.13, sr[1] * 0.36),
                           subdivisions=3), c)
    # small nose pad on the front of the muzzle, slightly above the pads
    b.add(nh.ellipsoid(h(0.96, 0, uz * 0.02), (sr[0] * 0.38, HL * 0.05, sr[1] * 0.32), subdivisions=3), c)
    # under-jaw to throat: a straight jaw line back to the neck (no jowls)
    b.add(nh.ellipsoid(h(0.25, 0, -uz * 0.42), (hr[0] * 0.62, HL * 0.30, hr[1] * 0.40), subdivisions=3), c)
    # lower jaw and receding chin
    b.add(nh.ellipsoid(h(0.56, 0, -uz * 0.42), (sr[0] * 0.62, HL * 0.22, sr[1] * 0.32), subdivisions=3), c)


def otter_ears(mb, L, surf):
    """Small, rounded ears low on the back of the head, standing a little off the skin (fused,
    they vanished into the voxel skin)."""
    s = L.s
    HL = s.head_len
    e = s.ear_size
    for sx in (-1, 1):
        o = Vector(L.h(0.16, 0, -s.head_r[1] / HL * 0.05))
        p, n = surf.hit(o, (sx, 0.10, 0.22))
        cen = p + n * e * 0.15
        mb.add(nh.ellipsoid(tuple(cen), (e * 0.22, e * 0.34, e * 0.38), subdivisions=2), s.coat)
        mb.add(nh.ellipsoid(tuple(cen + n * e * 0.10 + Vector((0, -e * 0.10, 0))), (e * 0.13, e * 0.10, e * 0.22),
                            subdivisions=2), nh.lerp(s.coat, s.dark, 0.3))
    # crisp, broad, dark nose pad (rhinarium) on the front of the muzzle (Aonyx face photos), set
    # into the skin rather than painted as a smudge
    sr = s.snout_r
    o = Vector(L.h(0.80, 0, s.head_r[1] / HL * 0.04))
    p, n = surf.hit(o, tuple(L.F))
    mb.add(nh.ellipsoid(tuple(p - n * sr[1] * 0.05), (sr[0] * 0.40, sr[1] * 0.16, sr[1] * 0.30), subdivisions=3,
                        deform=lambda v: 1.0 - 0.22 * max(0.0, -v.z)), (0.05, 0.04, 0.035))


q.neck_head = otter_neck_head


def otter_colour(co, n, c, s):
    L = q.Layout(s)
    HL = s.head_len
    # pale cream throat, chin and lips
    if co.y < L.ys - s.girth[0] * 0.3 and n.z < -0.15 and co.z > L.zf - s.girth[1] * 0.3:
        c = nh.lerp(c, (0.70, 0.62, 0.50), 0.75 * nh.smoothstep(-0.15, -0.55, n.z))
    # pale lips, lower cheeks and chin (Aonyx/Lutra face pattern): below the mouth-corner line
    d = co - L.hb
    t, u = d.dot(L.F) / HL, d.dot(L.U) / HL
    uz = s.head_r[1] / HL
    if t > 0.12:
        # the whole lower face (upper lips, cheeks below the eye line, chin) is pale in Aonyx
        c = nh.lerp(c, (0.70, 0.62, 0.50), 0.85 * nh.smoothstep(uz * 0.02, -uz * 0.16, u) * nh.smoothstep(0.12, 0.30, t))
    # dark leathery nose pad at the muzzle tip
    tip = Vector(L.h(1.0, 0, s.head_r[1] / HL * 0.02))
    d = (co - tip).length
    if d < s.snout_r[0] * 0.42 and n.dot(L.F) > 0.35:
        c = nh.lerp(c, (0.07, 0.05, 0.045), nh.smoothstep(s.snout_r[0] * 0.42, s.snout_r[0] * 0.28, d))
    # darker paws and lower legs
    if co.z < min(s.leg_f, s.leg_h) * 0.45:
        c = nh.lerp(c, s.dark, 0.6)
    return c


SPEC = q.Spec(
    name="EnhydriodonDikikaeRest" if REST else "EnhydriodonDikikae",
    rest=REST,
    # a heavy, bear-sized but still otter-shaped body: long, round in section, hips a little
    # higher than the shoulders (the arched otter back), legs short but longer than a river
    # otter's (it walked on land a lot)
    leg_f=0.36, leg_h=0.39, length=1.00, girth=(0.24, 0.225), belly=1.12,
    leg_r=(0.078, 0.085), leg_taper=0.62, hump=0.16, hump_y=0.15, foot="plantigrade", foot_r=1.15, stride=0.12,
    neck_len=0.32, neck_angle=16, neck_r=(0.165, 0.14),
    # short, broad, flat-topped head with a blunt, wide muzzle (skull 25 cm, non-prognathic snout)
    head_len=0.30, head_r=(0.16, 0.122), snout_r=(0.108, 0.078), head_pitch=10, jaw=1.0, cranium=1.0,
    eye_t=0.58, eye_u=0.30, eye_r=0.025,
    ears="round", ear_size=0.055,
    tail_len=0.78, tail_r=0.03, tail_droop=0.26, tail_relax=0.0,
    coat=(0.30, 0.21, 0.14), dark=(0.15, 0.10, 0.07), pale=(0.55, 0.45, 0.34), countershade=0.45,
    pattern=otter_colour, shag=0.0015, voxel=0.017, max_tris=6500,
    extra=otter_extra, extra_details=otter_ears,
)

if __name__ == "__main__":
    q.main(SPEC)

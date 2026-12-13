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

Usage:
  blender --background --python tools/blender/enhydriodon_dikikae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EnhydriodonDikikae.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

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
        rad.append(max(0.008, gz * 0.80 * (1 - t) ** 1.15))
    b.add(nh.tube(pts, rad, sides=16, scale_xy=(1.12, 0.82)), c)


def otter_neck_head(b, L):
    """Replaces the builder's ungulate-style neck and head (nh_neo_quad.neck_head) for this
    species: a thick, short otter neck about as wide as the head, and a broad, flat-topped
    otter head - wide cranium, short blunt muzzle with puffy whisker pads, a big dark nose pad,
    a shallow chin, and small round ears set low on the sides behind the eyes. Uses the same
    head axis (L.h) as the builder, so the builder's eyes land on it."""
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
    # broad, flat cranium
    b.add(nh.ellipsoid(h(0.30), (hr[0], HL * 0.34, hr[1]), subdivisions=3), c)
    # cheeks (masseters for the crushing bite): the head is widest here
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.40, sx * hr[0] / HL * 0.5, -hr[1] / HL * 0.45), (hr[0] * 0.55, HL * 0.22, hr[1] * 0.7),
                           subdivisions=3), c)
    # short, broad, blunt muzzle, its top line nearly straight from the forehead
    b.add(nh.ellipsoid(h(0.70, 0, -hr[1] / HL * 0.25), (sr[0], HL * 0.30, sr[1]), subdivisions=3), c)
    # whisker pads
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.82, sx * sr[0] / HL * 0.5, -hr[1] / HL * 0.42), (sr[0] * 0.52, HL * 0.15, sr[1] * 0.55),
                           subdivisions=3), c)
    # nose pad
    b.add(nh.ellipsoid(h(0.95, 0, -hr[1] / HL * 0.2), (sr[0] * 0.55, HL * 0.08, sr[1] * 0.55), subdivisions=3), c)
    # lower jaw / chin
    b.add(nh.ellipsoid(h(0.55, 0, -hr[1] / HL * 0.75), (sr[0] * 0.78, HL * 0.30, sr[1] * 0.5), subdivisions=3), c)
    # small round ears, low on the sides of the head
    e = s.ear_size
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.16, sx * hr[0] / HL * 0.95, hr[1] / HL * 0.25), (e * 0.25, e * 0.3, e * 0.36),
                           subdivisions=2), c)


q.neck_head = otter_neck_head


def otter_colour(co, n, c, s):
    L = q.Layout(s)
    HL = s.head_len
    # pale cream throat, chin and lips
    if co.y < L.ys - s.girth[0] * 0.3 and n.z < -0.15 and co.z > L.zf - s.girth[1] * 0.3:
        c = nh.lerp(c, (0.70, 0.62, 0.50), 0.75 * nh.smoothstep(-0.15, -0.55, n.z))
    # dark leathery nose pad at the muzzle tip
    tip = Vector(L.h(1.0, 0, 0.02))
    d = (co - tip).length
    if d < s.snout_r[0] * 0.75 and n.dot(L.F) > 0.2:
        c = nh.lerp(c, (0.07, 0.05, 0.045), nh.smoothstep(s.snout_r[0] * 0.75, s.snout_r[0] * 0.45, d))
    # darker paws and lower legs
    if co.z < min(s.leg_f, s.leg_h) * 0.45:
        c = nh.lerp(c, s.dark, 0.6)
    return c


SPEC = q.Spec(
    name="EnhydriodonDikikae",
    # a heavy, bear-sized but still otter-shaped body: long, round in section, hips a little
    # higher than the shoulders (the arched otter back), legs short but longer than a river
    # otter's (it walked on land a lot)
    leg_f=0.36, leg_h=0.39, length=1.00, girth=(0.24, 0.225), belly=1.12,
    leg_r=(0.078, 0.085), leg_taper=0.72, foot="plantigrade", foot_r=1.15, stride=0.12,
    neck_len=0.36, neck_angle=30, neck_r=(0.165, 0.14),
    # short, broad, flat-topped head with a blunt, wide muzzle (skull 25 cm, non-prognathic snout)
    head_len=0.30, head_r=(0.16, 0.122), snout_r=(0.108, 0.078), head_pitch=10, jaw=1.0, cranium=1.0,
    eye_t=0.52, eye_u=0.50, eye_r=0.02,
    ears="round", ear_size=0.045,
    tail_len=0.78, tail_r=0.03, tail_droop=0.16,
    coat=(0.30, 0.21, 0.14), dark=(0.15, 0.10, 0.07), pale=(0.55, 0.45, 0.34), countershade=0.45,
    pattern=otter_colour, shag=0.0015, voxel=0.017, max_tris=6500,
    extra=otter_extra,
)

if __name__ == "__main__":
    q.main(SPEC)

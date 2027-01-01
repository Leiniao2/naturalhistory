"""
Procedural honey badger / ratel (Mellivora capensis, living, Africa to India)
for map colonies.

A stocky, low, broad-bodied mustelid about 70-80 cm long: short, powerful legs,
long curved claws on the front feet for digging, a small broad head with tiny
ears and small eyes and a short tail. The famous colouring: jet-black legs,
belly, face and tail, and a broad silvery-white to grey mantle from the crown
over the back to the tail root. Its thick, loose skin lets it twist round and
bite back when seized. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (MellivoraCapensisRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own head (q.neck_head=badger_neck_head) is placed through nh_neo_quad's own Layout,
so it settles down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/mellivora_capensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MellivoraCapensis.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


def mantle(co, n, c, s):
    """Silver-grey cape from the crown over the back to the tail root; black face, legs, belly and tail."""
    L = q.Layout(s)
    body_line = L.axis_z(L.ys) - s.girth[1] * 0.05
    head_line = L.h(s.eye_t)[2] + s.head_r[1] * 0.35       # just above the eyes
    y_head = L.h(s.eye_t)[1]
    t = nh.smoothstep(y_head, L.ys, co.y)
    line = head_line + (body_line - head_line) * t
    if co.y > L.ys:
        line = L.axis_z(co.y) - s.girth[1] * 0.05
    k = nh.smoothstep(line - 0.02, line + 0.03, co.z)
    if co.y < y_head - s.head_len * 0.1:                  # muzzle black
        k = 0.0
    if co.y > L.yh + s.girth[0] * 0.9:                    # tail black beyond the root
        k *= nh.smoothstep(L.yh + s.girth[0] * 1.3, L.yh + s.girth[0] * 0.9, co.y)
    black = (0.05, 0.05, 0.05)
    silver = (0.56, 0.55, 0.51)   # renders as the grizzled grey-white cape (0.82 read as blue-white)
    return nh.lerp(black, silver, k)


def badger_neck_head(b, L):
    """Replaces the builder's ungulate-style neck and head for this species (re-audit 2026-12-28,
    after iNaturalist face photos): a thick short neck running straight into a small, broad,
    wedge-shaped head carried low, in line with the back; a flat-topped cranium (the white
    crown) sloping evenly to a short, blunt, tapering muzzle with no stop and no bulb; broad
    cheeks; no external ears to speak of. Head axis from the builder (L.h: t along, s sideways,
    u up, in head lengths)."""
    s = L.s
    c = s.coat
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    h = L.h
    n0, n1 = L.neck0, L.head0
    mid = (n0 + n1) * 0.5
    b.add(nh.tube([tuple(n0 - L.neck_dir * s.neck_r[0] * 0.6), tuple(mid), tuple(n1)],
                  [s.neck_r[0], (s.neck_r[0] + s.neck_r[1]) * 0.5, s.neck_r[1]], sides=18, scale_xy=(1.0, 0.88)), c)
    uz = hr[1] / HL
    # nape: no step between the neck and the back of the skull
    b.add(nh.ellipsoid(h(0.05, 0, -uz * 0.10), (hr[0] * 0.95, HL * 0.32, hr[1] * 0.85), subdivisions=3), c)
    # broad, flat-topped cranium
    b.add(nh.ellipsoid(h(0.32, 0, -uz * 0.05), (hr[0], HL * 0.38, hr[1] * 0.78), subdivisions=3), c)
    # cheeks: the head is widest here, below and behind the eyes
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(0.42, sx * hr[0] / HL * 0.45, -uz * 0.30), (hr[0] * 0.50, HL * 0.24, hr[1] * 0.50),
                           subdivisions=3), c)
    # forehead-to-nose bridge and the tapering muzzle: a straight, sloping top line
    b.add(nh.ellipsoid(h(0.60, 0, -uz * 0.12), (hr[0] * 0.70, HL * 0.26, hr[1] * 0.62), subdivisions=3), c)
    b.add(nh.ellipsoid(h(0.80, 0, -uz * 0.22), (sr[0] * 1.15, HL * 0.20, sr[1] * 1.05), subdivisions=3), c)
    # lower jaw and chin
    b.add(nh.ellipsoid(h(0.50, 0, -uz * 0.55), (hr[0] * 0.55, HL * 0.32, hr[1] * 0.35), subdivisions=3), c)


def badger_details(mb, L, surf):
    """Dark, slightly glossy nose pad on the blunt muzzle tip."""
    s = L.s
    HL = s.head_len
    sr = s.snout_r
    o = Vector(L.h(0.78, 0, -s.head_r[1] / HL * 0.18))
    p, n = surf.hit(o, tuple(L.F))
    mb.add(nh.ellipsoid(tuple(p - n * sr[1] * 0.10), (sr[0] * 0.62, sr[1] * 0.28, sr[1] * 0.45), subdivisions=3),
           (0.02, 0.02, 0.02))


q.neck_head = badger_neck_head


SPEC = q.Spec(
    name="MellivoraCapensisRest" if REST else "MellivoraCapensis",
    rest=REST,
    leg_f=0.165, leg_h=0.175, length=0.80, girth=(0.215, 0.19), belly=1.0, hump=0.22, hump_y=0.05,   # back arched over the loins
    leg_r=(0.070, 0.070), leg_taper=0.70, foot="plantigrade", foot_r=0.95, stride=0.10,
    neck_len=0.15, neck_angle=14, neck_r=(0.15, 0.13),
    head_len=0.25, head_r=(0.135, 0.11), snout_r=(0.055, 0.048), head_pitch=12, jaw=0.8, eye_t=0.45, eye_r=0.016,   # short broad head, blunt muzzle
    ears="none",
    tail_len=0.30, tail_r=0.05, tail_droop=0.35,
    coat=(0.06, 0.06, 0.06), dark=(0.04, 0.04, 0.04), pale=(0.08, 0.08, 0.08), countershade=0.0,
    extra_details=badger_details,
    pattern=mantle, shag=0.006, voxel=0.015, max_tris=3700,  # x2.6 in the builder -> ~9.6k body tris
)

if __name__ == "__main__":
    q.main(SPEC)

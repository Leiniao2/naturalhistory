"""
Procedural Pyrotherium romeroi (Patagonia and Bolivia, late Oligocene, ~29-24 Ma) for map colonies. Built with nh_pal_quad.py.

A large South American hoofed mammal about 3 m long, an elephant look-alike from an
unrelated, now extinct lineage (the pyrotheres). Heavy barrel body on pillar-like legs, a
short trunk, and two pairs of forward-pointing, flattened incisor tusks (two above, two
below) used to strip and cut tough plants; its cheek teeth had sharp cross-crests. Skin:
grey (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pyrotherium_romeroi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PyrotheriumRomeroi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

IVORY = (0.86, 0.82, 0.70)

REST = "--rest" in sys.argv   # lying-down pose (PyrotheriumRomeroiRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="PyrotheriumRomeroiRest" if REST else "PyrotheriumRomeroi",
    rest=REST,
    length=1.05, shoulder=0.9, hip=0.86, width=0.27, depth=0.29, belly=1.12,
    fore_r=0.09, hind_r=0.1, shin=0.85, foot="pad", foot_r=0.09, hock=0.0, stride=0.07,
    neck_len=0.14, neck_angle=12, neck_r=0.18,
    head_len=0.46, head_w=0.44, head_h=0.5, snout=0.45, snout_r=(0.34, 0.26), snout_tilt=24, head_tilt=8, jaw=1.0, jaw_r=0.24,
    ear=0.25, ear_shape="round", ear_angle=40, eye=0.055, eye_pos=(0.34, -0.2, 0.14),
    tail_len=0.25, tail_r=0.035, tail_angle=-65, tail_tuft=0.03,
    horns=[
        Horn(base=(0.11, -0.64, -0.42), direction=(0.08, -1, -0.45), length=0.34, radius=0.065, flat=1.7, color=IVORY),
        Horn(base=(0.07, -0.62, -0.62), direction=(0.06, -1, 0.3), length=0.26, radius=0.05, flat=1.7, color=IVORY),
    ],
    coat=(0.48, 0.46, 0.43), back=(0.38, 0.36, 0.34), pale=(0.58, 0.55, 0.51), pale_amt=0.6, skin=0.25, fur=0.2,
    voxel=0.015, max_tris=15000, ground=(0.50, 0.47, 0.32),
    # face pass 2026-12-14 (nh_pal_quad opt-in face params; Bogdanov and Deseado restorations, skulls;
    # proboscidean-like face): small deep eyes under a heavy brow on a domed forehead, a short
    # drooping proboscis with a disc tip and front nostrils (species script), lips under it, cupped
    # round ears
    eye_style="set", eye_sink=0.45, lid=0.25, iris=(0.15, 0.1, 0.06), brow=0.7, cheek=0.1,
    lip=0.012, lip_r=0.05, lip_corner=0.0, face_res=1, ear_cup=0.35, ear_w=0.7, ear_turn=15,
)


def trunk(b, L):
    k = SPEC.head_len
    p0 = L.h(*Vector(L.snout_pt(0.7)))
    tip = Vector(L.snout_pt(1.0))
    pts = [p0, L.h(tip.x, tip.y - 0.08, tip.z - 0.02), L.h(tip.x, tip.y - 0.13, tip.z - 0.12),
           L.h(tip.x, tip.y - 0.15, tip.z - 0.22)]
    b.add(nh.tube(pts, [0.2 * k, 0.17 * k, 0.15 * k, 0.14 * k], sides=14), SPEC.coat)   # short drooping trunk
    # face: the trunk ends in a flared disc facing forward-down; domed forehead; chin between the tusks
    t = trunk_tip(L)
    b.add(nh.ellipsoid(L.h(*t), (0.15 * k, 0.08 * k, 0.13 * k), rotation=_tip_rot()), SPEC.coat)
    b.add(nh.ellipsoid(L.h(0, -0.08, 0.26), (0.3 * k, 0.3 * k, 0.14 * k)), SPEC.coat)
    b.add(nh.ellipsoid(L.h(0, -0.58, -0.52), (0.12 * k, 0.12 * k, 0.09 * k)), SPEC.coat)
    columnar_legs(b, L)


def trunk_tip(L):
    """Head-local centre of the trunk's tip disc."""
    tip = Vector(L.snout_pt(1.0))
    return Vector((0, tip.y - 0.17, tip.z - 0.26))


def _tip_rot():
    """The tip disc faces forward and down at 45 degrees (head-local, before the head pitch)."""
    from mathutils import Matrix
    return Matrix.Rotation(math.radians(-45), 3, "X")


def nostrils(mb, L, surf):
    """Two dark nostril openings on the face of the trunk's tip disc."""
    k = SPEC.head_len
    n = Vector((0, -0.707, -0.707))
    for sx in (-1, 1):
        p = trunk_tip(L) + n * 0.08 + Vector((sx * 0.05, 0, 0))
        mb.add(nh.ellipsoid(L.h(*p), (0.025 * k, 0.025 * k, 0.03 * k)), (0.04, 0.03, 0.03))


def columnar_legs(b, L):
    """Graviportal pillar legs: smooth tubes over the builder's joints (no knee lumps)."""
    if L.s.rest:
        _columnar_legs_rest(b, L)
        return
    s, c, d = L.s, L.s.coat, L.s.depth
    w0 = s.width * 0.78
    for x, st in ((-w0, -s.stride), (w0, s.stride)):
        r = s.fore_r
        top = L.sh + Vector((x * 0.75, -d * 0.15, -d * 0.1))
        elbow = Vector((x, L.sh.y + d * 0.1, L.sh.z - d * 0.85))
        foot = Vector((x * 1.02, L.sh.y - 0.02 + st, s.foot_r * 1.4))
        b.add(nh.tube([tuple(top), tuple(elbow), tuple(foot)], [r * 1.45, r * 1.15, r * 0.95], sides=16), c)
    for x, st in ((-w0 * 1.05, s.stride), (w0 * 1.05, -s.stride)):
        r = s.hind_r
        top = L.hp + Vector((x * 0.8, 0.0, -d * 0.15))
        knee = Vector((x * 1.04, L.hp.y - d * 0.25, L.hp.z - d * 0.95))
        foot = Vector((x * 1.02, L.hp.y + 0.03 + st, s.foot_r * 1.4))
        b.add(nh.tube([tuple(top), tuple(knee), tuple(foot)], [r * 1.45, r * 1.12, r * 0.92], sides=16), c)


def _columnar_legs_rest(b, L):
    """REST: the same smooth pillar tube, following nh_pal_quad.leg_rest()'s folded-forward
    top/elbow-or-knee/foot geometry instead of the standing leg's joints."""
    s, c, d = L.s, L.s.coat, L.s.depth
    w0 = s.width * 0.78
    for x in (-w0, w0):
        r = s.fore_r
        top = L.sh + Vector((x * 0.75, -d * 0.15, -d * 0.1))
        reach = s.length * 0.22
        elbow = top + Vector((0, -reach * 0.4, -d * 0.35))
        foot = Vector((x, top.y - reach, s.foot_r * 1.4))
        b.add(nh.tube([tuple(top), tuple(elbow), tuple(foot)], [r * 1.45, r * 1.15, r * 0.95], sides=16), c)
    for x in (-w0 * 1.05, w0 * 1.05):
        r = s.hind_r
        top = L.hp + Vector((x * 0.8, 0.0, -d * 0.15))
        reach = s.length * 0.32
        knee = top + Vector((0, -reach * 0.4, -d * 0.55))
        foot = Vector((x, top.y - reach, s.foot_r * 1.4))
        b.add(nh.tube([tuple(top), tuple(knee), tuple(foot)], [r * 1.45, r * 1.12, r * 0.92], sides=16), c)


if __name__ == "__main__":
    q.main(SPEC, extra=trunk, more=nostrils)

"""
Procedural Andrewsarchus mongoliensis (Inner Mongolia, middle Eocene, ~45-42 Ma) for map colonies. Built with nh_pal_quad.py.

Known only from an 83 cm skull, the largest of any land mammal predator or
scavenger of its time. It was probably a relative of the entelodonts and
hippos, so it is shown as a bulky, long-legged, hoofed-toed animal with a huge,
long and low head full of big blunt teeth and stout canines. Coat: dark grey-brown
(unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/andrewsarchus_mongoliensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AndrewsarchusMongoliensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (AndrewsarchusMongoliensisRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="AndrewsarchusMongoliensisRest" if REST else "AndrewsarchusMongoliensis",
    rest=REST,
    # BODY INFERRED: only the 83 cm skull (and a jaw) is known. Restored after entelodonts, its
    # closest relatives (Daeodon / Archaeotherium mounts): shoulder ~1.6-1.8 m on a ~3.5 m body
    # (Osborn 1924 gave 1.89 m / 3.82 m from mesonychid proportions, now thought too big), a
    # withers hump, long legs on hoofed toes, a deep chest and a huge long head on a short neck
    length=1.0, shoulder=1.16, hip=0.99, width=0.24, depth=0.27, hump=0.13,
    fore_r=0.078, hind_r=0.092, shin=0.45, foot="hoof", foot_r=0.055, hock=0.45, stride=0.09,
    neck_len=0.26, neck_angle=-8, neck_r=0.17,
    head_len=0.42, head_w=0.4, head_h=0.38, snout=1.05, snout_r=(0.3, 0.2), snout_flat=0.82, snout_tilt=8, head_tilt=-6, jaw=0.95, jaw_r=0.22,
    ear=0.2, ear_shape="round", eye=0.045, eye_pos=(0.3, -0.2, 0.12), nose_col=(0.1, 0.08, 0.07),
    tail_len=0.35, tail_r=0.05, tail_angle=-55,
    horns=[Horn(base=(0.14, -1.15, -0.25), direction=(0.05, -0.1, -1), length=0.16, radius=0.04,
                color=(0.88, 0.84, 0.72)),
           Horn(base=(0.12, -1.1, -0.42), direction=(0.05, -0.2, 1), length=0.13, radius=0.035,
                color=(0.88, 0.84, 0.72))],
    coat=(0.33, 0.29, 0.25), back=(0.22, 0.19, 0.16), pale=(0.55, 0.50, 0.43), pale_amt=0.6, dark_legs=0.5,
    voxel=0.014, max_tris=15000, ground=(0.52, 0.48, 0.34),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): eyes set in under a brow, nose pad with nostrils, long mouth line, cheeks, cupped ears
    eye_style="set", eye_sink=0.45, lid=0.2, iris=(0.25, 0.15, 0.06), brow=0.4, nose_pad=0.6,
    nostrils=0.18, nostril_style="side", nostril_spread=0.9, nostril_z=0.3, lip_r=0.04, lip=0.015, lip_corner=-0.2, cheek=0.12, face_res=1, ear_cup=0.5,
    ear_turn=25,
)



def extra(b, L):
    """Wide zygomatic arches (skull 56 cm across them) behind the eyes and a smooth neck base."""
    k = L.s.head_len
    for sx in (-1, 1):
        b.add(q.nh.ellipsoid(L.h(sx * 0.38, 0.04, -0.08), (0.18 * k, 0.36 * k, 0.18 * k)), L.s.coat)
    # portrait restoration: a straight top line from the brow to the nose, the muzzle deep to its
    # end (tall upper lip), a cheek pad behind the long mouth line
    c, h = L.s.coat, L.h
    b.add(q.nh.tube([h(0, -0.32, 0.13), h(0, -0.75, 0.07), h(0, -1.22, -0.08)], [0.2 * k, 0.17 * k, 0.13 * k],
                    sides=14, scale_xy=(1.0, 0.7)), c)
    b.add(q.nh.tube([h(0, -0.5, -0.3), h(0, -0.95, -0.33), h(0, -1.25, -0.3)], [0.2 * k, 0.17 * k, 0.14 * k],
                    sides=14, scale_xy=(1.0, 0.8)), c)
    for sx in (-1, 1):
        b.add(q.nh.ellipsoid(h(sx * 0.17, -0.3, -0.26), (0.07 * k, 0.15 * k, 0.09 * k)), c)
    P.neck_fill(b, L)
    legs_detail(b, L)


def legs_detail(b, L):
    """Entelodont legs (Daeodon mounts and restorations): muscle high on the forearm and shank,
    then slender cannons with a knobbly wrist / hock and fetlock over a two-toed (cloven) hoof,
    instead of straight pillars. Positions follow nh_pal_quad.leg()."""
    if L.s.rest:
        _legs_detail_rest(b, L)
        return
    from mathutils import Vector
    s, c = L.s, L.s.coat
    w = s.width * 0.78
    for x, front, st in ((-w, True, -s.stride), (w, True, s.stride), (-w * 1.05, False, s.stride),
                         (w * 1.05, False, -s.stride)):
        if front:
            r = s.fore_r
            up = Vector((x, L.sh.y + s.depth * 0.15, L.sh.z - s.depth * 0.85))           # elbow
            foot = Vector((x * 1.02, L.sh.y - 0.02 + st, 0))
            low = Vector((foot.x, foot.y + 0.005, s.foot_r * 1.6 + (up.z - s.foot_r) * 0.18))   # wrist
        else:
            r = s.hind_r
            knee = Vector((x * 1.04, L.hp.y - s.depth * 0.35, L.hp.z - s.depth * 0.95))
            foot = Vector((x * 1.02, L.hp.y + 0.03 + st, 0))
            hz = s.foot_r * 1.6 + (knee.z - s.foot_r) * (0.15 + 0.35 * s.hock)
            low = Vector((foot.x, foot.y + s.hock * (knee.z * 0.35) + 0.01, hz))      # hock
            up = knee
        # muscle belly on the upper third of the forearm / shank, tapering into the tendons
        m0, m1 = up.lerp(low, 0.08), up.lerp(low, 0.55)
        b.add(q.nh.tube([tuple(m0), tuple(m1)], [r * 1.02, r * 0.55], sides=12), c)
        # wrist (carpal) or hock knob, and the fetlock just above the hoof
        b.add(q.nh.ellipsoid(tuple(low), (r * 0.52, r * 0.55, r * 0.6)), c)
        fet = foot + Vector((0, -s.foot_r * 0.2, s.foot_r * 2.1))
        b.add(q.nh.ellipsoid(tuple(fet), (s.foot_r * 0.8, s.foot_r * 0.85, s.foot_r * 0.75)), c)
        # two main toes with their own hooves, splayed a little
        for sx in (-1, 1):
            t = foot + Vector((sx * s.foot_r * 0.42, -s.foot_r * 0.55, s.foot_r * 0.55))
            b.add(q.nh.ellipsoid(tuple(t), (s.foot_r * 0.42, s.foot_r * 0.75, s.foot_r * 0.55)), q.HOOF)


def _legs_detail_rest(b, L):
    """REST: the same muscle / wrist-hock knob / fetlock / two-toed hoof detail, placed along the
    folded-forward leg (nh_pal_quad.leg_rest()'s own top/elbow-or-knee/foot geometry) instead of
    the standing leg's joints, so the detail settles down with the rest of the body."""
    from mathutils import Vector
    s, c, d = L.s, L.s.coat, L.s.depth
    w = s.width * 0.78
    for x, front in ((-w, True), (w, True), (-w * 1.05, False), (w * 1.05, False)):
        if front:
            r = s.fore_r
            top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
            reach = s.length * 0.22
            up = top + Vector((0, -reach * 0.4, -d * 0.35))                       # elbow
            foot = Vector((x, top.y - reach, 0.0))
            low = up.lerp(foot, 0.5) + Vector((0, 0, r * 0.3))                    # wrist
        else:
            r = s.hind_r
            top = L.hp + Vector((x * 0.8, 0.0, d * 0.15))
            reach = s.length * 0.32
            up = top + Vector((0, -reach * 0.4, -d * 0.55))                       # knee
            foot = Vector((x, top.y - reach, 0.0))
            low = up.lerp(foot, 0.5) + Vector((0, 0, r * 0.25))                   # hock
        m0, m1 = up.lerp(low, 0.08), up.lerp(low, 0.55)
        b.add(q.nh.tube([tuple(m0), tuple(m1)], [r * 1.02, r * 0.55], sides=12), c)
        b.add(q.nh.ellipsoid(tuple(low), (r * 0.52, r * 0.55, r * 0.6)), c)
        fet = low.lerp(foot, 0.7) + Vector((0, 0, s.foot_r * 0.5))
        b.add(q.nh.ellipsoid(tuple(fet), (s.foot_r * 0.8, s.foot_r * 0.85, s.foot_r * 0.75)), c)
        for sx in (-1, 1):
            t = foot + Vector((sx * s.foot_r * 0.42, -s.foot_r * 0.55, s.foot_r * 0.55))
            b.add(q.nh.ellipsoid(tuple(t), (s.foot_r * 0.42, s.foot_r * 0.75, s.foot_r * 0.55)), q.HOOF)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

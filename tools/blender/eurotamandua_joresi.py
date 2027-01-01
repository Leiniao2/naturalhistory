"""
Procedural Eurotamandua joresi (Messel, Germany, middle Eocene, ~47 Ma) for map colonies. Built with nh_pal_quad.py.

An anteater-like mammal about 90 cm long including its long, muscular, probably prehensile
tail. Long tubular snout with no teeth, small ears, short powerful forelimbs with a huge
curved digging claw on each hand for tearing open ant and termite nests, and no scales
(it is now thought to be a relative of pangolins, not of true anteaters). Coat: tamandua-like
buff with a darker saddle (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eurotamandua_joresi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EurotamanduaJoresi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

CLAW = (0.25, 0.22, 0.18)
CLAW_TIP = (0.55, 0.50, 0.42)   # worn paler toward the point

REST = "--rest" in sys.argv   # lying-down pose (EurotamanduaJoresiRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="EurotamanduaJoresiRest" if REST else "EurotamanduaJoresi",
    rest=REST,
    length=0.62, shoulder=0.43, hip=0.47, width=0.13, depth=0.14, arch=0.03,
    fore_r=0.058, hind_r=0.062, shin=0.7, foot="paw", foot_r=0.04, toes=3, hock=0.2, stride=0.06,
    neck_len=0.15, neck_angle=20, neck_r=0.065,
    head_len=0.2, head_w=0.32, head_h=0.32, snout=0.92, snout_r=(0.27, 0.11), snout_tilt=12, muzzle="carnivore", jaw=0.0,
    ear=0.24, ear_shape="round", ear_angle=30, eye=0.05, eye_pos=(0.28, -0.22, 0.1), nose_col=(0.1, 0.08, 0.07),
    tail_len=0.78, tail_r=0.06, tail_angle=-22, tail_curl=-28, fur=0.6,
    coat=(0.70, 0.60, 0.42), back=(0.22, 0.18, 0.15), pale=(0.80, 0.72, 0.56), pale_amt=0.5, dark_legs=0.2,
    voxel=0.009, max_tris=11000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): tamandua face (the closest living
    # look-alike): long, slightly down-curved tube snout (kept), small dark eyes set in, a small nose
    # pad with forward nostrils, a tiny mouth at the tip, upright rounded cupped ears
    eye_style="set", eye_sink=0.45, lid=0.2, iris=(0.07, 0.05, 0.04), brow=0.3,
    nose_pad=0.6, nostrils=0.25, nostril_style="front", lip=0.005, lip_corner=0.85, face_res=1,
    ear_cup=0.5, ear_w=0.42, ear_turn=20,
)


def claws(mb, L, surf):
    # one big hooked claw (and a smaller one) on each forefoot
    s = SPEC
    w = s.width * 0.78
    if s.rest:
        d = s.depth
        feet = []
        for x in (-w, w):
            top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
            reach = s.length * 0.22
            feet.append(Vector((x, top.y - reach, 0.0)))
    else:
        feet = [Vector((x * 1.02, L.sh.y - 0.02 + st, 0)) for x, st in ((-w, -s.stride), (w, s.stride))]
    for x, foot in zip((-w, w), feet):
        for dx, size in ((0.0, 1.0), (0.018 * (1 if x > 0 else -1), 0.6)):
            p0 = foot + Vector((dx, -s.foot_r * 0.9, s.foot_r * 0.6))
            pts = [p0, p0 + Vector((0, -0.04 * size, -0.005)), p0 + Vector((0, -0.065 * size, -0.03 * size))]
            mb.add(nh.tube([tuple(p) for p in pts], [0.012 * size, 0.008 * size, 0.0], sides=6),
                   nh.horn_gradient(pts[0], pts[-1], CLAW, CLAW_TIP), alpha=nh.HORN_ALPHA)


def extra(b, L):
    """A full, rounded trunk and stout digging forelimbs (Messel skeleton; Wikipedia restoration)."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    b.add(nh.ellipsoid((0, mid.y, mid.z - s.depth * 0.05), (s.width * 1.05, s.length * 0.52, s.depth * 0.85)), s.coat)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.75)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=claws)

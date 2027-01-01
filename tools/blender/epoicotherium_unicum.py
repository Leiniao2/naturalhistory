"""
Procedural Epoicotherium unicum (North America, early Oligocene, ~33-30 Ma) for map colonies. Built with nh_pal_quad.py.

A palaeanodont, a small (about 20 cm) burrowing mammal from the stem of the
pangolins, built like a golden mole: a low, cylindrical body, a pointed,
shovel-like snout, tiny eyes, no external ears, short powerful forelimbs with
huge digging claws, and a short tail. It tunnelled through loose sand and ate
ants, termites and grubs. Coat: sandy grey-brown, velvety (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/epoicotherium_unicum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EpoicotheriumUnicum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

CLAW = (0.82, 0.76, 0.62)
CLAW_TIP = (0.48, 0.42, 0.34)   # darker toward the point

REST = "--rest" in sys.argv   # lying-down pose (EpoicotheriumUnicumRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="EpoicotheriumUnicumRest" if REST else "EpoicotheriumUnicum",
    rest=REST,
    length=0.58, shoulder=0.33, hip=0.35, width=0.19, depth=0.17, belly=1.08, arch=0.02,
    fore_r=0.052, hind_r=0.055, shin=0.75, foot="hand", foot_r=0.06, toes=3, hock=0.0, stride=0.05,
    neck_len=0.07, neck_angle=5, neck_r=0.12,
    head_len=0.29, head_w=0.38, head_h=0.3, snout=0.65, snout_r=(0.3, 0.12), snout_tilt=14, muzzle="carnivore",
    jaw=0.6, jaw_r=0.12, ear=0.0, eye=0.036, eye_pos=(0.32, -0.3, 0.12), nose_col=(0.55, 0.38, 0.33), muzzle_col=(0.62, 0.47, 0.42),
    tail_len=0.2, tail_r=0.035, tail_angle=-55, tail_curl=-10, fur=0.5,
    coat=(0.44, 0.37, 0.30), back=(0.34, 0.28, 0.22), pale=(0.60, 0.53, 0.44), pale_amt=0.5,
    voxel=0.01, max_tris=9000, ground=(0.62, 0.55, 0.40),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): golden-mole face (Chrysochloridae as the
    # living look-alike): leathery shovel nose pad with forward nostrils, tiny set-in eyes almost lost
    # in the fur, the small mouth hidden under the snout, no external ears
    eye_style="set", eye_sink=0.3, lid=0.3, iris=(0.07, 0.05, 0.04),
    nose_pad=0.6, nostrils=0.16, nostril_style="front", face_res=1,
)


def body(b, L):
    """One smooth egg from the shoulders to the rump: hides the forelimb shoulder masses that
    poked up as a squared hump, giving the golden-mole-like continuous back."""
    s = L.s
    mid = (L.sh + L.hp) * 0.5
    b.add(nh.ellipsoid((0, mid.y - 0.07, mid.z + s.depth * 0.25), (s.width * 1.02, s.length * 0.8, s.depth * 0.95),
                       subdivisions=4), s.coat)


def claws(mb, L, surf):
    """Big curved digging claws on the forefeet, small ones on the hind feet."""
    s = L.s
    if s.rest:
        _claws_rest(mb, L, surf)
        return
    for x, front, st in ((-s.width * 0.78, True, -s.stride), (s.width * 0.78, True, s.stride),
                         (-s.width * 0.82, False, s.stride), (s.width * 0.82, False, -s.stride)):
        y = (L.sh.y - 0.02 + st) if front else (L.hp.y + 0.03 + st)
        fr = s.foot_r
        n, size = (3, 1.0) if front else (3, 0.45)
        for i in range(n):
            a = (i / (n - 1) - 0.5) * 0.9
            root = Vector((x * 1.02 + math.sin(a) * fr * 0.8, y - fr * 1.3, fr * 0.45))
            d = Vector((math.sin(a) * 0.3, -1, -0.35)).normalized()
            tip = root + d * 0.09 * size + Vector((0, 0, -0.03 * size))
            mid = root.lerp(tip, 0.5) + Vector((0, -0.01, 0.015 * size))
            mb.add(nh.tube([tuple(root), tuple(mid), tuple(tip)], [0.018 * size, 0.012 * size, 0.0], sides=6),
                   nh.horn_gradient(root, tip, CLAW, CLAW_TIP), alpha=nh.HORN_ALPHA)


def _claws_rest(mb, L, surf):
    """REST: the same claws, anchored at nh_pal_quad.leg_rest()'s folded-forward foot positions
    instead of the standing leg's stride-based ones."""
    s, d = L.s, L.s.depth
    for x, front in ((-s.width * 0.78, True), (s.width * 0.78, True),
                     (-s.width * 0.82, False), (s.width * 0.82, False)):
        if front:
            top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
            reach = s.length * 0.22
        else:
            top = L.hp + Vector((x * 0.8, 0.0, d * 0.15))
            reach = s.length * 0.32
        y = top.y - reach
        fr = s.foot_r
        n, size = (3, 1.0) if front else (3, 0.45)
        for i in range(n):
            a = (i / (n - 1) - 0.5) * 0.9
            root = Vector((x * 1.02 + math.sin(a) * fr * 0.8, y - fr * 1.3, fr * 0.45))
            d2 = Vector((math.sin(a) * 0.3, -1, -0.35)).normalized()
            tip = root + d2 * 0.09 * size + Vector((0, 0, -0.03 * size))
            mid = root.lerp(tip, 0.5) + Vector((0, -0.01, 0.015 * size))
            mb.add(nh.tube([tuple(root), tuple(mid), tuple(tip)], [0.018 * size, 0.012 * size, 0.0], sides=6),
                   nh.horn_gradient(root, tip, CLAW, CLAW_TIP), alpha=nh.HORN_ALPHA)


if __name__ == "__main__":
    q.main(SPEC, extra=body, more=claws)

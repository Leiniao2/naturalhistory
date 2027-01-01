"""
Procedural Palaeolagus haydeni (North American plains, late Eocene - Oligocene, ~35-30 Ma) for map colonies. Built with nh_pal_quad.py.

An early rabbit about 25 cm long, one of the commonest fossils of the Badlands. Compared
with living rabbits its hind legs were shorter, so it probably scurried more than it leapt,
and its ears were somewhat shorter; it already had the typical rabbit teeth for grinding
grass and leaves. Coat: grey-brown agouti with a pale belly and white scut (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeolagus_haydeni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeolagusHaydeni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (PalaeolagusHaydeniRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="PalaeolagusHaydeniRest" if REST else "PalaeolagusHaydeni",
    rest=REST,
    length=0.24, shoulder=0.225, hip=0.28, width=0.095, depth=0.112, belly=1.0, arch=0.07,
    fore_r=0.024, hind_r=0.046, shin=0.5, foot="paw", foot_r=0.022, toes=4, hock=0.9, stride=0.03,
    neck_len=0.085, neck_angle=58, neck_r=0.062,
    head_len=0.145, head_w=0.4, head_h=0.45, snout=0.25, snout_r=(0.34, 0.24), snout_flat=1.25, snout_tilt=34, jaw=0.6, jaw_r=0.2,
    ear=0.0, ear_angle=10, eye=0.14, eye_pos=(0.34, -0.12, 0.16), nose_col=(0.42, 0.28, 0.26),
    tail_len=0.03, tail_r=0.032, tail_angle=65, tail_tuft=0.036,
    coat=(0.50, 0.42, 0.32), back=(0.38, 0.32, 0.25), pale=(0.88, 0.84, 0.76), pale_amt=0.85,
    voxel=0.004, max_tris=9000, ground=(0.45, 0.45, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): rabbit face (cottontail / European rabbit
    # as the living look-alike): big dark eyes set high on the side of the head, a small pinkish nose
    # with forward slit nostrils over a split upper lip, puffy whisker pads, tall cupped ears
    eye_style="set", eye_fwd=0.05, eye_sink=0.4, lid=0.15, iris=(0.1, 0.06, 0.04), brow=0.3,
    nose_pad=0.4, nostrils=0.11, nostril_style="front", nostril_z=0.3, nostril_spread=0.7,
    lip=0.006, lip_corner=0.1, face_res=1,
    
)

# REST: built from the lowered rest_spec() copy, so the paint / whisker anchors (fixed at module
# load, before nh_face_post's hook runs on the finished model) settle down with the rest of the
# head instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha).
L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
k = SPEC.head_len
# whiskers from the whisker pads and a pale chin (nh_face_post)
FACE = dict(
    whiskers=[dict(at=L.h(0.12, -0.56, -0.3), n=5, length=0.55 * k, r=0.0006, col=(0.85, 0.82, 0.76), fan=0.8,
                   droop=0.15)],
    paint=[(L.h(0.0, -0.5, -0.42), (0.14 * k, 0.14 * k, 0.08 * k), (0.88, 0.84, 0.76), 0.9),
           (L.h(0.31, -0.12, 0.16), (0.08 * k, 0.14 * k, 0.12 * k), (0.78, 0.70, 0.58), 0.5)],    # pale eye ring
)
fp.hook(FACE)


def extra(b, L):
    """Long rabbit hind feet resting flat on the ground (crouched lagomorph stance)."""
    s = L.s
    mid = (L.sh + L.hp) * 0.5
    # rounded, arched back: one smooth egg over the trunk hides the kink of the 3-point back tube
    b.add(nh.ellipsoid((0, mid.y + 0.02, mid.z + s.depth * 0.4 + s.arch * 0.6), (s.width * 1.02, s.length * 0.6, s.depth * 0.74), subdivisions=4), s.coat)
    if s.rest:
        # REST: the hind feet fold forward with the rest of the leg (nh_pal_quad.leg_rest()'s
        # reach), not just behind the hip as in the crouched standing stance
        hind_top_y = L.hp.y
        hind_y = hind_top_y - s.length * 0.32 + 0.02
    else:
        hind_y = L.hp.y - 0.02
    for x in (-1, 1):
        px = x * s.width * 1.05
        b.add(nh.ellipsoid((px, hind_y, 0.018), (0.024, 0.075, 0.018)), s.coat)
    h, k = L.h, s.head_len
    # tall rabbit ears fused into the head (the loose cupped-ear shells bake black): thin
    # leaf-shaped blades, broad side facing out and a little forward, leaning back and out
    import math
    from mathutils import Matrix
    E = 0.64 * k
    for sx in (-1, 1):
        ear = nh.ellipsoid((0, 0, 0), (0.06 * E, 0.25 * E, 0.5 * E), subdivisions=4)
        nh.transform(ear, Matrix.Translation((0, 0, 0.46 * E)))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 28), 4, "Z"))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 14), 4, "Y"))
        nh.transform(ear, Matrix.Rotation(math.radians(-22), 4, "X"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.15, 0.12, 0.32)))
        b.add(ear, s.coat)
    for sx in (-1, 1):   # puffy whisker pads either side of the split upper lip
        b.add(nh.ellipsoid(h(sx * 0.1, -0.5, -0.3), (0.12 * k, 0.12 * k, 0.11 * k)), s.coat)


def surface(bm, L):
    """The split upper lip: a narrow vertical cleft from under the nose down to the mouth."""
    q.sculpt(bm, L, (0, -0.6, -0.34), (0.03, 0.1, 0.09), -0.025, axis=(0, -1, 0), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)

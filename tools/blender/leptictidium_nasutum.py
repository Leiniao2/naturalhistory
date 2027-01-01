"""
Procedural Leptictidium nasutum (Europe (Messel, Germany), middle Eocene, ~47 Ma) for map colonies. Built with nh_pal_quad.py.

A small leptictid insectivore 60-90 cm long including a tail longer than its
body. Its hind legs were much longer than its forelegs, so it probably ran or hopped
on two legs through the forest floor, balancing with the stiff tail, and it probed
for insects and small animals with a long, mobile snout. Coat: brown with a pale
belly (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/leptictidium_nasutum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/LeptictidiumNasutum.fbx (--rest: LeptictidiumNasutumRest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (LeptictidiumNasutumRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="LeptictidiumNasutumRest" if REST else "LeptictidiumNasutum",
    rest=REST,
    length=0.4, shoulder=0.78, hip=0.6, width=0.095, depth=0.11, biped=True,
    fore_r=0.026, hind_r=0.062, shin=0.45, foot="hand", foot_r=0.038, toes=4, hock=0.95, stride=0.05,
    neck_len=0.13, neck_angle=25, neck_r=0.06,
    head_len=0.13, head_w=0.36, head_h=0.38, snout=1.8, snout_r=(0.15, 0.055), snout_tilt=12, jaw=0.42, jaw_r=0.09,
    ear=0.0, ear_shape="round", eye=0.17, eye_pos=(0.3, -0.25, 0.12), nose_col=(0.25, 0.15, 0.14),
    tail_len=0.95, tail_r=0.045, tail_angle=-5, tail_curl=8,
    coat=(0.60, 0.37, 0.20), back=(0.44, 0.25, 0.13), pale=(0.85, 0.78, 0.64), pale_amt=0.9,
    voxel=0.0085, max_tris=10000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + snout() below): sengi-like leptictid face (Messel fossils and
    # restorations; Rhynchocyon sengi as the face analogue): big dark set eyes, a long mobile proboscis-like
    # snout ending in a small nose pad, tall cupped rounded ears
    eye_style="set", eye_fwd=0.15, eye_sink=0.3, lid=0.12, iris=(0.07, 0.05, 0.04), brow=0.35,
    nose_pad=0.9, nostrils=0.22, nostril_style="side", lip=0.004, lip_corner=0.0, lip_col=(0.37, 0.29, 0.2), face_res=1,
)

# pale eye ring (sengis; Artist's Impression restoration) and a pale throat (nh_face_post)
# REST: built from the lowered rest_spec() copy, so the paint anchors (fixed at module load,
# before nh_face_post's hook runs on the finished model) settle down with the rest of the head
# instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha).
_L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
_k = SPEC.head_len
fp.hook(dict(paint=[(_L.h(0.34, -0.25, 0.12), (0.27 * _k, 0.27 * _k, 0.25 * _k), (0.86, 0.80, 0.68), 0.75),
                    (_L.h(0.0, -0.3, -0.35), (0.2 * _k, 0.3 * _k, 0.12 * _k), (0.85, 0.78, 0.64), 0.8)]))


def snout(b, L):
    """Sengi-like nose: the long snout narrows into a thin mobile tip that droops a little."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    tip = q.Vector(L.snout_pt(1.0))
    b.add(q.nh.ellipsoid(h(0, tip.y + 0.35, tip.z + 0.03), (0.06 * k, 0.36 * k, 0.05 * k)), c)   # snout bridge
    # tall rounded sengi-like ears fused into the head (the builder's loose cupped-ear shells bake black)
    import math
    from mathutils import Matrix
    nh = q.nh
    for sx in (-1, 1):
        ear = nh.ellipsoid((0, 0, 0), (0.05 * k, 0.21 * k, 0.25 * k), subdivisions=3)
        nh.transform(ear, Matrix.Translation((0, 0, 0.2 * k)))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 30), 4, "Z"))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 18), 4, "Y"))
        nh.transform(ear, Matrix.Rotation(math.radians(-15), 4, "X"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.2, 0.16, 0.26)))
        b.add(ear, c)


if __name__ == "__main__":
    q.main(SPEC, extra=snout)

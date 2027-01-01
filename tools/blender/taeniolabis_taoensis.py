"""
Procedural Taeniolabis taoensis (New Mexico and Colorado, early Paleocene, ~65-63 Ma) for map colonies. Built with nh_pal_quad.py.

The largest multituberculate, a member of an extinct, rodent-like branch of mammals that
lived alongside the dinosaurs: about 1 m long and 20-30 kg, the size of a beaver. Very deep,
broad skull with huge cheek muscles, a pair of large, self-sharpening gnawing incisors in
front and broad grinding teeth for tough plants; a stocky, low body with short clawed legs
and a thick tail. Coat: dark brown (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/taeniolabis_taoensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TaeniolabisTaoensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
import nh_face_post as fp  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="TaeniolabisTaoensisRest" if REST else "TaeniolabisTaoensis",
    rest=REST,
    length=0.62, shoulder=0.46, hip=0.48, width=0.17, depth=0.17, belly=1.1, arch=0.04,
    fore_r=0.05, hind_r=0.058, shin=0.7, foot="paw", foot_r=0.045, toes=5, hock=0.2, stride=0.06,
    neck_len=0.12, neck_angle=24, neck_r=0.125,
    head_len=0.26, head_w=0.43, head_h=0.46, snout=0.5, snout_r=(0.36, 0.26), snout_tilt=14, jaw=0.7, jaw_r=0.24,
    ear=0.2, ear_shape="round", ear_angle=30, eye=0.085, eye_pos=(0.38, -0.25, 0.1), nose_col=(0.16, 0.12, 0.1),
    tail_len=0.55, tail_r=0.036, tail_angle=-18, tail_curl=8,
    horns=[Horn(base=(0.035, -0.8, -0.3), direction=(0, -0.35, -1), length=0.12, radius=0.045, flat=0.55, tip=0.7,
                bend=0.3, bend_dir=(0, 1, 0), color=(0.86, 0.62, 0.30), tip_color=(0.94, 0.74, 0.44))],
    coat=(0.50, 0.37, 0.24), back=(0.36, 0.26, 0.17), pale=(0.66, 0.54, 0.40), pale_amt=0.7,
    voxel=0.01, max_tris=11000, ground=(0.36, 0.42, 0.28),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): blunt rodent-like face (Taeniolabis
    # skull: deep, short and broad, huge zygomatic arches; beaver / marmot as the face analogue):
    # small dark eyes set in under a brow, broad cheeks, a blunt nose pad with side nostrils, a split
    # upper lip over the big incisors, small rounded cupped ears
    eye_style="set", eye_fwd=0.15, eye_sink=0.45, lid=0.2, iris=(0.07, 0.05, 0.04), brow=0.4,
    nose_pad=0.55, nostrils=0.15, nostril_style="side", nostril_spread=0.75, lip=0.008, lip_corner=0.0, face_res=1, cheek=0.1,
    ear_cup=0.5, ear_w=0.5, ear_turn=25,
)

# REST: built from the lowered rest_spec() copy, so the whisker anchor (fixed at module load,
# before nh_face_post's hook runs on the finished model) settles down with the rest of the head
# instead of staying at the standing pose's height (the cached-Layout-at-import-time gotcha).
L = q.Layout(q.rest_spec(SPEC) if SPEC.rest else SPEC)
k = SPEC.head_len
# whiskers from the broad whisker pads (nh_face_post)
FACE = dict(
    whiskers=[dict(at=L.h(0.2, -0.66, -0.2), n=5, length=0.4 * k, r=0.0015, col=(0.2, 0.16, 0.12), fan=0.8,
                   droop=0.15)],
)
fp.hook(FACE)

def extra(b, L):
    """Solid, smooth legs under the heavy body (the stock legs read as stubs with grooves)."""
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.9)
    h, k = L.h, L.s.head_len
    for sx in (-1, 1):   # puffy whisker pads either side of the blunt muzzle, over the incisors
        b.add(q.nh.ellipsoid(h(sx * 0.15, -0.62, -0.2), (0.14 * k, 0.14 * k, 0.13 * k)), L.s.coat)


def surface(bm, L):
    """Fill the dip between cranium and muzzle so the broad, deep skull roof runs smoothly to the nose."""
    q.sculpt(bm, L, (0, -0.42, 0.3), (0.32, 0.2, 0.16), 0.035, axis=(0, 0, 1), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)

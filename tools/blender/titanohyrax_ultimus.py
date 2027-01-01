"""
Procedural Titanohyrax ultimus (Titanohyrax) for map colonies.

The largest hyracoid known (early Oligocene, Fayum, Egypt; ~600-1300 kg): a tapir- or pig-sized
hyrax on fairly long, straight legs, a long deep head with a tapering snout, small round ears,
short tusk-like upper incisors, a high rump and almost no tail. Proportions after the Bogdanov
restoration (Wikimedia "TitanohyraxDB15") and the skull / jaw of Titanohyrax (Andrews 1906);
soft tissue (ears, snout, coat) after the living rock hyrax.

Rebuilt 2026-12-28 (model-iterate) on nh_pal_quad instead of the blob body of nh_vg_small.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/titanohyrax_ultimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TitanohyraxUltimus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

COAT = (0.42, 0.36, 0.29)

SPEC = q.Spec(
    name="TitanohyraxUltimusRest" if REST else "TitanohyraxUltimus",
    rest=REST,
    length=0.95, shoulder=0.92, hip=0.98, width=0.25, depth=0.29, belly=1.08, arch=0.05,
    fore_r=0.075, hind_r=0.09, shin=0.6, foot="paw", foot_r=0.05, toes=4, hock=0.35, stride=0.09,
    neck_len=0.26, neck_angle=34, neck_r=0.15,
    head_len=0.44, head_w=0.32, head_h=0.4, snout=0.72, snout_r=(0.25, 0.15), snout_flat=1.0,
    snout_tilt=14, jaw=0.85, jaw_r=0.2,
    ear=0.22, ear_shape="round", ear_angle=25, eye=0.085, eye_pos=(0.28, -0.36, 0.06),
    nose_col=(0.12, 0.10, 0.09),
    tail_len=0.04, tail_r=0.03, tail_angle=-70,
    horns=[  # the hyracoid upper incisors: short triangular tusks just behind the snout tip
        Horn(base=(0.07, -0.86, -0.3), direction=(0.05, -0.15, -1), length=0.11, radius=0.03,
             color=(0.86, 0.80, 0.66)),
    ],
    coat=COAT, back=(0.31, 0.26, 0.21), pale=(0.62, 0.55, 0.45), pale_amt=0.5, dark_legs=0.25,
    voxel=0.012, max_tris=14000, ground=(0.50, 0.48, 0.32),
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.16, 0.10, 0.06), brow=0.3,
    nose_pad=0.8, nostrils=0.22, nostril_style="slit", nostril_z=0.15, nostril_spread=0.9,
    lip=0.012, lip_r=0.04, lip_corner=0.1, face_res=1, ear_cup=0.5, ear_turn=25,
)


def extra(b, L):
    """Deep trunk, a chest that fills between the forelegs, the neck blended into the shoulders,
    straight columnar legs, the deep hyracoid lower jaw."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    cz, rz = P.floor_z(mid.z - s.depth * 0.2, s.depth * 0.75, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 0.98, s.length * 0.42, rz)), s.coat)
    P.brisket(b, L, drop=0.08, size=0.7)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.8)
    h, k = L.h, s.head_len
    for sx in (-1, 1):  # deep mandible angle (hyraxes have a very deep jaw ramus)
        b.add(q.nh.ellipsoid(h(sx * 0.13, -0.02, -0.3), (0.13 * k, 0.3 * k, 0.2 * k)), s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

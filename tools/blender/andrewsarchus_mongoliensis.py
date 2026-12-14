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

SPEC = q.Spec(
    name="AndrewsarchusMongoliensis",
    # BODY INFERRED: only the 83 cm skull (and a jaw) is known. Restored after entelodonts, its
    # closest relatives (Daeodon / Archaeotherium mounts): shoulder ~1.6-1.8 m on a ~3.5 m body
    # (Osborn 1924 gave 1.89 m / 3.82 m from mesonychid proportions, now thought too big), a
    # withers hump, long legs on hoofed toes, a deep chest and a huge long head on a short neck
    length=1.0, shoulder=1.1, hip=0.95, width=0.24, depth=0.29, hump=0.13,
    fore_r=0.095, hind_r=0.105, shin=0.62, foot="hoof", foot_r=0.055, hock=0.45, stride=0.09,
    neck_len=0.26, neck_angle=4, neck_r=0.17,
    head_len=0.48, head_w=0.4, head_h=0.38, snout=1.05, snout_r=(0.3, 0.2), snout_flat=0.82, snout_tilt=8, head_tilt=-6, jaw=0.95, jaw_r=0.22,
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
        b.add(q.nh.ellipsoid(L.h(sx * 0.36, 0.02, -0.06), (0.16 * k, 0.3 * k, 0.17 * k)), L.s.coat)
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


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

"""
Procedural Coryphodon eocaenus (Europe and North America, latest Paleocene to early Eocene, ~56-50 Ma) for map colonies. Built with nh_pal_quad.py.

A pantodont about 2.25 m long and 1 m at the shoulder, built like a small
hippo: a heavy barrel body on short, stout legs with broad five-toed feet, a short
neck, a broad head with small tusk-like canines, and a short tail. It probably
wallowed in the swamps it browsed. Skin: dark brown-grey (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/coryphodon_eocaenus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CoryphodonEocaenus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="CoryphodonEocaenusRest" if REST else "CoryphodonEocaenus",
    rest=REST,
    # ~1 m at the shoulder, ~2.25 m long, 340-700 kg (Wikipedia; Uhen & Gingerich 1995): a broad,
    # deep barrel on short, stout columnar legs with five-toed spreading feet, a big head with a short,
    # broad muzzle and long tusk-like upper canines, a short tail
    length=0.95, shoulder=0.9, hip=0.93, arch=0.06, width=0.31, depth=0.28, belly=1.12,
    fore_r=0.095, hind_r=0.11, shin=0.8, foot="pad", foot_r=0.085, hock=0.0, stride=0.07,
    neck_len=0.16, neck_angle=8, neck_r=0.19,
    head_len=0.42, head_w=0.42, head_h=0.36, snout=0.55, snout_r=(0.32, 0.21), snout_flat=1.15, snout_tilt=14, head_tilt=-8,
    jaw=0.9, jaw_r=0.26, ear=0.15, ear_shape="round", eye=0.075, eye_pos=(0.33, -0.14, 0.2),
    tail_len=0.26, tail_r=0.045, tail_angle=-55,
    horns=[Horn(base=(0.2, -0.74, -0.2), direction=(0.25, -0.2, -1), length=0.17, radius=0.05, bend=0.5,
                bend_dir=(0.3, -0.6, 0.4), color=(0.88, 0.84, 0.72))],
    coat=(0.36, 0.31, 0.27), back=(0.28, 0.24, 0.21), pale=(0.50, 0.44, 0.38), pale_amt=0.6, skin=0.5, fur=0.4,
    voxel=0.014, max_tris=15000, ground=(0.36, 0.42, 0.28),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + face() below): hippo-like pantodont face
    # (Knight restoration, FMNH skull; hippo as the face analogue)
    eye_style="set", eye_sink=0.35, lid=0.15, iris=(0.28, 0.17, 0.08), brow=0.5, cheek=0.13,
    nose_pad=0, nostrils=0.26, nostril_style="slit", nostril_spread=1.3, nostril_z=0.4,
    lip=0.015, lip_r=0.06, lip_corner=-0.05, face_res=1, ear_cup=0.5, ear_turn=25,
)


def face(b, L):
    """Broad hippo-like muzzle: swollen upper-lip pads either side of the nose hiding the tusk
    roots, a deep lower jaw and chin, a flat broad skull roof with a low sagittal crest."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.17, -0.48, -0.24), (0.14 * k, 0.18 * k, 0.15 * k)), c)       # upper-lip pad
        b.add(E(h(sx * 0.25, -0.3, -0.02), (0.15 * k, 0.26 * k, 0.22 * k)), c)        # cheek fills the muzzle root
    b.add(E(h(0, -0.2, 0.17), (0.3 * k, 0.3 * k, 0.2 * k)), c)                    # broad nasal bridge
    b.add(E(h(0, -0.42, -0.42), (0.2 * k, 0.16 * k, 0.1 * k)), c)                   # chin
    b.add(E(h(0, 0.05, 0.26), (0.06 * k, 0.3 * k, 0.07 * k)), c)                    # sagittal crest


def extra(b, L):
    """A full barrel, columnar legs, deep chest, a neck without a crease, blunt spreading toes; the face."""
    s = L.s
    face(b, L)
    mid = L.sh.lerp(L.hp, 0.5)
    # a barrel: fills the waist between the shoulder and haunch masses (it read as a peanut from above)
    cz, rz = P.floor_z(mid.z - s.depth * 0.55, s.depth * 0.85, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 1.0, s.length * 0.42, rz)), s.coat)
    P.brisket(b, L, drop=0.2)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 5, 5, spread=0.9)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

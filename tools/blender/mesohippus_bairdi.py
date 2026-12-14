"""
Procedural Mesohippus bairdi (North America, late Eocene to Oligocene, ~37-32 Ma) for map colonies. Built with nh_pal_quad.py.

A three-toed early horse about 60 cm at the shoulder: longer, straighter legs
and a straighter back than the dawn horses, a longer neck and a longer face with
the eyes set further back, small hooves on three toes, a short dark mane and a
hanging tail. Coat: sandy grey-brown with a pale belly (colour unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mesohippus_bairdi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MesohippusBairdi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401

SPEC = q.Spec(
    name="MesohippusBairdi",
    # ~60 cm at the shoulder, ~1.2 m long (Wikipedia; AMNH / Smithsonian mounts): a slim small horse /
    # duiker build, the back slightly higher at the croup, muscular upper limbs over slender cannons
    length=0.76, shoulder=0.78, hip=0.81, width=0.15, depth=0.18, belly=1.05,
    fore_r=0.06, hind_r=0.075, shin=0.5, foot="hoof", foot_r=0.032, hock=0.75, stride=0.08,
    neck_len=0.34, neck_angle=36, neck_r=0.1, arch=0.03,
    head_len=0.27, head_w=0.34, head_h=0.4, snout=0.95, snout_r=(0.3, 0.22), snout_flat=0.85, muzzle="carnivore", snout_tilt=25, head_tilt=-18, jaw=0.85, jaw_r=0.26,
    ear=0.38, ear_angle=12, eye=0.085, eye_pos=(0.3, -0.14, 0.15), nose_col=None,
    mane=0.035, mane_col=(0.22, 0.17, 0.12),
    tail_len=0.4, tail_r=0.045, tail_angle=-68, tail_curl=-8, tail_bush=0.7,
    coat=(0.58, 0.48, 0.36), back=(0.44, 0.35, 0.25), pale=(0.85, 0.79, 0.68), dark_legs=0.4,
    voxel=0.011, max_tris=12000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + face()/surface() below): horse face
    eye_style="set", eye_fwd=0.1, eye_sink=0.45, lid=0.2, iris=(0.12, 0.08, 0.05), brow=0.6,
    nostrils=0.5, nostril_style="slit", nostril_spread=1.25, nostril_z=0.3, lip=0.012, lip_r=0.04, lip_corner=0.55,
    face_res=1, ear_cup=0.6, ear_shape="point", ear_w=0.3, ear_turn=30,
)


def face(b, L):
    """Horse face (Mesohippus skulls / Knight restoration; domestic horse as the face analogue):
    deep rounded jowls (masseters) under and behind the eye, a long straight face narrowing in
    front of them, a rounded muzzle with mobile upper lip and a small chin."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.19, -0.3, -0.32), (0.12 * k, 0.3 * k, 0.25 * k)), c)         # jowl
    b.add(E(h(0, -1.07, -0.52), (0.23 * k, 0.17 * k, 0.23 * k)), c)                   # muzzle / upper lip
    b.add(E(h(0, -1.13, -0.58), (0.17 * k, 0.1 * k, 0.15 * k)), c)                    # blunt upper-lip front
    b.add(E(h(0, -0.97, -0.7), (0.12 * k, 0.13 * k, 0.09 * k)), c)                    # chin


def surface(bm, L):
    """Flat sides of the face in front of the jowls (the face narrows to the muzzle)."""
    q.sculpt(bm, L, (0.22, -0.62, -0.28), (0.09, 0.22, 0.13), -0.03, axis=(1, 0, 0), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=face, surface=surface)

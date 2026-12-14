"""
Procedural Eohippus angustidens (the North American "dawn horse", early Eocene,
~55-50 Ma) for map colonies. Built with nh_pal_quad.py.

A fox-sized early equid about 60 cm long and 30 cm at the shoulder: an arched
back with the rump higher than the shoulders, slender legs ending in small
hoofed toes (four in front, three behind), a short neck, a small head with a
moderately long face and a long, thin hanging tail. Coat: brown with a darker
back and faint pale dapples (forest camouflage; the real colour is unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eohippus_angustidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EohippusAngustidens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402

SPEC = q.Spec(
    name="EohippusAngustidens",
    length=0.72, shoulder=0.60, hip=0.68, width=0.12, depth=0.15, belly=1.0, arch=0.08,
    fore_r=0.042, hind_r=0.058, shin=0.55, foot="hoof", foot_r=0.03, hock=0.7, stride=0.07,
    neck_len=0.2, neck_angle=42, neck_r=0.075,
    head_len=0.24, head_w=0.38, head_h=0.42, snout=0.72, snout_r=(0.33, 0.2), snout_flat=0.72, snout_tilt=34, head_tilt=-18, muzzle="carnivore", jaw=0.75, jaw_r=0.2,
    ear=0.34, ear_shape="point", ear_angle=15, eye=0.085, eye_pos=(0.3, -0.25, 0.15),
    nose_col=None,
    tail_len=0.36, tail_r=0.03, tail_angle=-55, tail_curl=-10,
    coat=(0.46, 0.33, 0.21), back=(0.30, 0.21, 0.13), pale=(0.78, 0.68, 0.52),
    dapple=0.35, dapple_col=(0.70, 0.58, 0.40),
    voxel=0.011, max_tris=12000, ground=(0.32, 0.40, 0.24),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + face()/surface() below): small horse face
    eye_style="set", eye_fwd=0.1, eye_sink=0.45, lid=0.2, iris=(0.12, 0.08, 0.05), brow=0.6,
    nostrils=0.5, nostril_style="slit", nostril_spread=1.25, nostril_z=0.3, lip=0.01, lip_r=0.04, lip_corner=0.5,
    face_res=1, ear_cup=0.6, ear_w=0.32, ear_turn=30,
)


def face(b, L):
    """Early horse face (Hyracotherium / Eohippus skulls, Knight & Horsfall restorations; domestic
    horse as the face analogue): rounded jowls under the eye, a moderately long straight face, a
    rounded muzzle with mobile upper lip and a small chin."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.2, -0.25, -0.32), (0.12 * k, 0.26 * k, 0.24 * k)), c)       # jowl
    b.add(E(h(0, -0.81, -0.52), (0.2 * k, 0.17 * k, 0.23 * k)), c)                   # muzzle / upper lip
    b.add(E(h(0, -0.87, -0.58), (0.18 * k, 0.1 * k, 0.15 * k)), c)                    # blunt upper-lip front
    b.add(E(h(0, -0.73, -0.67), (0.1 * k, 0.11 * k, 0.08 * k)), c)                    # chin


def surface(bm, L):
    """Flat sides of the face in front of the jowls."""
    q.sculpt(bm, L, (0.23, -0.5, -0.28), (0.09, 0.17, 0.13), -0.03, axis=(1, 0, 0), res=1)

if __name__ == "__main__":
    q.main(SPEC, extra=face, surface=surface)

"""
Procedural Aegyptopithecus zeuxis (Egypt (Fayum), early Oligocene, ~33-30 Ma) for map colonies. Built with nh_pal_quad.py.

An early catarrhine primate close to the common ancestor of Old World monkeys
and apes, about the size of a howler monkey (~6 kg). It was a slow-climbing,
fruit-eating tree dweller with a longer snout and smaller brain than later monkeys
and a long tail. Coat: reddish-brown with a darker face (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aegyptopithecus_zeuxis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AegyptopithecusZeuxis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401

SPEC = q.Spec(
    name="AegyptopithecusZeuxis",
    # early catarrhine (Fayum, ~30 Ma), ~6-7 kg, howler-sized arboreal quadruped: long limbs,
    # short snout, round braincase, forward-facing eyes, long non-prehensile tail
    length=0.5, shoulder=0.6, hip=0.6, width=0.12, depth=0.13,
    fore_r=0.04, hind_r=0.05, shin=0.7, foot="hand", foot_r=0.038, toes=5, hock=0.1, stride=0.07,
    neck_len=0.1, neck_angle=30, neck_r=0.075,
    head_len=0.19, head_w=0.56, head_h=0.52, snout=0.28, snout_r=(0.33, 0.26), snout_flat=1.15, snout_tilt=26, jaw=0.9, jaw_r=0.26,
    ear=0.14, ear_shape="round", ear_angle=45, eye=0.12, eye_pos=(0.21, -0.5, 0.06), nose_col=None,
    tail_len=0.8, tail_r=0.032, tail_angle=-60, tail_curl=45,
    # grey-brown coat and a bare pinkish face as in the N. Tamura restoration (inferred)
    coat=(0.42, 0.38, 0.34), back=(0.30, 0.27, 0.24), pale=(0.66, 0.62, 0.56), pale_amt=0.6,
    muzzle_col=(0.62, 0.42, 0.38),
    voxel=0.0095, max_tris=10000, ground=(0.32, 0.40, 0.24),
)


if __name__ == "__main__":
    q.main(SPEC)

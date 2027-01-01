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

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="AegyptopithecusZeuxisRest" if REST else "AegyptopithecusZeuxis",
    rest=REST,
    # early catarrhine (Fayum, ~30 Ma), ~6-7 kg, howler-sized arboreal quadruped: long limbs,
    # short snout, round braincase, forward-facing eyes, long non-prehensile tail
    length=0.52, shoulder=0.56, hip=0.57, width=0.12, depth=0.135,
    fore_r=0.04, hind_r=0.05, shin=0.7, foot="hand", foot_r=0.038, toes=5, hock=0.1, stride=0.07,
    neck_len=0.1, neck_angle=30, neck_r=0.075,
    head_len=0.19, head_w=0.56, head_h=0.52, snout=0.55, snout_r=(0.3, 0.18), snout_flat=1.2, snout_tilt=18, jaw=0.9, jaw_r=0.22,
    ear=0.2, ear_shape="primate", ear_angle=12, eye=0.09, eye_pos=(0.17, -0.5, 0.12), nose_col=None,
    # face rework (2026-12-13): catarrhine face - flat facial plate, large forward orbits under a
    # supraorbital bar (Fayum skulls), moderately projecting muzzle, haplorhine nose (no rhinarium,
    # small forward nostrils), lips, small cupped C-shaped ears low on the side of the head
    face="primate", eye_style="set", eye_fwd=0.85, eye_sink=0.6, lid=0.25, iris=(0.22, 0.13, 0.06),
    orbit_rim=0.3, brow=0.6, brow_bar=True, nostrils=0.13, nostril_z=0.4, nostril_spread=0.55, lip=0.012, lip_r=0.035,
    lip_corner=0.2, face_col=(0.56, 0.38, 0.34), face_res=1,
    ear_cup=0.5, ear_turn=25, ear_pos=(0.48, 0.1, 0.12),
    tail_len=0.8, tail_r=0.042, tail_bush=0.45, tail_angle=-60, tail_curl=45,
    # grey-brown coat and a bare pinkish face as in the N. Tamura restoration (inferred)
    coat=(0.42, 0.38, 0.34), back=(0.30, 0.27, 0.24), pale=(0.66, 0.62, 0.56), pale_amt=0.6,
    voxel=0.0095, max_tris=10000, ground=(0.32, 0.40, 0.24),
)


if __name__ == "__main__":
    q.main(SPEC)

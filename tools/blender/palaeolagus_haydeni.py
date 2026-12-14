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
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

SPEC = q.Spec(
    name="PalaeolagusHaydeni",
    length=0.3, shoulder=0.205, hip=0.265, width=0.095, depth=0.105, belly=1.1, arch=0.06,
    fore_r=0.02, hind_r=0.046, shin=0.5, foot="paw", foot_r=0.022, toes=4, hock=0.9, stride=0.03,
    neck_len=0.035, neck_angle=35, neck_r=0.065,
    head_len=0.15, head_w=0.4, head_h=0.42, snout=0.36, snout_r=(0.34, 0.26), snout_tilt=30, jaw=0.6, jaw_r=0.2,
    ear=0.72, ear_angle=14, eye=0.13, eye_pos=(0.34, -0.12, 0.16), nose_col=(0.30, 0.22, 0.20),
    tail_len=0.04, tail_r=0.035, tail_angle=35, tail_tuft=0.04,
    coat=(0.50, 0.42, 0.32), back=(0.38, 0.32, 0.25), pale=(0.88, 0.84, 0.76), pale_amt=0.85,
    voxel=0.004, max_tris=9000, ground=(0.45, 0.45, 0.32),
)


def extra(b, L):
    """Long rabbit hind feet resting flat on the ground (crouched lagomorph stance)."""
    s = L.s
    mid = (L.sh + L.hp) * 0.5
    # rounded, arched back: one smooth egg over the trunk hides the kink of the 3-point back tube
    b.add(nh.ellipsoid((0, mid.y + 0.02, mid.z + s.depth * 0.4 + s.arch * 0.6), (s.width * 1.02, s.length * 0.68, s.depth * 0.8), subdivisions=4), s.coat)
    for x in (-1, 1):
        px = x * s.width * 1.05
        b.add(nh.ellipsoid((px, L.hp.y - 0.02, 0.018), (0.024, 0.075, 0.018)), s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

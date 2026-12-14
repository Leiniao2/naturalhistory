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

SPEC = q.Spec(
    name="CoryphodonEocaenus",
    # ~1 m at the shoulder, ~2.25 m long, 340-700 kg (Wikipedia; Uhen & Gingerich 1995): a broad,
    # deep barrel on short, stout columnar legs with five-toed spreading feet, a big head with a short,
    # broad muzzle and long tusk-like upper canines, a short tail
    length=0.92, shoulder=0.9, hip=0.95, arch=0.03, width=0.31, depth=0.28, belly=1.12,
    fore_r=0.095, hind_r=0.11, shin=0.8, foot="pad", foot_r=0.085, hock=0.0, stride=0.07,
    neck_len=0.16, neck_angle=8, neck_r=0.19,
    head_len=0.42, head_w=0.42, head_h=0.36, snout=0.3, snout_r=(0.36, 0.29), snout_flat=1.3, snout_tilt=14,
    jaw=0.9, jaw_r=0.26, ear=0.11, ear_shape="round", eye=0.05, eye_pos=(0.36, -0.22, 0.14),
    tail_len=0.26, tail_r=0.045, tail_angle=-55,
    horns=[Horn(base=(0.2, -0.74, -0.2), direction=(0.25, -0.2, -1), length=0.32, radius=0.06, bend=0.5,
                bend_dir=(0.3, -0.6, 0.4), color=(0.88, 0.84, 0.72))],
    coat=(0.36, 0.31, 0.27), back=(0.28, 0.24, 0.21), pale=(0.50, 0.44, 0.38), pale_amt=0.6, skin=0.5, fur=0.4,
    voxel=0.014, max_tris=15000, ground=(0.36, 0.42, 0.28),
)


def extra(b, L):
    """A full barrel, columnar legs, deep chest, a neck without a crease, blunt spreading toes."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    # a barrel: fills the waist between the shoulder and haunch masses (it read as a peanut from above)
    b.add(q.nh.ellipsoid((0, mid.y, mid.z - s.depth * 0.55), (s.width * 1.0, s.length * 0.42, s.depth * 0.85)), s.coat)
    P.brisket(b, L, drop=0.2)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 5, 5, spread=0.9)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

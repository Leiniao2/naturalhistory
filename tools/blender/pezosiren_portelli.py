"""
Procedural Pezosiren portelli (middle Eocene, ~50 Ma, Jamaica) for map colonies.
Built with nh_pal_quad.py.

The 'walking sea cow': an early sirenian about 2.1 m long that still had four short,
sturdy legs able to carry it on land, with a heavy barrel body of dense bone like a
small hippo, a thick tail and the down-turned, fleshy snout of a manatee for grazing
sea grass in shallow coastal water. Skin: grey-brown, wrinkled (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pezosiren_portelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PezosirenPortelli.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402

SPEC = q.Spec(
    name="PezosirenPortelli",
    # ~2.1 m long (Domning 2001): a long, deep, heavy-ribbed barrel on short stout legs (hippo- or
    # pig-like), the belly low; a sirenian head with a down-turned, fleshy, bristly snout; a long,
    # thick, tapering tail without a fluke
    length=1.0, shoulder=0.80, hip=0.82, width=0.29, depth=0.27, belly=1.1,
    fore_r=0.08, hind_r=0.09, shin=0.82, foot="pad", foot_r=0.07, hock=0.0, stride=0.08,
    neck_len=0.12, neck_angle=0, neck_r=0.18,
    head_len=0.38, head_w=0.40, head_h=0.38, snout=0.6, snout_r=(0.38, 0.36), snout_tilt=45,
    head_tilt=8, jaw=0.5, jaw_r=0.2,
    ear=0.0, eye=0.04, eye_pos=(0.30, -0.22, 0.18), nose_col=(0.30, 0.28, 0.26),
    tail_len=0.72, tail_r=0.12, tail_angle=-32, tail_bush=0.25,
    coat=(0.42, 0.40, 0.37), back=(0.32, 0.31, 0.29), pale=(0.58, 0.55, 0.50), pale_amt=0.6,
    skin=0.8, fur=0.2, voxel=0.014, max_tris=14000, ground=(0.55, 0.52, 0.40),
)


def extra(b, L):
    """A full barrel (no waist between shoulder and haunch), columnar legs, short toes."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    b.add(q.nh.ellipsoid((0, mid.y, mid.z - s.depth * 0.3), (s.width * 1.0, s.length * 0.45, s.depth * 0.78)), s.coat)
    # the thick tail root runs on from the haunches (no collar)
    b.add(q.nh.ellipsoid(tuple(L.hp + q.Vector((0, s.length * 0.22, -s.depth * 0.35))), (s.width * 0.62, s.length * 0.25, s.depth * 0.6)), s.coat)
    P.brisket(b, L, drop=0.15)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.95)
    P.toes(b, L, 4, 4, spread=0.8)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)

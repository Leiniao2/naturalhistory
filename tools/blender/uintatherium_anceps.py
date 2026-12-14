"""
Procedural Uintatherium anceps (North America, middle Eocene, ~46-40 Ma) for map colonies. Built with nh_pal_quad.py.

A rhino-sized dinoceratan about 4 m long and 1.5 m at the shoulder with
heavy, columnar legs on broad padded feet. Its long, low skull carries three pairs
of blunt, skin-covered bony knobs (on the nose tip, above the eyes and at the back
of the skull), and the males have long, sabre-like upper canines. Skin: grey-brown,
nearly hairless (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/uintatherium_anceps.py -- [--render out.png]

Output: Assets/Resources/Models/Species/UintatheriumAnceps.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

KNOB = (0.42, 0.37, 0.32)       # skin-covered bony knobs: the same hide as the head, a little darker

SPEC = q.Spec(
    name="UintatheriumAnceps",
    # shoulder 1.5 m, body 3.3-4 m (Wikipedia; Marsh 1886 skeletal, Yale and Smithsonian mounts):
    # shoulder / length ~0.4, broad deep barrel, short columnar legs on padded feet
    length=1.1, shoulder=1.08, hip=0.98, width=0.3, depth=0.29, hump=0.04, belly=1.08,
    fore_r=0.105, hind_r=0.12, shin=0.8, foot="pad", foot_r=0.095, hock=0.0, stride=0.08,
    neck_len=0.26, neck_angle=4, neck_r=0.18,
    head_len=0.44, head_w=0.34, head_h=0.3, snout=1.0, snout_r=(0.24, 0.19), snout_tilt=6, head_tilt=-4,
    jaw=0.85, jaw_r=0.2, ear=0.12, ear_shape="round", eye=0.045, eye_pos=(0.3, -0.3, 0.06),
    tail_len=0.25, tail_r=0.04, tail_angle=-60, tail_tuft=0.03,
    horns=[
        # three pairs of blunt, skin-covered bony knobs: nasal (snout tip, small), maxillary (in front
        # of the eyes, tall), parietal (back of the skull, the largest, leaning out and back)
        Horn(base=(0.12, -1.08, 0.08), direction=(0.25, -0.5, 1), length=0.14, radius=0.07, tip=0.75, fuse=True,
             material="skin", color=KNOB),
        Horn(base=(0.2, -0.62, 0.14), direction=(0.4, -0.1, 1), length=0.3, radius=0.09, tip=0.75, fuse=True,
             material="skin", color=KNOB),
        Horn(base=(0.2, 0.1, 0.24), direction=(0.45, 0.3, 1), length=0.4, radius=0.12, tip=0.7, flat=0.7, fuse=True,
             material="skin", color=KNOB),
        # the male's sabre-like upper canines, sheathed by the lower-jaw flange
        Horn(base=(0.19, -0.78, -0.2), direction=(0.1, 0.1, -1), length=0.44, radius=0.045, flat=0.55, bend=0.35,
             bend_dir=(0, 1, 0), color=(0.88, 0.84, 0.72)),
    ],
    coat=(0.46, 0.41, 0.36), back=(0.36, 0.32, 0.28), pale=(0.58, 0.53, 0.47), pale_amt=0.6, skin=0.6, fur=0.3,
    voxel=0.014, max_tris=16000, ground=(0.50, 0.47, 0.32),
)


def extra(b, L):
    """Lower-jaw flanges guarding the canines, columnar legs, deep chest, toes."""
    k = L.s.head_len
    for sx in (-1, 1):
        b.add(q.nh.ellipsoid(L.h(sx * 0.15, -0.7, -0.5), (0.045 * k, 0.15 * k, 0.2 * k)), L.s.coat)
    P.brisket(b, L, drop=0.2)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 4, 3)

if __name__ == "__main__":
    q.main(SPEC, extra=extra)

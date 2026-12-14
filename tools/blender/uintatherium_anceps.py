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
    head_len=0.44, head_w=0.34, head_h=0.3, snout=1.0, snout_r=(0.23, 0.15), snout_flat=1.2, snout_tilt=6, head_tilt=-4,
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
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): small eyes set in under a brow, side nostrils, lip line, cupped ears
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.12, 0.08, 0.05), nostril_style="side",
    nostril_spread=1.7, nostril_z=0.6, nostril_back=0.12, cheek=0.12, lip=0.015, lip_corner=0.1, face_res=1, brow=0.7, nostrils=0.25,
    lip_r=0.04, ear_cup=0.4, ear_turn=25,
)


def face(b, L):
    """Dinocerate face (Marsh's Dinoceras / Uintatherium skulls): a long, flat-topped head, the
    skull roof dished between raised side rims that run from the parietal knobs over the eyes to
    the maxillary knobs and on to the nasal knobs; the long nasal bones form a flat shelf that
    overhangs the nostrils and a broad, mobile upper lip; heavy cheekbones."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(q.nh.tube([h(sx * 0.2, 0.08, 0.2), h(sx * 0.21, -0.3, 0.18), h(sx * 0.19, -0.62, 0.12),
                         h(sx * 0.13, -1.05, 0.05)], [0.08 * k, 0.075 * k, 0.07 * k, 0.05 * k], sides=10), c)
    # the nasal shelf: broad, thin, slightly upturned at its blunt front
    b.add(q.nh.tube([h(0, -0.7, 0.06), h(0, -1.05, 0.02), h(0, -1.3, 0.0)],
                    [0.16 * k, 0.15 * k, 0.11 * k], sides=14, scale_xy=(1.0, 0.42)), c)
    b.add(E(h(0, -1.31, 0.0), (0.12 * k, 0.07 * k, 0.05 * k)), c)
    # broad, deep upper lip below and just behind the shelf front, lower lip set back under it
    b.add(E(h(0, -1.22, -0.22), (0.17 * k, 0.13 * k, 0.13 * k)), c)
    b.add(E(h(0, -1.12, -0.33), (0.13 * k, 0.12 * k, 0.07 * k)), c)


def extra(b, L):
    """Lower-jaw flanges guarding the canines, columnar legs, deep chest, toes."""
    k = L.s.head_len
    face(b, L)
    for sx in (-1, 1):
        b.add(q.nh.ellipsoid(L.h(sx * 0.15, -0.7, -0.5), (0.045 * k, 0.15 * k, 0.2 * k)), L.s.coat)
    P.brisket(b, L, drop=0.2)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 4, 3)

def surface(bm, L):
    """The dished skull roof between the knob rims, and the nasal notch under the shelf."""
    q.sculpt(bm, L, (0, -0.45, 0.2), (0.14, 0.5, 0.12), -0.06, axis=(0, 0, 1), res=1)
    q.sculpt(bm, L, (0.17, -1.14, -0.09), (0.09, 0.15, 0.06), -0.07, axis=(1, 0, 0), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)

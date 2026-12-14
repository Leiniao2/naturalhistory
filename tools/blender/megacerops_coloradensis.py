"""
Procedural Megacerops coloradensis (North America, late Eocene, ~38-34 Ma) for map colonies. Built with nh_pal_quad.py.

A brontothere ("thunder beast"), a rhino-like relative of horses about 2.5 m
at the shoulder, with a hump over the shoulders and a blunt, forked bony horn on
the end of its nose, larger in males, probably used in shoving contests. Columnar
legs on broad feet. Skin: grey-brown, nearly hairless (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megacerops_coloradensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegaceropsColoradensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

SPEC = q.Spec(
    name="MegaceropsColoradensis",
    # shoulder 2.5 m on a ~4.6-5 m body (Wikipedia; Smithsonian mount): shoulder/length ~0.5;
    # broad barrel trunk, deep chest, the back sloping from the withers hump to the hips
    length=1.05, shoulder=1.26, hip=1.05, width=0.3, depth=0.31, hump=0.1, belly=1.05,
    fore_r=0.115, hind_r=0.13, shin=0.8, foot="pad", foot_r=0.1, hock=0.0, stride=0.08,
    neck_len=0.32, neck_angle=-32, neck_r=0.19,
    head_len=0.47, head_w=0.4, head_h=0.3, snout=1.0, snout_r=(0.25, 0.17), snout_flat=1.15, snout_tilt=10, head_tilt=-8,
    jaw=0.85, jaw_r=0.2, ear=0.11, ear_angle=35, eye=0.05, eye_pos=(0.32, -0.26, 0.06),
    tail_len=0.32, tail_r=0.04, tail_angle=-70, tail_tuft=0.03,
    # the blunt, Y-shaped, skin-covered bony horn pair at the front of the nasals (up to 43 cm),
    # flattened front-to-back, diverging up and slightly forward from one shared root
    horns=[Horn(base=(0.06, -1.0, 0.1), direction=(0.75, -0.15, 1), length=0.5, radius=0.13, tip=0.85, flat=1.4,
                fuse=True, material="skin", color=(0.42, 0.37, 0.31))],
    coat=(0.47, 0.41, 0.35), back=(0.37, 0.32, 0.27), pale=(0.58, 0.52, 0.45), pale_amt=0.6, skin=0.6, fur=0.3,
    voxel=0.014, max_tris=16000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): rhino-like face, small eyes set in under a brow, side nostrils, lips, cupped pointed ears
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.12, 0.08, 0.05), nostril_style="side",
    nostril_spread=1.7, nostril_z=0.5, nostril_back=0.13, cheek=0.13, lip=0.015, lip_corner=0.1, face_res=1, brow=0.6, nostrils=0.3,
    lip_r=0.05, ear_cup=0.5, ear_shape="point", ear_turn=30,
)


def face(b, L):
    """Brontothere face (Megacerops skulls and mounts): the skull roof high at the back, dishing
    down over the orbits and rising again into the horn root; wide flaring cheekbones; the
    nostrils in a deep notch under the horn root; a broad rhino-like upper lip in front."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    b.add(E(h(0, 0.1, 0.25), (0.26 * k, 0.3 * k, 0.17 * k)), c)
    for sx in (-1, 1):
        b.add(E(h(sx * 0.3, -0.32, -0.1), (0.1 * k, 0.27 * k, 0.12 * k)), c)
    b.add(E(h(0, -1.27, -0.33), (0.18 * k, 0.13 * k, 0.14 * k)), c)
    b.add(E(h(0, -1.35, -0.4), (0.08 * k, 0.07 * k, 0.08 * k)), c)
    b.add(E(h(0, -1.12, -0.46), (0.13 * k, 0.13 * k, 0.07 * k)), c)


def surface(bm, L):
    """The dished face between the eyes and the horn root, and the nasal notch."""
    q.sculpt(bm, L, (0, -0.58, 0.16), (0.26, 0.34, 0.16), -0.1, axis=(0, 0, 1), res=1)
    q.sculpt(bm, L, (0.19, -1.14, -0.13), (0.09, 0.15, 0.07), -0.05, axis=(1, 0, 0), res=1)


def extra(b, L):
    """Shared horn root on the nasals, columnar legs (no knee groove), deep chest, toes."""
    k = L.s.head_len
    b.add(q.nh.ellipsoid(L.h(0, -0.98, 0.08), (0.17 * k, 0.14 * k, 0.12 * k)), (0.42, 0.37, 0.31))
    face(b, L)
    P.brisket(b, L, drop=0.22)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 3, 3)

if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)

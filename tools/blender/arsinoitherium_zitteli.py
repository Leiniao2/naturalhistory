"""
Procedural Arsinoitherium zitteli (North and East Africa, late Eocene to early Oligocene, ~36-30 Ma) for map colonies. Built with nh_pal_quad.py.

A rhino-like embrithopod about 3 m long and 1.8 m at the shoulder, related
to elephants and hyraxes. Two enormous, hollow conical horns rose side by side
from the top of its nose, with a small pair of knobs behind them. Columnar legs
on short, splayed feet suited soft ground in coastal swamp forests. Skin: dark
grey-brown (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/arsinoitherium_zitteli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArsinoitheriumZitteli.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

HORN = (0.30, 0.27, 0.23)       # keratin sheath (inferred): dark grey-brown root, paler worn tips
HORN_TIP = (0.52, 0.48, 0.42)

SPEC = q.Spec(
    name="ArsinoitheriumZitteli",
    # 1.75 m at the shoulder, 3 m long (Wikipedia; NHM London mount): tall pillar legs under a
    # short, deep, broad trunk; head small and long, carried low
    length=0.9, shoulder=1.1, hip=1.0, width=0.29, depth=0.32, belly=1.08, hump=0.03,
    fore_r=0.105, hind_r=0.12, shin=0.82, foot="pad", foot_r=0.095, hock=0.0, stride=0.08,
    neck_len=0.26, neck_angle=-22, neck_r=0.17,
    head_len=0.42, head_w=0.36, head_h=0.34, snout=0.72, snout_r=(0.27, 0.22), snout_flat=1.05, snout_tilt=22, head_tilt=-4,
    jaw=0.85, jaw_r=0.2, ear=0.18, ear_angle=30, eye=0.05, eye_pos=(0.32, -0.2, 0.06),
    tail_len=0.25, tail_r=0.04, tail_angle=-65,
    horns=[
        # the two huge, hollow, conical horns side by side over the nose, fused at the root, rising
        # forward and up about a skull length (to ~0.7 m), probably keratin-sheathed like bovid horns
        Horn(base=(0.13, -0.6, 0.12), direction=(0.12, -1.0, 1), length=1.05, radius=0.24, bend=0.25,
             bend_dir=(0.05, 0.6, 0.3), fuse=True, tip=0.18, material="horn", color=HORN, tip_color=HORN_TIP),
        # the small knob-like pair over the eyes
        Horn(base=(0.17, -0.12, 0.28), direction=(0.35, -0.2, 1), length=0.14, radius=0.07, tip=0.6, fuse=True,
             material="skin", color=(0.36, 0.33, 0.29)),
    ],
    coat=(0.40, 0.36, 0.32), back=(0.32, 0.29, 0.26), pale=(0.54, 0.49, 0.44), pale_amt=0.6, skin=0.6, fur=0.3,
    voxel=0.014, max_tris=16000, ground=(0.36, 0.42, 0.28),
    # face pass 2026-12-14 (nh_pal_quad opt-in face params; Anton restoration, Teylers and NHM skulls):
    # small eyes set in under a brow below the horn roots, nostrils at the front of a short, deep,
    # blunt muzzle, a heavy upper lip and mouth line, cupped pointed ears
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.12, 0.08, 0.05), brow=0.6, cheek=0.12,
    nostrils=0.22, nostril_style="side", nostril_spread=1.8, nostril_z=0.25, lip=0.015, lip_r=0.06,
    lip_corner=0.05, face_res=1, ear_cup=0.5, ear_shape="point", ear_turn=30, ear_pos=(0.25, 0.05, 0.3),
)


def extra(b, L):
    """The fused horn root over the nasals, columnar legs (no knee groove), deep chest, toes."""
    k = L.s.head_len
    b.add(q.nh.ellipsoid(L.h(0, -0.62, 0.12), (0.26 * k, 0.22 * k, 0.16 * k)), L.s.coat)
    # face (Anton restoration): a bulbous, mobile upper lip at the front of the short deep muzzle,
    # the lower lip set back under it, deep cheeks over the jaw below the eye
    c, h, E = L.s.coat, L.h, q.nh.ellipsoid
    b.add(E(h(0, -0.98, -0.45), (0.2 * k, 0.15 * k, 0.16 * k)), c)
    b.add(E(h(0, -0.84, -0.6), (0.13 * k, 0.13 * k, 0.07 * k)), c)
    for sx in (-1, 1):
        b.add(E(h(sx * 0.2, -0.25, -0.25), (0.13 * k, 0.24 * k, 0.17 * k)), c)
    P.brisket(b, L, drop=0.2)
    P.neck_fill(b, L)
    P.pillar_legs(b, L)
    P.toes(b, L, 5, 5, spread=0.9)

if __name__ == "__main__":
    q.main(SPEC, extra=extra)

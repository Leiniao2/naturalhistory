"""
Procedural Hyaenodon horridus (North America, late Eocene to Oligocene, ~37-30 Ma) for map colonies. Built with nh_pal_quad.py.

A wolf-sized hyaenodont, one of the creodont-grade carnivores unrelated to
modern dogs and cats. It had a big, long and narrow head with shearing teeth,
slim legs, five-toed feet and a long tail. Coat: dull grey-brown with a darker
back (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hyaenodon_horridus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HyaenodonHorridus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

SPEC = q.Spec(
    name="HyaenodonHorridus",
    # body ~107 cm with a 29 cm skull (Wikipedia, after Mellett 1977), shoulder ~0.6-0.8 m:
    # deep chest, digitigrade running legs, big long head, long tail
    length=0.8, shoulder=0.8, hip=0.76, width=0.18, depth=0.2, belly=0.95,
    fore_r=0.06, hind_r=0.07, shin=0.58, foot="paw", foot_r=0.045, toes=4, hock=0.6, stride=0.1,
    neck_len=0.3, neck_angle=32, neck_r=0.11,
    head_len=0.4, head_w=0.33, head_h=0.37, snout=0.78, snout_r=(0.3, 0.155), snout_flat=0.8, snout_tilt=6,
    muzzle="carnivore", jaw=0.95, jaw_r=0.17, ear=0.26, ear_angle=18, eye=0.062, eye_pos=(0.27, -0.3, 0.12),
    nose_col=(0.06, 0.05, 0.05),
    tail_len=0.66, tail_r=0.05, tail_angle=-28, tail_curl=55,
    horns=[Horn(base=(0.075, -1.1, -0.2), direction=(0.05, -0.1, -1), length=0.1, radius=0.022,
                color=(0.9, 0.86, 0.75))],
    coat=(0.50, 0.41, 0.30), back=(0.33, 0.26, 0.19), pale=(0.72, 0.64, 0.52), pale_amt=0.7, dark_legs=0.4,
    stripes=8, stripe_col=(0.24, 0.17, 0.11), stripe_amt=0.65,
    voxel=0.011, max_tris=12000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): dog-like face, eyes set in under a brow, nose leather with side nostrils, long lip line, cupped pointed ears
    eye_style="set", eye_fwd=0.42, eye_sink=0.45, lid=0.2, iris=(0.25, 0.15, 0.06), brow=0.5,
    nose_pad=0.75, nostrils=0.22, nostril_style="side", lip=0.012, lip_corner=-0.25, face_res=1,
    cheek=0.09,
    ear_cup=0.6, ear_turn=35,
)


def face(b, L):
    """Dog-like hyaenodont face (H. horridus skull, Bogdanov restorations; wolf as the face analogue):
    zygomatic cheeks flaring behind the eyes, a long
    muzzle with flat sides that stays deep to its blunt end, upper lips covering the lower jaw."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.27, -0.12, -0.06), (0.1 * k, 0.24 * k, 0.13 * k)), c)
        b.add(E(h(sx * 0.1, -0.82, -0.19), (0.055 * k, 0.24 * k, 0.09 * k)), c)


def extra(b, L):
    """Deep chest and a filled neck base (earlier builds were too narrow and shallow)."""
    face(b, L)
    P.brisket(b, L, drop=0.18, size=0.8)
    P.neck_fill(b, L)


def surface(bm, L):
    """A mild stop: the muzzle root dips a little between the eyes below the forehead."""
    q.sculpt(bm, L, (0, -0.5, 0.25), (0.16, 0.14, 0.12), -0.03, axis=(0, 0, 1), res=1)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)

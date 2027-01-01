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

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="HyaenodonHorridusRest" if REST else "HyaenodonHorridus",
    rest=REST,
    # body ~107 cm with a 29 cm skull (Wikipedia, after Mellett 1977), shoulder ~0.6-0.8 m:
    # deep chest, digitigrade running legs, big long head, long tail
    length=0.8, shoulder=0.8, hip=0.76, width=0.18, depth=0.2, belly=0.95,
    fore_r=0.068, hind_r=0.08, shin=0.6, foot="paw", foot_r=0.058, toes=5, hock=0.6, stride=0.1,
    neck_len=0.28, neck_angle=22, neck_r=0.125,
    head_len=0.37, head_w=0.28, head_h=0.32, snout=0.70, snout_r=(0.29, 0.13), snout_flat=0.62, snout_tilt=6,
    muzzle="carnivore", jaw=0.95, jaw_r=0.17, ear=0.0, ear_angle=18, eye=0.072, eye_pos=(0.27, -0.3, 0.12),
    nose_col=(0.06, 0.05, 0.05),
    tail_len=0.66, tail_r=0.062, tail_angle=-28, tail_curl=55,
    horns=[Horn(base=(0.06, -0.93, -0.19), direction=(0.05, -0.1, -1), length=0.09, radius=0.022,
                color=(0.9, 0.86, 0.75))],
    coat=(0.55, 0.44, 0.30), fur=0.5, back=(0.33, 0.26, 0.19), pale=(0.72, 0.64, 0.52), pale_amt=0.7, dark_legs=0.4,
    stripes=8, stripe_col=(0.24, 0.17, 0.11), stripe_amt=0.65,
    voxel=0.011, max_tris=12000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): dog-like face, eyes set in under a brow, nose leather with side nostrils, long lip line, cupped pointed ears
    eye_style="set", eye_fwd=0.42, eye_sink=0.45, lid=0.2, iris=(0.25, 0.15, 0.06), brow=0.5,
    nose_pad=0.6, nostrils=0.22, nostril_style="side", lip=0.012, lip_corner=-0.25, face_res=1,
    cheek=0.09,
)


def face(b, L):
    """Dog-like hyaenodont face (H. horridus skull, Bogdanov restorations; wolf as the face analogue):
    zygomatic cheeks flaring behind the eyes, a long
    muzzle with flat sides that stays deep to its blunt end, upper lips covering the lower jaw."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    # long, low cranium: the temporal muscles fill a wedge from the sagittal crest down to the
    # cheekbones, so the head tapers smoothly into the muzzle instead of a ball on a tube
    b.add(E(h(0, 0.02, 0.06), (0.22 * k, 0.42 * k, 0.24 * k)), c)
    b.add(E(h(0, -0.26, 0.02), (0.19 * k, 0.30 * k, 0.20 * k)), c)
    b.add(q.nh.tube([h(0, 0.28, 0.2), h(0, 0.0, 0.29), h(0, -0.25, 0.2)], [0.03 * k, 0.05 * k, 0.03 * k], sides=10), c)
    for sx in (-1, 1):
        b.add(E(h(sx * 0.24, -0.14, -0.06), (0.09 * k, 0.24 * k, 0.12 * k)), c)
    # short rounded ears fused into the head (Tamura, Bogdanov); the builder's loose cupped-ear shells bake black
    import math
    from mathutils import Matrix
    for sx in (-1, 1):
        ear = E((0, 0, 0), (0.045 * k, 0.15 * k, 0.19 * k), subdivisions=3)
        nh = q.nh
        nh.transform(ear, Matrix.Translation((0, 0, 0.15 * k)))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 35), 4, "Z"))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 20), 4, "Y"))
        nh.transform(ear, Matrix.Rotation(math.radians(-15), 4, "X"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.17, 0.2, 0.22)))
        b.add(ear, c)
        b.add(E(h(sx * 0.07, -0.74, -0.18), (0.045 * k, 0.24 * k, 0.075 * k)), c)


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

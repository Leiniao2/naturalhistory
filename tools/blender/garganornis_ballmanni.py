"""
Procedural Garganornis ballmanni (the Gargano and Scontrone palaeo-islands, southern Italy,
late Miocene, ~9-5.5 Ma) for map colonies.

A giant flightless goose, the largest waterfowl known, weighing some 15-22 kg (heavier
than any living duck, goose or swan): a product of island gigantism on the Miocene
Mediterranean islands, where it had no mammal predators. Its wings were too weak and
stiff-wristed to fly with, but some fossil wing bones carry a small bony knob at the
wrist like the spurs living swans and geese use to batter rivals, so Garganornis likely
fought its own kind by striking with its wings rather than biting. Plumage unknown, shown
grey-brown like most living geese.
Built with nh_pal_bird.py (webbed wading-bird feet, duck-flat bill) + a bony wrist knob.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/garganornis_ballmanni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GarganornisBallmanni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402

NAME = "GarganornisBallmanni"
KNOB = (0.86, 0.82, 0.72)


def bill(b, s, bb):
    """A goose's bill: shorter and deeper at the base than a dabbling duck's, still flat
    and broad with a rounded nail at the tip."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    keys = [(0.0, 0.0, 0.58, 0.60), (0.25, 0.05, 0.46, 0.56), (0.55, 0.08, 0.36, 0.54),
            (0.8, 0.10, 0.30, 0.52), (0.95, 0.105, 0.28, 0.44), (1.0, 0.11, 0.26, 0.34)]
    for (u0, d0, h0, w0), (u1, d1, h1, w1) in zip(keys, keys[1:]):
        p0 = bb + Vector((0, -L * u0, -H * d0))
        p1 = bb + Vector((0, -L * u1, -H * d1))
        r0, r1 = max(s.voxel * 1.1, H * h0), max(s.voxel * 1.1, H * h1)
        b.add(nh.tube([tuple(p0), tuple(p1)], [r0, r1], sides=18,
                      scale_xy=(W * (w0 + w1) / (h0 + h1) / H, 1.0)), s.beak_col)
    wings_with_knob(b, s)


def eye(mb, e, sx, s, hc):
    e = e + Vector((-sx * s.eye_r * 0.4, 0, 0))
    mb.add(nh.ellipsoid(tuple(e), (s.eye_r * 0.9, s.eye_r, s.eye_r)), (0.04, 0.03, 0.03))


def wings_with_knob(b, s):
    """Folded wings over the flanks, each with a small bony knob at the carpal (wrist) joint,
    the weapon Garganornis likely battered rivals with."""
    bx, by, bz = s.body
    for sx in (-1, 1):
        w0 = Vector((0, 0, s.body_z)) + nb._rot_x(Vector((sx * bx * 0.85, -by * 0.35, bz * 0.3)), s.body_pitch)
        w1 = w0 + Vector((sx * 0.01, s.wing, -s.wing * 0.25))
        w = nh.ellipsoid((0, 0, 0), (bx * 0.40, by * 0.95, bz * 0.52), subdivisions=3)
        nh.transform(w, nh.Matrix.Rotation(math.radians(-8), 4, "X"))
        nh.transform(w, nh.Matrix.Rotation(math.radians(sx * 4), 4, "Z"))
        nh.transform(w, nh.Matrix.Translation((sx * bx * 0.60, by * 0.25, s.body_z + bz * 0.36)))
        b.add(w, s.wing_col)
        knob = w1.lerp(w0, 0.08) + Vector((sx * bx * 0.05, 0, 0.01))
        b.add(nh.ellipsoid(tuple(knob), (0.045, 0.05, 0.04), subdivisions=2), KNOB, alpha=nh.HORN_ALPHA)


SPEC = nb.Spec(
    name=NAME,
    body=(0.195, 0.37, 0.205), body_z=0.70, body_pitch=5,
    neck_len=0.37, neck_r=0.072, neck_lean=22, head_r=0.075,
    beak_len=0.135, beak_h=0.075, beak_w=0.095, beak_fn=bill,
    leg_len=0.46, leg_r=0.040, thigh_r=0.10, toe_len=0.145, web=True,
    wing=0.20, tail=0.11,
    plumage=(0.52, 0.49, 0.44), back=(0.34, 0.31, 0.27), wing_col=(0.30, 0.28, 0.25),
    head_col=(0.40, 0.38, 0.34),
    beak_col=(0.20, 0.18, 0.16), leg_col=(0.62, 0.42, 0.22), eye_r=0.016, eye_fn=eye, shaggy=0.25,
    voxel=0.013, max_tris=13000, ground=(0.45, 0.48, 0.40),
)

if __name__ == "__main__":
    nb.main(SPEC)

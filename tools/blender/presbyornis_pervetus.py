"""
Procedural Presbyornis pervetus (North America, late Paleocene to early Eocene,
~60-50 Ma) for map colonies. Built with nh_pal_bird.py.

An early relative of ducks and screamers, about the size of a goose, with a
duck-like, broad flat bill on a long neck and long, wader-like legs, so it looked
like a cross between a duck and a flamingo. It lived in large colonies around
shallow, salty lakes such as Wyoming's Green River lakes, filtering plankton
and plants with its bill. Plumage: pale grey-brown with darker wings (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/presbyornis_pervetus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PresbyornisPervetus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_bird as nb  # noqa: E402
import nh_model as nh  # noqa: E402
import math  # noqa: E402

WING = (0.20, 0.19, 0.18)
from mathutils import Vector  # noqa: E402


def bill(b, s, bb):
    """A dabbling duck's bill (nh_pal_bird's beak_fn): long, flat and spatulate, about as wide
    as the head, the culmen nearly straight, the sides parallel and a little wider before the
    rounded tip, which carries a small nail. Not a heron's pointed wedge."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    # (along, drop, half-depth, half-width): deep only at the base, thin and broad beyond
    keys = [(0.0, 0.0, 0.55, 0.55), (0.2, 0.05, 0.42, 0.52), (0.45, 0.09, 0.32, 0.52),
            (0.7, 0.11, 0.27, 0.56), (0.88, 0.12, 0.25, 0.55), (0.96, 0.12, 0.26, 0.48), (1.0, 0.12, 0.24, 0.36)]
    for (u0, d0, h0, w0), (u1, d1, h1, w1) in zip(keys, keys[1:]):
        p0 = bb + Vector((0, -L * u0, -H * d0))
        p1 = bb + Vector((0, -L * u1, -H * d1))
        r0, r1 = max(s.voxel * 1.1, H * h0), max(s.voxel * 1.1, H * h1)
        b.add(nh.tube([tuple(p0), tuple(p1)], [r0, r1], sides=20,
                      scale_xy=(W * (w0 + w1) / (h0 + h1) / H, 1.0)), s.beak_col)
    wings(b, s)


def eye(mb, e, sx, s, hc):
    """A small dark duck eye set into the side of the head (no yellow ring: it read as goggles)."""
    e = e + Vector((-sx * s.eye_r * 0.4, 0, 0))
    mb.add(nh.ellipsoid(tuple(e), (s.eye_r * 0.9, s.eye_r, s.eye_r)), (0.04, 0.03, 0.03))


def wings(b, s):
    """Long folded wings (dark, after the Wikipedia restoration) lying over the flanks and back,
    their primaries crossing past the short tail. The builder's own folded wing (wing=0 here) was
    a thin tube buried in the body that showed only as a small patch."""
    bx, by, bz = s.body
    for sx in (-1, 1):
        w = nh.ellipsoid((0, 0, 0), (bx * 0.42, by * 0.92, bz * 0.5), subdivisions=3)
        nh.transform(w, nh.Matrix.Rotation(math.radians(-8), 4, "X"))
        nh.transform(w, nh.Matrix.Rotation(math.radians(sx * 4), 4, "Z"))
        nh.transform(w, nh.Matrix.Translation((sx * bx * 0.62, by * 0.3, s.body_z + bz * 0.38)))
        b.add(w, WING)

SPEC = nb.Spec(
    name="PresbyornisPervetus",
    body=(0.15, 0.31, 0.15), body_z=0.95, body_pitch=6,
    neck_len=0.40, neck_r=0.04, neck_lean=32, head_r=0.052,
    beak_len=0.13, beak_h=0.05, beak_w=0.075, beak_fn=bill,
    leg_len=0.82, leg_r=0.022, thigh_r=0.06, toe_len=0.1, web=True,
    wing=0.0, tail=0.09,
    plumage=(0.70, 0.67, 0.60), back=(0.45, 0.42, 0.38), wing_col=(0.20, 0.19, 0.18), head_col=(0.62, 0.60, 0.55),
    beak_col=(0.40, 0.36, 0.33), leg_col=(0.55, 0.45, 0.30), eye_r=0.011, eye_fn=eye, shaggy=0.2,
    voxel=0.009, max_tris=10000, ground=(0.50, 0.55, 0.45),
)

if __name__ == "__main__":
    nb.main(SPEC)

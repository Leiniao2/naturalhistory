"""
Procedural Rodhocetus kasranii (middle Eocene, ~47 Ma,
Pakistan) for map colonies.

A protocetid early whale about 3 m long that still had four working legs: short
forelimbs and big hind feet with long webbed toes that it paddled with, a long
narrow snout and a long muscular tail without a fluke. It could probably still
haul out on land, like a sea lion. Colour: dark brown-grey above, pale below
(unknown). Built with nh_pal_whale.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/rodhocetus_kasranii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RodhocetusKasranii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = w.Spec(
    name="RodhocetusKasranii",
    length=2.0, flat=0.95, head_end=0.18, teeth=7, tooth_len=0.02,
    profile=((0.0, 0.014), (0.07, 0.04), (0.16, 0.08), (0.24, 0.1), (0.4, 0.15), (0.6, 0.13), (0.8, 0.085),
             (0.92, 0.055), (1.0, 0.025)),   # long muscular tail, no fluke (Gingerich et al. 2001)
    flipper=(0.3, 0.0, 0.045), hind=(0.6, 0.0, 0.0),      # limbs built in limbs() below
    sides=28, rings=56, smooth_profile=True,
    back=(0.26, 0.24, 0.21), belly=(0.68, 0.63, 0.55), pattern=0.1, eye_r=0.016,
    voxel=0.011, max_tris=12000,
)

def paddle(b, s, ankle, d, side, length, width, toes, col):
    """A long webbed foot: a thin, leaf-shaped web with toe ridges, trailing along d."""
    d = d.normalized()
    for i in range(toes):
        a = (i / (toes - 1) - 0.5) * 0.5
        td = (d + side * a).normalized()
        b.add(nh.tube([tuple(ankle), tuple(ankle + td * length * 0.55), tuple(ankle + td * length)],
                      [width * 0.16, width * 0.12, width * 0.05], sides=8), col)
    mid = ankle + d * length * 0.5
    b.add(nh.ellipsoid(tuple(mid), (width * 0.55, length * 0.5, width * 0.08)), col)   # web


def limbs(b, s):
    """Gingerich et al. 2001: short arms with long webbed hands; long hind legs with very long,
    slender webbed feet (the main paddles), held trailing in the swimming pose."""
    L, c = s.length, s.back
    for sx in (-1, 1):
        # forelimb
        r = w.radius(s, 0.3)
        root = w.axis(s, 0.3) + Vector((sx * r * 0.6, 0, -r * 0.55))
        elbow = root + Vector((sx * 0.09, 0.05, -0.08))
        wrist = elbow + Vector((sx * 0.06, 0.09, -0.03))
        b.add(nh.tube([tuple(root), tuple(elbow), tuple(wrist)], [0.04, 0.028, 0.02], sides=12), c)
        paddle(b, s, wrist, Vector((sx * 0.25, 1, -0.15)), Vector((sx, 0, 0)), 0.13, 0.07, 5, c)
        # hind limb
        r = w.radius(s, 0.6)
        root = w.axis(s, 0.6) + Vector((sx * r * 0.55, 0, -r * 0.45))
        knee = root + Vector((sx * 0.05, -0.02, -0.12))
        ankle = knee + Vector((sx * 0.06, 0.15, -0.03))
        b.add(nh.tube([tuple(root), tuple(knee), tuple(ankle)], [0.055, 0.034, 0.022], sides=12), c)
        paddle(b, s, ankle, Vector((sx * 0.3, 1, 0.05)), Vector((sx, 0, 0)), 0.26, 0.12, 4, c)


if __name__ == "__main__":
    w.main(SPEC, extra=limbs)

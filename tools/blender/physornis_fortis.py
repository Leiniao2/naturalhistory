"""
Procedural Physornis fortis (Patagonia, Argentina, Oligocene, ~29-25 Ma) for map colonies:
one of the largest Paleogene terror birds (Phorusrhacidae), about 2 m tall.

A heavily built, flightless predator: a massive, deep, hooked beak on a thick neck,
a bulky body with tiny wings and strong legs with three forward toes, sturdier
and slower than the later, lankier Kelenken. Shown grey-brown with a darker back
and pale, barred-looking belly (a reconstruction choice). Built with nh_pal_bird.py and its own
hatchet beak (deep, flat-sided, straight-ridged, with a sharp hook at the tip).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/physornis_fortis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhysornisFortis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import gastornis_giganteus as g  # noqa: E402  (its eye and leg-detail parts)
from mathutils import Vector  # noqa: E402


def hatchet_beak(b, s, bb):
    """A phorusrhacid beak (upper and lower jaw as one deep blade): as deep as a third of its length all the way to the hook, flat-sided,
    the ridge (culmen) almost straight, the cutting edge straight, the tip curling sharply down."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    top = bb.z + H * 0.5
    pts, radii = [], []
    n = 9
    for k in range(n + 1):                      # straight deep blade over the first 80 %
        u = 0.74 * k / n
        d = H * (1.0 - 0.38 * u)
        pts.append((0.0, bb.y - L * u, top - H * 0.05 * u - d * 0.5))
        radii.append(d * 0.5)
    # the hook: the ridge turns down through a quarter circle to a point below the cutting edge
    y0, z0 = pts[-1][1], top - H * 0.04
    R = H * 0.62
    for k in range(1, 7):
        a = math.radians(105) * k / 6
        r = max(s.voxel * 1.4, radii[-1] * (1.0 - 0.8 * (k / 6) ** 1.5))
        ridge_y = y0 - R * math.sin(a)
        ridge_z = z0 - R * (1.0 - math.cos(a))
        nrm = Vector((0.0, -math.sin(a), math.cos(a)))   # outward normal of the ridge curve
        c = Vector((0.0, ridge_y, ridge_z)) - nrm * r
        pts.append(tuple(c))
        radii.append(r)
    b.add(nh.tube(pts, radii, sides=20, scale_xy=(W / H, 1.0)), s.beak_col)
    # the gape line along the blade and a nostril slit on each side near the base
    for sx in (-1, 1):
        seam = [(sx * radii[k] * (W / H) * 0.9, pts[k][1], pts[k][2] - radii[k] * 0.35) for k in range(0, n)]
        b.add(nh.tube(seam, [0.0075] * len(seam), sides=6), g.BEAK_SEAM)
        b.add(nh.ellipsoid((sx * radii[1] * (W / H) * 0.85, pts[1][1] - L * 0.04, pts[1][2] + radii[1] * 0.45),
                           (0.013, 0.05, 0.015), subdivisions=2), g.BEAK_SEAM)


SPEC = nb.Spec(
    name="PhysornisFortis",
    body=(0.27, 0.55, 0.28), body_z=1.12, body_pitch=-4,
    neck_len=0.46, neck_r=0.125, neck_lean=48, head_r=0.19,
    beak_len=0.46, beak_h=0.40, beak_w=0.13, beak_hook=1.0, beak_fn=hatchet_beak,
    leg_len=0.9, leg_r=0.08, thigh_r=0.17, toe_len=0.21,
    wing=0.16, tail=0.30,
    plumage=(0.36, 0.33, 0.28), back=(0.22, 0.20, 0.17), pale=(0.72, 0.68, 0.58),
    head_col=(0.30, 0.27, 0.23), beak_col=(0.55, 0.50, 0.40), leg_col=(0.46, 0.42, 0.32), eye_r=0.04, eye_fn=g.eye, extra_fn=g.details,
    bare_cols=(g.BEAK_SEAM, g.CLAW),
    shaggy=0.8, voxel=0.013, max_tris=14000,
)

if __name__ == "__main__":
    nb.main(SPEC)

"""
Procedural Titanis walleri (Pliocene-Early Pleistocene, Florida and Texas) for
map colonies: a heavily built terror bird nearly 2 m tall, one of the few
South American predators to cross into North America.

A stockier, shorter-legged terror bird than its lankier Patagonian relatives:
a massive, deep, hooked beak on a thick neck, a bulky body, and sturdy legs
built for power rather than speed. Grey-brown plumage, a paler barred throat
and breast. Built with nh_neo_bigbird.py and a custom hatchet beak. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/titanis_walleri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TitanisWalleri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as bb  # noqa: E402
from mathutils import Vector  # noqa: E402


def hatchet_beak(base, s):
    """A deep, flat-sided hatchet beak with a nearly straight culmen and a sharp hook, as in
    Physornis/Phorusrhacos, but a touch stockier. Returns a bmesh (nh_neo_bigbird's bill_fn)."""
    L, H, W = s.beak_len, s.beak_h, 0.5
    top = base.z + H * 0.5
    pts, radii = [], []
    n = 9
    for k in range(n + 1):
        u = 0.74 * k / n
        d = H * (1.0 - 0.36 * u)
        pts.append((0.0, base.y - L * u, top - H * 0.05 * u - d * 0.5))
        radii.append(d * 0.5)
    y0, z0 = pts[-1][1], top - H * 0.04
    R = H * 0.60
    for k in range(1, 7):
        a = math.radians(102) * k / 6
        r = max(0.003, radii[-1] * (1.0 - 0.8 * (k / 6) ** 1.5))
        ridge_y = y0 - R * math.sin(a)
        ridge_z = z0 - R * (1.0 - math.cos(a))
        nrm = Vector((0.0, -math.sin(a), math.cos(a)))
        c = Vector((0.0, ridge_y, ridge_z)) - nrm * r
        pts.append(tuple(c))
        radii.append(r)
    return nh.tube(pts, radii, sides=18, scale_xy=(W, 1.0))


SPEC = bb.Spec(
    name="TitanisWalleri",
    detail=True,
    hip=0.78, body=(0.28, 0.56, 0.30), body_tilt=6,
    leg_r=0.085,
    neck=((0, -0.34, 0.14), (0, -0.52, 0.36), (0, -0.56, 0.58)), neck_r=(0.145, 0.125, 0.115),
    head_r=0.195, beak_len=0.44, beak_h=0.38, hook=1.0, bill_fn=hatchet_beak,
    wing=0.16, tail=0.28,
    feather=(0.38, 0.34, 0.28), dark=(0.23, 0.20, 0.16), pale=(0.72, 0.67, 0.56),
    head_col=(0.32, 0.29, 0.24), beak_col=(0.56, 0.50, 0.39), leg_col=(0.48, 0.41, 0.30),
    stride=0.0, shag=0.012, voxel=0.015, max_tris=15000,
)

if __name__ == "__main__":
    bb.main(SPEC)

"""
Procedural Paleopsilopterus itaboraiensis (Paleocene, Itaborai Basin, Brazil)
for map colonies: the earliest known terror bird, a small, flightless hunter
about a metre tall.

A slight, long-legged runner (much smaller and lighter than its later
Patagonian relatives), with a smaller, less massive hooked beak, tiny wings
and a long tail. Grey-brown plumage with a paler belly. Built with
nh_pal_bird.py and a scaled-down hatchet beak. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/paleopsilopterus_itaboraiensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PaleopsilopterusItaboraiensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
from mathutils import Vector  # noqa: E402


def hatchet_beak(b, s, bb):
    """A small, slender phorusrhacid-style beak: much less deep than later terror birds, a
    gently arching culmen, a modest hook at the tip."""
    L, H, W = s.beak_len, s.beak_h, s.beak_w
    top = bb.z + H * 0.5
    pts, radii = [], []
    n = 9
    for k in range(n + 1):
        u = 0.78 * k / n
        d = H * (1.0 - 0.30 * u)
        pts.append((0.0, bb.y - L * u, top - H * 0.05 * u - d * 0.5))
        radii.append(d * 0.5)
    y0, z0 = pts[-1][1], top - H * 0.04
    R = H * 0.55
    for k in range(1, 6):
        a = math.radians(95) * k / 5
        r = max(s.voxel * 1.4, radii[-1] * (1.0 - 0.8 * (k / 5) ** 1.5))
        ridge_y = y0 - R * math.sin(a)
        ridge_z = z0 - R * (1.0 - math.cos(a))
        nrm = Vector((0.0, -math.sin(a), math.cos(a)))
        c = Vector((0.0, ridge_y, ridge_z)) - nrm * r
        pts.append(tuple(c))
        radii.append(r)
    b.add(nh.tube(pts, radii, sides=18, scale_xy=(W / H, 1.0)), s.beak_col)


SPEC = nb.Spec(
    name="PaleopsilopterusItaboraiensis",
    body=(0.17, 0.36, 0.18), body_z=0.72, body_pitch=-4,
    neck_len=0.30, neck_r=0.075, neck_lean=46, head_r=0.115,
    beak_len=0.27, beak_h=0.20, beak_w=0.075, beak_hook=0.8, beak_fn=hatchet_beak,
    leg_len=0.58, leg_r=0.050, thigh_r=0.10, toe_len=0.14,
    wing=0.12, tail=0.22,
    plumage=(0.38, 0.34, 0.27), back=(0.25, 0.22, 0.18), pale=(0.72, 0.67, 0.56),
    head_col=(0.33, 0.29, 0.24), beak_col=(0.52, 0.46, 0.35), leg_col=(0.48, 0.42, 0.31), eye_r=0.016,
    shaggy=0.7, voxel=0.008, max_tris=9000,
)

if __name__ == "__main__":
    nb.main(SPEC)

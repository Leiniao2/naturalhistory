"""
Procedural Amphisbaena alba, the red (or white) worm lizard (living, South
America) for map colonies.

The largest known amphisbaenian: a limbless burrower up to 80 cm long, with no
distinct neck or waist -- a near-uniform cylindrical body, blunt and rounded at
BOTH ends, so the short, round tail looks almost like a second head (its main
defence). The skin is ringed by annuli (segment rings) like an earthworm's, with
tiny vestigial eyes under the scales and no visible limbs. Pale pinkish-cream,
a little darker in bands along the rings. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/amphisbaena_alba.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AmphisbaenaAlba.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import noise  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "AmphisbaenaAlba"
LENGTH = 2.2
GIRTH = 0.052
BASE = (0.86, 0.74, 0.62)
RING = (0.70, 0.56, 0.46)
BELLY = (0.93, 0.87, 0.78)
EYE = (0.35, 0.26, 0.20)
VOXEL = 0.013


def build():
    b = nh.MeshBuilder()
    n = 60
    pts, rr = [], []
    for i in range(n + 1):
        t = i / n
        y = -LENGTH / 2 + LENGTH * t
        # both ends round off to a blunt dome rather than tapering to a point
        end = min(nh.smoothstep(0.0, 0.05, t), nh.smoothstep(1.0, 0.95, t))
        r = GIRTH * (0.35 + 0.65 * end)
        pts.append((0, y, r))
        rr.append(r)
    b.add(nh.tube(pts, rr, sides=12, scale_xy=(1.0, 0.94)), BASE)
    fused = b.fuse(voxel=VOXEL, smooth=3, smooth_factor=0.55, max_tris=4500)

    ring_period = 0.052  # annuli rings down the body

    def paint(co, nrm):
        u = (co.y + LENGTH / 2) / LENGTH
        ph = (u / ring_period) % 1.0
        dark = 1.0 - nh.smoothstep(0.78, 0.92, ph)
        c = nh.lerp(BASE, RING, dark * 0.5)
        c = nh.lerp(c, BASE, 0.3 * (0.5 + 0.5 * noise.noise(co * 20.0)))
        return nh.lerp(c, BELLY, nh.smoothstep(-0.15, -0.6, nrm.z))

    mb = nh.MeshBuilder()
    mb.add(fused, color=paint)
    # tiny vestigial eyes, barely a darker fleck under the scales near the true head end
    hz = GIRTH * 0.55
    for sx in (-1, 1):
        ey = (-LENGTH / 2 + GIRTH * 1.6, hz)
        mb.add(nh.ellipsoid((sx * GIRTH * 0.5, ey[0], ey[1]), (GIRTH * 0.05, GIRTH * 0.04, GIRTH * 0.03),
                            subdivisions=1), EYE)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.42, 0.34, 0.22), views=((35, 30), (-90, 8), (0, 75)))

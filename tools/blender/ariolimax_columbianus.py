"""
Procedural Ariolimax columbianus (Pacific banana slug; coastal rainforests of western North
America, up to about 25 cm long, the second-largest land slug in the world) for the map
(Ground style).

A long, plump, shell-less land slug, bright banana-yellow (some are greenish or brown) with
scattered black blotches. A smooth saddle (the mantle) covers the front third, with the round
breathing hole (pneumostome) on its right side; behind it the skin is wrinkled into long
grooves down to the tapering tail. At the head two long eye stalks and two short feelers.
Shown crawling on a broad sole, wet with slime. Fused body (nh_model.fuse).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ariolimax_columbianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AriolimaxColumbianus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

YEL = (0.88, 0.76, 0.18)
YEL_DARK = (0.66, 0.54, 0.10)
SPOT = (0.08, 0.07, 0.04)
SOLE = (0.72, 0.64, 0.28)


def skin(co, n):
    p = Vector(co)
    c = nh.lerp(YEL, YEL_DARK, 0.4 * max(0.0, noise.noise(p * 10.0)))
    if co.y > -0.25:      # grooved skin behind the mantle
        g = 0.5 + 0.5 * math.sin(math.atan2(co.z - 0.05, co.x) * 22 + co.y * 6)
        c = nh.lerp(c, YEL_DARK, 0.35 * g)
    k = noise.noise(p * 7.0 + Vector((5, 2, 1)))
    c = nh.lerp(c, SPOT, nh.smoothstep(0.42, 0.55, k))
    if n.z < -0.5:
        c = SOLE
    return c


def build():
    mb = nh.MeshBuilder()
    pts = [(0, -0.78, 0.06), (0, -0.70, 0.08), (0, -0.50, 0.10), (0, -0.20, 0.11), (0, 0.15, 0.10),
           (0, 0.45, 0.08), (0, 0.68, 0.05), (0, 0.82, 0.03)]
    radii = [0.045, 0.085, 0.11, 0.12, 0.115, 0.09, 0.05, 0.0]
    mb.add(nh.tube(pts, radii, sides=18, scale_xy=(1.0, 1.0)), YEL)
    # mantle saddle: a slightly raised shield over the front third
    mb.add(nh.ellipsoid((0, -0.42, 0.15), (0.115, 0.24, 0.09), subdivisions=3), YEL)
    mb.add(nh.ellipsoid((0, -0.05, 0.025), (0.10, 0.80, 0.025), subdivisions=3), SOLE)
    fused = mb.fuse(voxel=0.012, smooth=6)
    out = nh.MeshBuilder()
    out.add(fused, skin)
    # pneumostome on the right side of the mantle
    out.add(nh.ellipsoid((0.11, -0.33, 0.16), (0.012, 0.022, 0.022), subdivisions=2), (0.25, 0.20, 0.05))
    head = Vector((0, -0.76, 0.08))
    for sx in (-1, 1):
        b = head + Vector((sx * 0.025, 0.0, 0.03))
        tip = b + Vector((sx * 0.05, -0.10, 0.10))
        out.add(nh.tube([tuple(b), tuple((b + tip) / 2), tuple(tip)], [0.014, 0.011, 0.009], sides=6), YEL_DARK)
        out.add(nh.ellipsoid(tuple(tip), (0.012,) * 3, subdivisions=1), SPOT)
        b2 = head + Vector((sx * 0.025, -0.02, -0.01))
        out.add(nh.tube([tuple(b2), tuple(b2 + Vector((sx * 0.02, -0.05, -0.01)))], [0.01, 0.006], sides=6), YEL_DARK)
    obj = out.to_object("AriolimaxColumbianus", roughness=0.2)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AriolimaxColumbianus", ground=(0.30, 0.36, 0.20), views=((35, 30), (-90, 8), (90, 10), (0, 85)))

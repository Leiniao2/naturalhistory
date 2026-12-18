"""
Procedural Aplysia californica (California sea hare; Pacific coast of North America, up to
about 40 cm long and several kilograms) for the map (Swim style).

A huge, soft, shell-less-looking sea slug (its thin shell is hidden inside the mantle): a bulky
body narrowing to a tail, two broad wing-like flaps (parapodia) folded up over the back, and a
small head with two rolled, ear-like rhinophores (hence 'sea hare') and two flat, lobed oral
tentacles. Reddish-brown to olive, finely mottled with dark veins and pale blotches, coloured
by the red seaweeds it eats. Fused body (nh_model.fuse).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aplysia_californica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AplysiaCalifornica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402

BASE = (0.56, 0.26, 0.17)
OLIVE = (0.40, 0.34, 0.18)
VEIN = (0.20, 0.10, 0.07)
PALE = (0.78, 0.66, 0.52)
EDGE = (0.12, 0.07, 0.05)


def skin(co, n):
    p = Vector(co)
    c = nh.lerp(BASE, OLIVE, 0.5 + 0.5 * noise.noise(p * 3.0))
    d, _ = noise.voronoi(p * 9.0, distance_metric="DISTANCE")
    c = nh.lerp(c, VEIN, 0.4 * (1.0 - nh.smoothstep(0.03, 0.10, d[1] - d[0])))
    c = nh.lerp(c, PALE, 0.8 * nh.smoothstep(0.45, 0.7, noise.noise(p * 6.0 + Vector((3, 1, 2)))))
    return c


def build():
    mb = nh.MeshBuilder()
    # body: a fat sausage, high in the middle, tapering to the tail
    mb.add(nh.tube([(0, -0.48, 0.10), (0, -0.30, 0.16), (0, -0.05, 0.22), (0, 0.22, 0.20), (0, 0.45, 0.13),
                    (0, 0.68, 0.06), (0, 0.80, 0.04)], [0.08, 0.16, 0.24, 0.22, 0.13, 0.05, 0.0], sides=20, scale_xy=(1.1, 0.95)), BASE)
    # neck and head
    mb.add(nh.ellipsoid((0, -0.56, 0.09), (0.09, 0.10, 0.07), subdivisions=3), BASE)
    # parapodia: two thick flaps rising from the flanks, folded up over the back
    for sx in (-1, 1):
        rot = Matrix.Rotation(math.radians(sx * 12), 3, "Y")
        mb.add(nh.ellipsoid((sx * 0.16, -0.02, 0.30), (0.05, 0.30, 0.14), subdivisions=3, rotation=rot), BASE)
    # free upper edges of the parapodia, fused into the body: thin flaps leaning in over the back,
    # leaving a slit between them (no separate discs sitting on top)
    for sx in (-1, 1):
        rot = Matrix.Rotation(math.radians(sx * 28), 3, "Y")
        mb.add(nh.ellipsoid((sx * 0.105, -0.02, 0.37), (0.03, 0.27, 0.12), subdivisions=3, rotation=rot), BASE)
    # sole
    mb.add(nh.ellipsoid((0, 0.0, 0.03), (0.20, 0.52, 0.04), subdivisions=3), BASE)
    fused = mb.fuse(voxel=0.018, smooth=8)
    out = nh.MeshBuilder()

    def body_col(co, n):
        return nh.lerp(skin(co, n), EDGE, nh.smoothstep(0.42, 0.48, co.z))
    out.add(fused, body_col)
    # rhinophores: rolled ear-like horns
    for sx in (-1, 1):
        b = Vector((sx * 0.05, -0.55, 0.14))
        tip = b + Vector((sx * 0.06, 0.03, 0.17))
        out.add(nh.tube([tuple(b), tuple((b + tip) / 2 + Vector((0, -0.01, 0))), tuple(tip)],
                        [0.03, 0.028, 0.0], sides=8, scale_xy=(1.0, 0.6)), BASE)
        # oral tentacles: flat lobes at the front
        o = Vector((sx * 0.05, -0.64, 0.07))
        out.add(nh.ellipsoid(tuple(o + Vector((sx * 0.04, -0.03, 0))), (0.06, 0.035, 0.012), subdivisions=2), BASE)
        out.add(nh.ellipsoid((sx * 0.045, -0.60, 0.13), (0.012,) * 3, subdivisions=1), (0.02, 0.02, 0.02))
    obj = out.to_object("AplysiaCalifornica", roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "AplysiaCalifornica", ground=(0.55, 0.52, 0.42), views=((35, 30), (-90, 8), (160, 30), (0, 85)))

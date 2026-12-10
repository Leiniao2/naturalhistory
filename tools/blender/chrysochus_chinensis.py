"""
Procedural Chrysochus chinensis (a metallic leaf beetle), for map colonies.

The beetle alone, standing on its legs (it lives and feeds on dogbane, not modelled).
Oblong, rounded beetle with a brilliant metallic sheen baked into the vertex
colours by surface direction (blue-green on top, cobalt on the flanks, violet
low down, plus a soft highlight) and finely punctured elytra; dark blue-black
beaded antennae and legs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/chrysochus_chinensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChrysochusChinensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

TOP = (0.06, 0.62, 0.50)      # blue-green on top
FLANK = (0.10, 0.30, 0.80)    # cobalt
LOW = (0.42, 0.12, 0.62)      # violet low on the sides
SHINE = (0.70, 0.98, 0.92)
DARK = (0.05, 0.05, 0.12)     # antennae, legs
PIT = 0.55                    # puncture darkening
LIGHT_DIR = Vector((-0.45, -0.55, 0.70)).normalized()


def placed(mb_local, matrix):
    bm = mb_local.bm
    nh.transform(bm, matrix)
    return bm


# ---------------------------------------------------------------- beetle

def metallic(co, n):
    up = n.z
    c = nh.lerp(LOW, FLANK, nh.smoothstep(-0.6, 0.15, up))
    c = nh.lerp(c, TOP, nh.smoothstep(0.25, 0.85, up))
    # fine punctures: a dense, low-contrast grain
    pit = nh.smoothstep(0.15, 0.55, noise.noise(co * 220.0))
    c = tuple(x * (1.0 - (1.0 - PIT) * pit) for x in c)
    h = max(0.0, n.dot(LIGHT_DIR)) ** 14
    return nh.lerp(c, SHINE, h * 0.7)


def beetle_mesh():
    """Beetle in leaf frame: belly on z = 0, head toward +Y."""
    mb = nh.MeshBuilder()

    def flatten(n):
        return 1.0 if n.z >= 0 else 1.0 - 0.55 * min(1.0, -n.z)
    ec = Vector((0.0, 0.0, 0.050))
    mb.add(nh.uv_ellipsoid(ec, (0.072, 0.112, 0.068), 36, 20, deform=flatten), metallic)
    # suture
    pts = [Vector((0, y, ec.z + 0.068 * math.sqrt(max(0.0, 1 - (y / 0.112) ** 2)) + 0.0015))
           for y in (-0.10, -0.05, 0.0, 0.05, 0.09)]
    mb.add(nh.tube(pts, [0.0025] * 5, sides=4), DARK)
    pc = Vector((0.0, 0.118, 0.044))
    mb.add(nh.uv_ellipsoid(pc, (0.055, 0.038, 0.040), 20, 12), metallic)
    hc = Vector((0.0, 0.158, 0.030))
    mb.add(nh.uv_ellipsoid(hc, (0.038, 0.026, 0.030), 14, 10), metallic)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.030, 0.008, 0.008)), (0.010, 0.010, 0.011), 8, 6), DARK)
        # beaded antennae sweeping forward and out
        base = hc + Vector((s * 0.022, 0.020, 0.012))
        pts = [base + Vector((s * 0.018 * k, 0.026 * k, 0.010 * k - 0.0012 * k * k)) for k in range(6)]
        mb.add(nh.tube(pts, [0.0035, 0.0035, 0.004, 0.0045, 0.005, 0.0045], sides=5), DARK)
        for p in pts[2:]:
            mb.add(nh.uv_ellipsoid(p, (0.006, 0.006, 0.006), 6, 4), DARK)
        # legs
        for y, reach in ((0.10, 0.05), (0.03, 0.0), (-0.04, -0.05)):
            hip = Vector((s * 0.045, y, 0.022))
            knee = Vector((s * 0.105, y + reach * 0.5, 0.040))
            foot = Vector((s * 0.125, y + reach, 0.002))
            mb.add(nh.tube([hip, knee, foot], [0.008, 0.006, 0.004], sides=5), DARK)
            mb.add(nh.uv_ellipsoid(foot, (0.008, 0.012, 0.004), 6, 4), DARK)
    return mb


def build():
    mb = nh.MeshBuilder()
    # the beetle alone, turned to face -Y (its own frame has the head toward +Y)
    mb.add(placed(beetle_mesh(), Matrix.Rotation(math.pi, 4, "Z")))
    obj = mb.to_object("ChrysochusChinensis", roughness=0.3)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ChrysochusChinensis", ground=(0.33, 0.28, 0.20), views=((35, 35), (10, 70), (-90, 12)))

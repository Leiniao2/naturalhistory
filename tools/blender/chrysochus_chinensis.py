"""
Procedural Chrysochus chinensis (a metallic leaf beetle), for map colonies.

The beetle alone, standing on its legs (it lives and feeds on dogbane, not modelled).
Oblong, rounded beetle with a brilliant metallic sheen baked into the vertex
colours by surface direction (blue-green on top, cobalt on the flanks, violet
low down, plus a soft highlight) and finely punctured elytra; dark blue-black
beaded antennae and legs.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/chrysochus_chinensis.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/ChrysochusChinensis.fbx
--flight: ChrysochusChinensisFlight.fbx, the beetle alone in flight (nh_flight): the metallic
elytra raised about 45 degrees up and out and held still, the smoky see-through hind wings spread
far out along X beyond them (these are what the map's wing beat swings), legs hanging loosely,
the body tilted a little nose up; pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared few-celled wing veins)
import seven_spot_ladybird as ladybird  # noqa: E402  (a beetle's hind wing veins)
from mathutils import Vector, Matrix, noise  # noqa: E402

# C. chinensis is deep metallic blue to blue-violet (photo "Chrysochus chinensis.jpg"), not the
# green-copper of the American C. auratus
TOP = (0.08, 0.13, 0.42)      # deep metallic blue on top
FLANK = (0.15, 0.08, 0.36)    # blue-violet
LOW = (0.05, 0.03, 0.14)      # dark violet low on the sides
SHINE = (0.50, 0.66, 0.98)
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
    el = nh.uv_ellipsoid(ec, (0.072, 0.112, 0.068), 36, 20, deform=flatten)
    # oblong wing cases with square shoulders (no waist behind the pronotum)
    for v in el.verts:
        u = (v.co.y - ec.y) / 0.112
        v.co.x *= 1.0 + 0.22 * nh.smoothstep(0.2, 0.95, u)
    mb.add(el, metallic)
    # suture
    pts = [Vector((0, y, ec.z + 0.068 * math.sqrt(max(0.0, 1 - (y / 0.112) ** 2)) + 0.0015))
           for y in (-0.10, -0.05, 0.0, 0.05, 0.09)]
    mb.add(nh.tube(pts, [0.0025] * 5, sides=4), DARK)
    pc = Vector((0.0, 0.114, 0.042))
    mb.add(nh.uv_ellipsoid(pc, (0.060, 0.036, 0.036), 20, 12), metallic)
    hc = Vector((0.0, 0.142, 0.018))   # head bent down (hypognathous)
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
            knee = Vector((s * 0.094, y + reach * 0.5, 0.038))
            foot = Vector((s * 0.110, y + reach, 0.002))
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


# ---------------------------------------------------------------- in flight

MEMBRANE = (0.40, 0.36, 0.36)       # smoky grey-brown, see-through (nh_model.WING_ALPHA)
MEMBRANE_ROOT = (0.22, 0.20, 0.26)
VEIN = (0.10, 0.09, 0.14)
VEIN_PALE = (0.26, 0.24, 0.28)
TILT = -10                          # degrees about X: the body a little nose up


def hind_wing_color(t, c, top):
    """Thin, smoky see-through membrane, darker toward the root."""
    return nh.lerp(MEMBRANE_ROOT, MEMBRANE, nh.smoothstep(0.0, 0.25, t))


def hind_wing(mb, side, seed):
    """One membranous hind wing unfolded from under the wing cases and spread far out along X
    (nh_flight loft, see-through), with a beetle's veins as fine ribbons on it."""
    keys = dict(leading=((0.0, -0.04), (0.45, -0.05), (0.85, -0.02), (1.0, 0.04)),
                chord=((0.0, 0.10), (0.45, 0.13), (0.85, 0.10), (1.0, 0.03)),
                dihedral=((0.0, 0.0), (0.45, 0.025), (1.0, 0.04)),
                thickness=((0.0, 0.008), (1.0, 0.003)))
    half_span, root_x, y0, z0 = 0.36, 0.035, -0.01, 0.012
    bm, col = nh_flight.make_wing(side, half_span, hind_wing_color, root_x=root_x, y0=y0, z0=z0, **keys)
    mb.add(bm, col, alpha=nh.WING_ALPHA)

    def pos(u, v):
        t = u * 0.97
        c = 0.02 + 0.96 * v
        th = nh_flight.interp(keys["thickness"], t) * nh_flight.airfoil(c)
        z = z0 + nh_flight.interp(keys["dihedral"], t) + th * 0.32  # mid-way between the faces
        return Vector((side * (root_x + t * (half_span - root_x)),
                       y0 + nh_flight.interp(keys["leading"], t) + nh_flight.interp(keys["chord"], t) * c, z))
    for vbm, vcol in bee.vein_parts(pos, ladybird.HIND_VEINS, seed, 0.0016, VEIN, VEIN_PALE, thickness=0.011):
        mb.add(vbm, vcol, smooth=False)


def elytron(mb, side):
    """One metallic wing case, raised from its hinge along the back about 45 degrees up and out
    (the colours baked as it lies shut, so the sheen stays the beetle's)."""
    part = nh.MeshBuilder()

    def flatten(n):
        return 1.0 if n.z >= 0 else 1.0 - 0.8 * min(1.0, -n.z)
    part.add(nh.uv_ellipsoid(Vector((side * 0.037, 0.0, 0.0)), (0.038, 0.112, 0.050), 20, 14, deform=flatten), metallic)
    hinge = Vector((side * 0.004, -0.09, 0.03))
    # up and out about the hinge, the tips swung apart behind
    nh.transform(part.bm, Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-side * 20), 4, "Z")
                 @ Matrix.Rotation(math.radians(-side * 45), 4, "Y")
                 @ Matrix.Rotation(math.radians(-10), 4, "X") @ Matrix.Translation(-hinge))
    mb.add(part.bm)


def build_flight():
    """In the frame of the map model: faces -Y, body centre at the origin."""
    mb = nh.MeshBuilder()
    # abdomen and thorax under the open wing cases: the same sheen, duller
    mb.add(nh.uv_ellipsoid((0.0, 0.01, -0.012), (0.056, 0.105, 0.042), 20, 12),
           lambda co, n: tuple(x * 0.45 for x in metallic(co, n)))
    for side in (-1, 1):
        elytron(mb, side)
    # pronotum and head, as on the resting beetle
    mb.add(nh.uv_ellipsoid((0.0, -0.118, -0.006), (0.055, 0.038, 0.040), 20, 12), metallic)
    hc = Vector((0.0, -0.158, -0.020))
    mb.add(nh.uv_ellipsoid(hc, (0.038, 0.026, 0.030), 14, 10), metallic)
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid(hc + Vector((s * 0.030, -0.008, 0.008)), (0.010, 0.010, 0.011), 8, 6), DARK)
        # beaded antennae held forward and out
        base = hc + Vector((s * 0.022, -0.020, 0.012))
        pts = [base + Vector((s * 0.016 * k, -0.028 * k, 0.006 * k)) for k in range(6)]
        mb.add(nh.tube(pts, [0.0035, 0.0035, 0.004, 0.0045, 0.005, 0.0045], sides=5), DARK)
        for p in pts[2:]:
            mb.add(nh.uv_ellipsoid(p, (0.006, 0.006, 0.006), 6, 4), DARK)
        # legs hanging loosely below the body, the hind pair trailing
        for y, back in ((-0.10, 0.01), (-0.04, 0.03), (0.02, 0.06)):
            hip = Vector((s * 0.035, y, -0.040))
            knee = Vector((s * 0.075, y + back * 0.5, -0.060))
            foot = Vector((s * 0.070, y + back * 1.6, -0.100))
            mb.add(nh.tube([hip, knee, foot], [0.008, 0.006, 0.004], sides=5), DARK)
    for side in (1, -1):
        hind_wing(mb, side, 47 + side)
    nh.transform(mb.bm, Matrix.Rotation(math.radians(TILT), 4, "X"))
    return mb.to_object("ChrysochusChinensisFlight", roughness=0.3)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "ChrysochusChinensisFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "ChrysochusChinensis", ground=(0.33, 0.28, 0.20), views=((35, 35), (10, 70), (-90, 12)))

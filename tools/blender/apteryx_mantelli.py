"""
Procedural North Island brown kiwi (Apteryx mantelli, Pleistocene to today; New Zealand) for map
colonies.

A chicken-sized, flightless, nocturnal ratite about 45 cm long: a round, pear-shaped body with
no visible wings or tail, covered in coarse, shaggy, hair-like feathers streaked dark and
reddish brown, short, stout pale legs with strong claws for digging, a small head with tiny
eyes and long whisker-like bristles, and a very long, thin, slightly down-curved pale bill with
the nostrils at its very tip, for sniffing out earthworms and grubs in the leaf litter.
Built as one lofted shell (nh_b2_quaternary_kit.loft): the small head runs into the pear-shaped
body with no visible neck. Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/apteryx_mantelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ApteryxMantelli.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "ApteryxMantelli"
BROWN = (0.34, 0.23, 0.13)
DARK = (0.16, 0.11, 0.07)
RUFOUS = (0.50, 0.33, 0.17)
GREYFACE = (0.30, 0.24, 0.17)
BILL = (0.80, 0.70, 0.58)
LEG = (0.46, 0.40, 0.32)
CLAW = (0.75, 0.70, 0.62)

# one loft from the face to the rump: (y, centre z, half width, up, down). The small head is held
# low in front; the body swells to its deepest behind the legs (pear shape); no wings or tail.
TRUNK = [
    (-0.236, 0.150, 0.010, 0.012, 0.012),
    (-0.226, 0.152, 0.021, 0.021, 0.021),
    (-0.206, 0.160, 0.034, 0.038, 0.032),
    (-0.182, 0.166, 0.042, 0.046, 0.041),
    (-0.152, 0.172, 0.050, 0.052, 0.054),
    (-0.110, 0.186, 0.076, 0.078, 0.082),
    (-0.050, 0.200, 0.108, 0.112, 0.108),
    (0.030, 0.212, 0.128, 0.138, 0.122),
    (0.110, 0.208, 0.124, 0.130, 0.116),
    (0.170, 0.198, 0.092, 0.096, 0.088),
    (0.205, 0.192, 0.045, 0.048, 0.042),
    (0.216, 0.190, 0.0, 0.0, 0.0),
]


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=30, sub=4)


def plumage(co, n):
    # coarse, hair-like feathers streaked lengthwise dark and reddish brown; greyer face
    s = noise.noise(Vector((co[0] * 70, co[1] * 22, co[2] * 70)))
    col = nh.lerp(BROWN, DARK, 0.7 * max(0.0, s))
    col = nh.lerp(col, RUFOUS, 0.6 * max(0.0, -s))
    return nh.lerp(col, GREYFACE, nh.smoothstep(-0.13, -0.19, co[1]))


def shag():
    """Ragged feather tips along the flanks and rump: short flat tufts lying back on the body."""
    mb = nh.MeshBuilder()
    ref = trunk()
    for i in range(46):
        u = (i * 0.618) % 1.0
        y = -0.08 + 0.27 * ((i * 0.37) % 1.0)
        a = math.radians(-60 + 190 * u)
        o = Vector((0.3 * math.cos(a), y, 0.20 + 0.3 * math.sin(a)))
        if o.x < 0.0:
            continue
        for sx in (-1, 1):
            oo = Vector((sx * o.x, o.y, o.z))
            hit, nrm = qk.surface_point(ref, oo, (Vector((0, y, 0.20)) - oo).normalized())
            if hit is None:
                continue
            back = Vector((0, 1, 0)) - nrm * nrm.y
            back.normalize()
            tip = hit + back * 0.04 + nrm * 0.0015
            mb.add(nh.tube([tuple(hit - nrm * 0.004), tuple(tip)], [0.012, 0.0], sides=5,
                           scale_xy=(1.0, 0.4)), plumage)
    ref.free()
    return mb


def leg(mb, sx):
    """Short, very stout legs set well back, with three long clawed front toes and a hind toe."""
    hip = Vector((sx * 0.055, 0.035, 0.13))
    ank = Vector((sx * 0.062, 0.000, 0.026))
    mb.add(nh.tube([tuple(hip), tuple(hip.lerp(ank, 0.5)), tuple(ank)], [0.032, 0.026, 0.021], sides=12),
           LEG, alpha=0.4)
    for dx, ln in ((-0.028, 0.055), (0.0, 0.068), (0.028, 0.055)):
        d = Vector((sx * dx, -1.0 * 0.06, 0)).normalized()
        tip = ank + Vector((0, 0, -0.018)) + d * ln
        mb.add(nh.tube([tuple(ank + Vector((0, 0, -0.012))), tuple(tip)], [0.010, 0.007], sides=8), LEG, alpha=0.4)
        mb.add(nh.tube([tuple(tip), tuple(tip + d * 0.022 + Vector((0, 0, -0.006)))], [0.006, 0.0], sides=6), CLAW)
    mb.add(nh.tube([tuple(ank + Vector((0, 0.006, -0.010))), tuple(ank + Vector((sx * 0.004, 0.03, -0.022)))],
                   [0.008, 0.0], sides=6), LEG)


def build():
    parts = nh.MeshBuilder()
    parts.add(trunk(), plumage)
    mb = nh.MeshBuilder()
    mb.add(parts.fuse(voxel=0.006, smooth=3, smooth_factor=0.5, max_tris=6500), plumage)
    tufts = shag()
    mb.add(tufts.fuse(voxel=0.004, smooth=1, smooth_factor=0.3, max_tris=2500), plumage)
    # the long, slender, slightly down-curved pale bill (nostrils at the tip)
    mb.add(qk.bill((0, -0.228, 0.150), 0.190, 0.022, 0.018, hook=0.0, droop=0.032, ridge=0.2, keel=0.15,
                   taper=0.55), BILL, alpha=nh.HORN_ALPHA)
    # long whisker-like rictal bristles from the bill base
    for sx in (-1, 1):
        for k in range(4):
            root = Vector((sx * 0.016, -0.224, 0.142 + 0.008 * k))
            tip = root + Vector((sx * 0.05, -0.045 + 0.01 * k, -0.012 + 0.012 * k))
            mb.add(nh.tube([tuple(root), tuple(tip)], [0.0022, 0.0], sides=4), DARK)
    ref = trunk()
    qk.fix_eyes(mb, ref, (0.2, -0.196, 0.172), 0.0055, GREYFACE, (0.04, 0.03, 0.02), ring=DARK, ring_r=1.2)
    ref.free()
    for sx in (-1, 1):
        leg(mb, sx)
    obj = mb.to_object(NAME, roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.30, 0.26, 0.18), views=((35, 20), (-90, 5), (150, 35)))

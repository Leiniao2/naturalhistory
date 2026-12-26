"""
Procedural Manis palaeojavanica (Asian giant pangolin, Late Pleistocene,
Southeast Asia) for map colonies.

The largest pangolin that ever lived, up to 2.5 m long and around 100 kg, known
from a nearly complete skeleton from Java and more recent remains from the Niah
Caves, Borneo (survived to about 42,000-47,000 years ago). A massive, deep-barrelled,
spindle-shaped body tapering to a small pointed head and a long, thick, heavy tail,
covered everywhere but the face, belly and inner legs in huge overlapping keratin
scales. Short, powerful legs with huge curved digging claws on the forefeet.
Grey-brown scales with paler edges over dark grey-brown skin.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/manis_palaeojavanica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ManisPalaeojavanica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SCALE = (0.24, 0.22, 0.17)        # grey-brown keratin, duller and greyer than Smutsia's warm brown
SCALE_EDGE = (0.38, 0.35, 0.27)
SKIN = (0.17, 0.15, 0.13)
EYE = (0.05, 0.04, 0.03)
CLAW = (0.22, 0.19, 0.15)

# body axis: (y, z, radius) from snout tip to tail tip - heavier and more barrel-chested than
# Smutsia, the biggest pangolin body plan of all
AXIS = [(-0.90, 0.17, 0.016), (-0.85, 0.19, 0.042), (-0.76, 0.23, 0.075), (-0.63, 0.29, 0.115), (-0.47, 0.35, 0.16),
        (-0.27, 0.41, 0.205), (-0.05, 0.44, 0.215), (0.17, 0.42, 0.20), (0.35, 0.36, 0.165), (0.52, 0.28, 0.135),
        (0.70, 0.205, 0.100), (0.88, 0.14, 0.072), (1.03, 0.09, 0.040), (1.14, 0.055, 0.016)]


def axis_at(y):
    for (y0, z0, r0), (y1, z1, r1) in zip(AXIS, AXIS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, r0 + (r1 - r0) * t
    return AXIS[-1][1], AXIS[-1][2]


def build():
    b = nh.MeshBuilder()
    b.add(nh.tube([(0, y, z) for y, z, _r in AXIS], [r for _y, _z, r in AXIS], sides=20, scale_xy=(1.0, 0.92)), SKIN)
    claws = []
    for (x, y, st, front) in ((-0.145, -0.34, -0.045, True), (0.145, -0.34, 0.055, True), (-0.155, 0.16, 0.045, False),
                              (0.155, 0.16, -0.045, False)):
        top = Vector((x * 0.8, y, 0.32))
        foot = Vector((x * 1.1, y + st, 0.0))
        b.add(nh.tube([tuple(top), tuple(top.lerp(foot, 0.55)), tuple(foot + Vector((0, 0, 0.045)))],
                      [0.082, 0.060, 0.049] if front else [0.098, 0.071, 0.054], sides=12), SKIN)
        if front:
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.022, 0.033))), (0.055, 0.055, 0.038), subdivisions=2), SKIN)
            for a in (-0.35, 0.0, 0.35):
                claws.append((foot + Vector((math.sin(a) * 0.033, -0.049, 0.038)), True))
        else:
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.033, 0.022))), (0.060, 0.088, 0.027), subdivisions=2), SKIN)
            for a in (-0.6, -0.3, 0.0, 0.3, 0.6):
                claws.append((foot + Vector((math.sin(a) * 0.049, -0.11 + abs(a) * 0.033, 0.013)), False))
    fused = b.fuse(voxel=0.013, smooth=4, smooth_factor=0.5, max_tris=9500)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    y = -0.76
    row = 0
    while y < 1.08:
        za, ra = axis_at(y)
        n_round = max(6, int(ra * 56))
        sweep = math.radians(125 if y < 0.32 else 176)
        for k in range(n_round + 1):
            a = -sweep + 2 * sweep * (k + 0.5 * (row % 2)) / n_round
            if abs(a) > sweep:
                continue
            d = Vector((math.sin(a), 0, math.cos(a)))
            o = Vector((0, y, za))
            loc, nrm, _i, _dist = tree.ray_cast(o + d * 0.55, -d)
            if loc is None:
                continue
            w = ra * 2 * sweep / n_round * 0.62 + 0.013
            ln = w * 1.25
            fwd = Vector((0, 1, 0))
            fwd = (fwd - nrm * fwd.dot(nrm)).normalized()
            side = nrm.cross(fwd).normalized()
            tilt = 0.25
            up = (nrm * math.cos(tilt) - fwd * math.sin(tilt)).normalized()
            f2 = up.cross(side).normalized()
            if f2.dot(fwd) < 0:
                side, f2 = -side, -f2
            rot = Matrix((side, f2, up)).transposed()
            c = loc + up * (ln * 0.10) + fwd * ln * 0.25

            def pointed(v):
                return 1.0 - 0.25 * max(0.0, v.y) ** 2

            plate = nh.ellipsoid((0, 0, 0), (w, ln, max(0.009, w * 0.18)), subdivisions=2, deform=pointed, rotation=rot)
            nh.transform(plate, Matrix.Translation(c))
            shade = 0.5 + 0.5 * noise.noise(c * 13.0)

            def col(co, n, c=c, rot=rot, ln=ln, shade=shade):
                lv = rot.transposed() @ (co - c)
                return nh.lerp(nh.lerp(SCALE, (0.28, 0.26, 0.20), shade * 0.6), SCALE_EDGE, nh.smoothstep(0.35, 0.95, lv.y / ln))

            mb.add(plate, col)
        y += ra * 0.40 + 0.028
        row += 1
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.058, -0.785, 0.275), (sx, -0.2, 0.35), 0.013, SKIN)
    for p, front in claws:
        if front:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.045, -0.023))), tuple(p + Vector((0, -0.034, -0.040))),
                            tuple(p + Vector((0, 0.0, -0.040)))], [0.016, 0.013, 0.0088, 0.0], sides=6), CLAW)
        else:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.033, -0.009)))], [0.0105, 0.0], sides=5), CLAW)
    obj = mb.to_object("ManisPalaeojavanica")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ManisPalaeojavanica", ground=(0.33, 0.30, 0.20), views=((35, 25), (-90, 5), (0, 10)))

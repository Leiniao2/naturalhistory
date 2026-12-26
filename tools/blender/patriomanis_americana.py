"""
Procedural Patriomanis americana (latest Eocene, ~34 Ma, Wyoming and Montana) for
map colonies.

The only pangolin ever found in the Americas, roughly the size of a living
pangolin, known from several nearly complete skeletons. A long, spindle-shaped
body covered in overlapping keratin scales, long digits and a long, flexible,
gripping tail (longer and thinner than in ground-dwelling pangolins) suited to
climbing, longer external ears than living pangolins, and a jaw that opened
unusually wide. Brown scales with paler edges over grey-brown skin.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/patriomanis_americana.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PatriomanisAmericana.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SCALE = (0.27, 0.16, 0.09)
SCALE_EDGE = (0.44, 0.29, 0.17)
SKIN = (0.21, 0.17, 0.14)
EYE = (0.05, 0.04, 0.03)
CLAW = (0.24, 0.20, 0.15)
EAR = (0.20, 0.16, 0.13)

# body axis: (y, z, radius) from snout tip to tail tip - a longer, thinner, more tapering
# tail than Smutsia or Eomanis, suited to gripping branches
AXIS = [(-0.70, 0.13, 0.011), (-0.66, 0.145, 0.032), (-0.59, 0.175, 0.058), (-0.49, 0.215, 0.085), (-0.36, 0.255, 0.115),
        (-0.20, 0.29, 0.14), (-0.03, 0.30, 0.145), (0.13, 0.28, 0.135), (0.27, 0.23, 0.108), (0.42, 0.17, 0.082),
        (0.58, 0.115, 0.058), (0.75, 0.075, 0.036), (0.90, 0.045, 0.020), (1.00, 0.028, 0.008)]


def axis_at(y):
    for (y0, z0, r0), (y1, z1, r1) in zip(AXIS, AXIS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, r0 + (r1 - r0) * t
    return AXIS[-1][1], AXIS[-1][2]


def build():
    b = nh.MeshBuilder()
    b.add(nh.tube([(0, y, z) for y, z, _r in AXIS], [r for _y, _z, r in AXIS], sides=16, scale_xy=(1.0, 0.92)), SKIN)
    claws = []
    for (x, y, st, front) in ((-0.11, -0.27, -0.03, True), (0.11, -0.27, 0.04, True), (-0.12, 0.10, 0.03, False),
                              (0.12, 0.10, -0.03, False)):
        top = Vector((x * 0.8, y, 0.24))
        foot = Vector((x * 1.1, y + st, 0.0))
        b.add(nh.tube([tuple(top), tuple(top.lerp(foot, 0.55)), tuple(foot + Vector((0, 0, 0.032)))],
                      [0.058, 0.043, 0.035] if front else [0.068, 0.049, 0.038], sides=10), SKIN)
        if front:
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.017, 0.024))), (0.038, 0.038, 0.026), subdivisions=2), SKIN)
            for a in (-0.3, 0.0, 0.3):
                claws.append((foot + Vector((math.sin(a) * 0.024, -0.034, 0.027)), True))
        else:
            # long, grasping hind digits (arboreal), splayed a little wider than a ground pangolin's
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.024, 0.015))), (0.040, 0.058, 0.019), subdivisions=2), SKIN)
            for a in (-0.65, -0.33, 0.0, 0.33, 0.65):
                claws.append((foot + Vector((math.sin(a) * 0.034, -0.072 + abs(a) * 0.022, 0.009)), False))
    fused = b.fuse(voxel=0.0095, smooth=4, smooth_factor=0.5, max_tris=8000)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # scale plates: rows from behind the head to most of the way down the tail (the tip stays
    # bare and flexible, a gripping pad as in living arboreal pangolins)
    y = -0.60
    row = 0
    tail_end = 0.82
    while y < tail_end:
        za, ra = axis_at(y)
        n_round = max(5, int(ra * 58))
        sweep = math.radians(128 if y < 0.20 else 178)
        for k in range(n_round + 1):
            a = -sweep + 2 * sweep * (k + 0.5 * (row % 2)) / n_round
            if abs(a) > sweep:
                continue
            d = Vector((math.sin(a), 0, math.cos(a)))
            o = Vector((0, y, za))
            loc, nrm, _i, _dist = tree.ray_cast(o + d * 0.4, -d)
            if loc is None:
                continue
            w = ra * 2 * sweep / n_round * 0.60 + 0.009
            ln = w * 1.22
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

            plate = nh.ellipsoid((0, 0, 0), (w, ln, max(0.006, w * 0.17)), subdivisions=2, deform=pointed, rotation=rot)
            nh.transform(plate, Matrix.Translation(c))
            shade = 0.5 + 0.5 * noise.noise(c * 13.0)

            def col(co, n, c=c, rot=rot, ln=ln, shade=shade):
                lv = rot.transposed() @ (co - c)
                return nh.lerp(nh.lerp(SCALE, (0.32, 0.24, 0.16), shade * 0.6), SCALE_EDGE, nh.smoothstep(0.35, 0.95, lv.y / ln))

            mb.add(plate, col)
        y += ra * 0.42 + 0.024
        row += 1
    # longer external ears than living pangolins
    for sx in (-1, 1):
        ear = nh.tube([(sx * 0.052, -0.615, 0.175), (sx * 0.075, -0.60, 0.225), (sx * 0.082, -0.585, 0.255)],
                      [0.018, 0.013, 0.0], sides=8)
        mb.add(ear, EAR)
        nh.eye(mb, (sx * 0.038, -0.635, 0.185), (sx, -0.2, 0.35), 0.0085, SKIN)
    for p, front in claws:
        if front:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.032, -0.016))), tuple(p + Vector((0, -0.024, -0.029))),
                            tuple(p + Vector((0, 0.0, -0.029)))], [0.011, 0.009, 0.006, 0.0], sides=6), CLAW)
        else:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.026, -0.007)))], [0.0075, 0.0], sides=5), CLAW)
    obj = mb.to_object("PatriomanisAmericana")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PatriomanisAmericana", ground=(0.33, 0.30, 0.20), views=((35, 25), (-90, 5), (0, 10)))

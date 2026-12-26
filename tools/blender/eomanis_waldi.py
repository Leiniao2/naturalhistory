"""
Procedural Eomanis waldi (middle Eocene, ~47 Ma, Messel Pit, Germany) for map
colonies.

The oldest known true (scaled) pangolin, about 50 cm long, from one of the most
completely preserved fossil mammal sites known. A long, spindle-shaped body
tapering to a small pointed head and a tail about as long as the body, with
overlapping keratin scales across the back, flanks and crown of the head, but
NOT over the tail or legs (the Messel fossils show those stayed furred, unlike
living pangolins). Short legs with curved digging claws on the forefeet.
Warm orange-brown scales over grey-brown fur on the face, belly, legs and tail.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eomanis_waldi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EomanisWaldi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SCALE = (0.34, 0.18, 0.07)        # warm orange-brown keratin (linear values)
SCALE_EDGE = (0.52, 0.30, 0.14)
FUR = (0.26, 0.19, 0.14)          # grey-brown fur on face, belly, legs and tail
EYE = (0.05, 0.04, 0.03)
CLAW = (0.25, 0.21, 0.16)

# body axis: (y, z, radius) from snout tip to tail tip - a smaller, chunkier body than
# Smutsia, with the tail the same length as the body (not the long balancing tail of later
# pangolins)
AXIS = [(-0.56, 0.11, 0.010), (-0.52, 0.12, 0.028), (-0.46, 0.15, 0.052), (-0.37, 0.19, 0.078), (-0.25, 0.23, 0.11),
        (-0.10, 0.27, 0.135), (0.05, 0.28, 0.14), (0.20, 0.26, 0.13), (0.33, 0.21, 0.105), (0.45, 0.15, 0.078),
        (0.56, 0.10, 0.050), (0.62, 0.065, 0.024)]
SCALE_END = 0.30   # y beyond which no scales grow: the tail stayed furred (Gaudin et al.)


def axis_at(y):
    for (y0, z0, r0), (y1, z1, r1) in zip(AXIS, AXIS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, r0 + (r1 - r0) * t
    return AXIS[-1][1], AXIS[-1][2]


def build():
    b = nh.MeshBuilder()
    b.add(nh.tube([(0, y, z) for y, z, _r in AXIS], [r for _y, _z, r in AXIS], sides=16, scale_xy=(1.0, 0.92)), FUR)
    claws = []
    for (x, y, st, front) in ((-0.10, -0.23, -0.03, True), (0.10, -0.23, 0.04, True), (-0.11, 0.08, 0.03, False),
                              (0.11, 0.08, -0.03, False)):
        top = Vector((x * 0.8, y, 0.20))
        foot = Vector((x * 1.1, y + st, 0.0))
        b.add(nh.tube([tuple(top), tuple(top.lerp(foot, 0.55)), tuple(foot + Vector((0, 0, 0.03)))],
                      [0.050, 0.037, 0.030] if front else [0.058, 0.042, 0.032], sides=10), FUR)
        if front:
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.015, 0.02))), (0.032, 0.032, 0.022), subdivisions=2), FUR)
            for a in (-0.3, 0.0, 0.3):
                claws.append((foot + Vector((math.sin(a) * 0.02, -0.028, 0.022)), True))
        else:
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.02, 0.013))), (0.035, 0.05, 0.016), subdivisions=2), FUR)
            for a in (-0.5, -0.25, 0.0, 0.25, 0.5):
                claws.append((foot + Vector((math.sin(a) * 0.028, -0.06 + abs(a) * 0.02, 0.008)), False))
    fused = b.fuse(voxel=0.0085, smooth=4, smooth_factor=0.5, max_tris=7000)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # scale plates: rows along the back and flanks only from the crown to SCALE_END; the
    # tail and legs stay bare and furred, unlike later pangolins
    y = -0.52
    row = 0
    while y < SCALE_END:
        za, ra = axis_at(y)
        n_round = max(5, int(ra * 56))
        sweep = math.radians(135)
        for k in range(n_round + 1):
            a = -sweep + 2 * sweep * (k + 0.5 * (row % 2)) / n_round
            if abs(a) > sweep:
                continue
            d = Vector((math.sin(a), 0, math.cos(a)))
            o = Vector((0, y, za))
            loc, nrm, _i, _dist = tree.ray_cast(o + d * 0.3, -d)
            if loc is None:
                continue
            w = ra * 2 * sweep / n_round * 0.60 + 0.009
            ln = w * 1.2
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

            plate = nh.ellipsoid((0, 0, 0), (w, ln, max(0.006, w * 0.18)), subdivisions=2, deform=pointed, rotation=rot)
            nh.transform(plate, Matrix.Translation(c))
            shade = 0.5 + 0.5 * noise.noise(c * 13.0)

            def col(co, n, c=c, rot=rot, ln=ln, shade=shade):
                lv = rot.transposed() @ (co - c)
                return nh.lerp(nh.lerp(SCALE, (0.38, 0.26, 0.15), shade * 0.6), SCALE_EDGE, nh.smoothstep(0.35, 0.95, lv.y / ln))

            mb.add(plate, col)
        y += ra * 0.45 + 0.022
        row += 1
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.032, -0.475, 0.155), (sx, -0.2, 0.35), 0.0075, FUR)
    for p, front in claws:
        if front:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.028, -0.014))), tuple(p + Vector((0, -0.021, -0.025))),
                            tuple(p + Vector((0, 0.0, -0.025)))], [0.0095, 0.008, 0.0054, 0.0], sides=6), CLAW)
        else:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.02, -0.005)))], [0.006, 0.0], sides=5), CLAW)
    obj = mb.to_object("EomanisWaldi")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "EomanisWaldi", ground=(0.33, 0.30, 0.20), views=((35, 25), (-90, 5), (0, 10)))

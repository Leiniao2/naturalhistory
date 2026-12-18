"""
Procedural Chrysomallon squamiferum (scaly-foot snail; deep-sea hydrothermal vents of the
Indian Ocean, shell up to about 4.5 cm) for the map (Swim style).

A globular, few-whorled shell with a big body whorl, its outer layer mineralised with black
iron sulphides (rusty brown where worn); the sides of the large foot are clad in hundreds of
overlapping, iron-coated black scales (sclerites) like a coat of mail. Short tentacles, no
eyes (it lives in the dark). Built with nh_b3_gastropods_shell.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chrysomallon_squamiferum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChrysomallonSquamiferum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_gastropods_shell as gs  # noqa: E402

IRON = (0.10, 0.10, 0.11)
RUST = (0.42, 0.24, 0.12)
SCALE = (0.13, 0.13, 0.15)
SCALE_EDGE = (0.30, 0.30, 0.33)
FOOT = (0.55, 0.30, 0.22)


def shell_col(u, th, a, p):
    k = max(0.0, noise.noise(Vector(p) * 9.0))
    c = nh.lerp(IRON, RUST, 0.9 * k + 0.3 * (1 - u))
    g = 0.5 + 0.5 * math.sin(th * 30)
    return tuple(x * (0.85 + 0.15 * g) for x in c)


def scale_plate(rx, ry, dome, n=12):
    """A flat, slightly domed oval plate (a sclerite): a fan on top, a flat underside."""
    bm = bmesh.new()
    top = bm.verts.new((0, 0, dome))
    bot = bm.verts.new((0, 0, -0.002))
    ring = [bm.verts.new((math.cos(k / n * math.tau) * rx, math.sin(k / n * math.tau) * ry, 0.0)) for k in range(n)]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([top, ring[k], ring[j]])
        bm.faces.new([bot, ring[j], ring[k]])
    bm.normal_update()
    return bm


def build():
    mb = nh.MeshBuilder()
    bm, info = gs.coil(turns=3.0, W=7.0, T=0.7, S=1.05, sides=30, steps=40, r_end=0.3,
                       color=shell_col, aperture_col=(0.18, 0.10, 0.08))
    gs.orient(bm, info, at=(0.0, 0.02, 0.16), axis=(-1.0, 0.45, 0.6))
    mb.add(bm)
    # foot: a thick, high-sided foot; the scales cover its flanks
    mb.add(nh.ellipsoid((0, -0.12, 0.09), (0.25, 0.48, 0.10), subdivisions=3), FOOT)
    mb.add(nh.ellipsoid((0, -0.58, 0.09), (0.09, 0.08, 0.05), subdivisions=2), FOOT)
    for sx in (-1, 1):
        b = Vector((sx * 0.04, -0.63, 0.11))
        mb.add(nh.tube([tuple(b), tuple(b + Vector((sx * 0.06, -0.09, 0.03)))], [0.014, 0.0], sides=6), FOOT)
    # sclerites: rows of overlapping plates over the sides and back of the foot
    for row in range(5):
        n_sc = 14 - row
        for i in range(n_sc):
            t = (i + 0.5 * (row % 2) + 0.5) / (n_sc + 0.5)
            y = -0.55 + t * 0.85
            half = math.sqrt(max(0.0, 1 - ((y + 0.12) / 0.48) ** 2))
            for sx in (-1, 1):
                ang = math.radians(5 + row * 19)
                x = sx * (0.25 * half * math.cos(ang) + 0.015)
                z = 0.09 + 0.10 * half * math.sin(ang) + 0.01
                nrm = Vector((sx * math.cos(ang), 0, math.sin(ang)))
                rot = nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
                plate = scale_plate(0.045, 0.062, 0.010)
                nh.transform(plate, Matrix.Translation(Vector((x, y, z)) + nrm * 0.004) @ rot
                             @ Matrix.Rotation(math.radians(-22), 4, "X"))
                mb.add(plate, lambda co, n: nh.lerp(SCALE, SCALE_EDGE, 0.5 * max(0.0, noise.noise(co * 40))),
                       smooth=False)
    obj = mb.to_object("ChrysomallonSquamiferum", roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ChrysomallonSquamiferum", ground=(0.25, 0.22, 0.20), background=(0.02, 0.04, 0.08),
           views=((35, 30), (-90, 8), (90, 10), (0, 85)))

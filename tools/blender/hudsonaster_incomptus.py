"""
Procedural Hudsonaster incomptus (Late Ordovician sea star of the Cincinnati region, a few
centimetres across) for the map. One of the earliest true starfish: a small disc and five
short, broad arms built of regular rows of block-like plates (large marginals along the
edges), with a small madreporite on top. Tan (colour conjectural).
Species build (Schuchert 1915 plates): R/r ~2, stout pentagonal star of block plates.

Usage:
  blender --background --python tools/blender/hudsonaster_incomptus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HudsonasterIncomptus.fbx (Fixed style: pivot on the sea floor, z = 0)
"""

import math
import random
import sys
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

NAME = "HudsonasterIncomptus"
PLATE, PLATE_DARK = (0.80, 0.64, 0.46), (0.56, 0.40, 0.27)
MARGINAL, GAP = (0.88, 0.75, 0.58), (0.42, 0.30, 0.20)
R, RI = 0.75, 0.37          # arm tip radius and interradial radius (R/r ~2, Schuchert 1915)


def build():
    mb = nh.MeshBuilder()
    rnd = random.Random(5)
    def block(u):   # rounded-block plate (superellipsoid, p = 3.2)
        return 1.0 / (abs(u.x) ** 3.2 + abs(u.y) ** 3.2 + abs(u.z) ** 3.2) ** (1 / 3.2)

    def blk(p, s, c, sub=2, flat=0.7):
        q = (s * (0.9 + 0.1 * rnd.random()), s * (0.9 + 0.1 * rnd.random()), s * flat)
        c = nh.lerp(c, PLATE_DARK, 0.35 * rnd.random())
        rot = Matrix.Rotation(math.atan2(p.y, p.x), 3, "Z")   # plates face outward
        mb.add(nh.ellipsoid(tuple(p), q, subdivisions=sub, deform=block, rotation=rot), c)

    # under-body filling the gaps between plates: low disc + broad flattened arms
    mb.add(nh.ellipsoid((0, 0, 0.06), (RI * 1.02, RI * 1.02, 0.07), subdivisions=3), GAP)
    for k in range(5):
        a = k / 5 * math.tau - math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        mb.add(nh.tube([d * 0.1 + Vector((0, 0, 0.06)), d * (R * 0.6) + Vector((0, 0, 0.05)),
                        d * (R * 0.97) + Vector((0, 0, 0.04))], [0.22, 0.12, 0.03], sides=10,
                       scale_xy=(1.0, 0.45)), GAP)
    # disc: central plate, radials and interradials (large, swollen)
    blk(Vector((0, 0, 0.125)), 0.085, PLATE)
    for k in range(5):
        a = k / 5 * math.tau - math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        blk(d * 0.16 + Vector((0, 0, 0.115)), 0.075, PLATE)
        di = Vector((math.cos(a + math.pi / 5), math.sin(a + math.pi / 5), 0))
        blk(di * 0.19 + Vector((0, 0, 0.105)), 0.065, PLATE_DARK if k == 1 else PLATE)  # k=1: madreporite side
    for k in range(5):
        a = k / 5 * math.tau - math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        tip = d * R
        # marginal frame: two rows (supero- above, infero- below) from the arm angle to the tip
        for sg in (-1, 1):
            ai = a + sg * math.pi / 5
            p_ir = Vector((math.cos(ai), math.sin(ai), 0)) * RI
            for i in range(6):
                t = i / 5.0
                p = p_ir.lerp(tip, t * 0.93)
                p -= side * sg * 0.035 * (1 - t)          # plates sit just inside the outline
                s = 0.085 * (1 - 0.55 * t)
                blk(p + Vector((0, 0, 0.035 * (1 - 0.4 * t) + 0.01)), s, MARGINAL, sub=1, flat=0.55)
                blk(p - side * sg * s * 0.55 + Vector((0, 0, 0.085 * (1 - 0.45 * t) + 0.01)), s * 0.9, MARGINAL, flat=0.6)
        blk(tip + Vector((0, 0, 0.035)), 0.04, MARGINAL)    # terminal plate
        # ambulacral ridge: axial row of smaller plates, adradials near the base
        for i in range(6):
            t = i / 6.0
            p = d * (0.26 + (R * 0.88 - 0.26) * t)
            s = 0.055 * (1 - 0.5 * t)
            blk(p + Vector((0, 0, 0.11 * (1 - 0.5 * t) + 0.01)), s, PLATE)
            if i < 3:
                for sg in (-1, 1):
                    blk(p + side * sg * (0.085 * (1 - t)) + Vector((0, 0, 0.1 * (1 - 0.5 * t))), s * 0.85, PLATE, sub=1)
    return ec._finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)

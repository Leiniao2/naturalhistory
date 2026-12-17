"""
Procedural Archaeolepis mane (Early Jurassic moth, Dorset, England) for map swarms.

The oldest known member of the moths and butterflies, about 190 million years old, known
from wings covered in the overlapping scales that give the group its name ("scale wings").
Like the living mandibulate moths it was probably a tiny, day-flying insect about 1 cm
across with chewing jaws, which fed on pollen and spores long before flowers existed:
narrow, pointed fore- and hindwings fringed with long scales, a slim, hairy body, long
antennae. Painted bronze-gold wings crossed by violet-purple bands, like the metallic
micropterigid moths of today (the fossil's colours are unknown). Wings spread in flight.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/archaeolepis_mane.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archaeolepis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

import nh_b3_insects_living_kit as ik  # noqa: E402

GOLD = (0.78, 0.60, 0.26)
BRONZE = (0.52, 0.38, 0.18)
VIOLET = (0.38, 0.22, 0.42)
FRINGE = (0.62, 0.54, 0.40)
BODY = (0.28, 0.22, 0.16)
HAIR = (0.62, 0.50, 0.30)
VEIN = (0.40, 0.30, 0.16)

# Archaeolepis is known only from one forewing ~5 mm long and 2 mm wide (chord/length 0.4),
# fully scaled, with a primitive (homoneurous) venation (Whalley 1985; Wikipedia). The body
# and colours follow the closest living look-alikes, the jawed Micropterigidae (Micropteryx):
# a small head with chewing mandibles and long thread antennae, a slim abdomen shorter than
# the hindwing, broad lanceolate scaled wings with fringes, bronze-gold with a violet sheen.
# the scale cover hides the veins, so the wings carry no vein ribbons


def wing_col(fore):
    def fn(u, v):
        # bronze-gold scales, violet towards the base and in two soft cross-bands, pale fringe
        band = max(math.exp(-((u - 0.38) / 0.07) ** 2), math.exp(-((u - 0.72) / 0.06) ** 2) * 0.8) if fore else 0.0
        c = nh.lerp(GOLD, BRONZE, 0.35 * v)
        c = nh.lerp(c, VIOLET, max(0.55 * (1 - nh.smoothstep(0.0, 0.25, u)), 0.6 * band))
        if v > 0.86:
            c = nh.lerp(c, FRINGE, 0.8)
        return c
    return fn


def build():
    mb = nh.MeshBuilder()
    fused = [nh.ellipsoid((0, -0.20, 0.0), (0.042, 0.040, 0.042), subdivisions=2),   # head
             nh.ellipsoid((0, -0.11, 0.0), (0.052, 0.075, 0.052), subdivisions=2),  # thorax
             kit.limb([(0, -0.04, -0.005), (0, 0.08, -0.012), (0, 0.20, -0.02)], [0.040, 0.034, 0.010], sides=12)]
    body = kit.fuse_parts(fused, 0.006, 3000)
    mb.add(body, lambda co, n: nh.lerp(BODY, HAIR, 0.35 + 0.35 * math.sin(co.y * 90)) if co.y > -0.03 else
           nh.lerp(BODY, HAIR, 0.3))
    # wings: forewing 0.5 long x 0.2 wide (5 x 2 mm), hindwing a little shorter and narrower
    ik.place_wing(mb, lambda: ik.wing(0.50, ik.ellipse_chord(0.20, offset=0.32, tip_round=0.40, root=0.35, skew=0.15),
                                      wing_col(True), nu=22, nv=8, thickness=0.005, seed=11),
                  hinge=(0.035, -0.12, 0.03), sweep=14, lift=8)
    ik.place_wing(mb, lambda: ik.wing(0.44, ik.ellipse_chord(0.17, offset=0.30, tip_round=0.45, root=0.35, skew=0.15),
                                      wing_col(False), nu=20, nv=7, thickness=0.005, seed=12),
                  hinge=(0.035, -0.07, 0.022), sweep=38, lift=5)
    for sx in (1, -1):
        # thread antennae (~0.6 of the forewing), small mandibles and maxillary palps
        ik.antenna(mb, [(sx * 0.018, -0.225, 0.03), (sx * 0.07, -0.36, 0.07), (sx * 0.14, -0.50, 0.07)],
                   0.005, 0.003, BODY, segs=16)
        mb.add(nh.tube([(sx * 0.012, -0.235, -0.018), (sx * 0.004, -0.255, -0.03)], [0.007, 0.002], sides=5), BODY)
        mb.add(kit.limb([(sx * 0.02, -0.225, -0.02), (sx * 0.035, -0.26, -0.04), (sx * 0.03, -0.29, -0.03)],
                        [0.005, 0.004, 0.003], sides=4), HAIR)
        ik.compound_eye(mb, (sx * 0.030, -0.214, 0.006), (0.013, 0.017, 0.017), (0.16, 0.11, 0.07))
        # hairy tuft on the head top
        mb.add(nh.ellipsoid((sx * 0.012, -0.205, 0.038), (0.018, 0.022, 0.014), subdivisions=1), HAIR)
        # legs tucked under
        for y in (-0.15, -0.11, -0.07):
            b = Vector((sx * 0.03, y, -0.035))
            mb.add(kit.limb([b, b + Vector((sx * 0.05, 0.0, -0.03)), b + Vector((sx * 0.065, 0.035, -0.07))],
                            [0.006, 0.005, 0.003], sides=5), HAIR)
    return kit.finish(mb, "Archaeolepis", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Archaeolepis", background=(0.20, 0.28, 0.18), views=((35, 35), (0, 80), (-90, 5)))
